import json

import httpx
import pytest

from tutor.api.main import app
from tutor.config import settings
from tutor.jobs import InProcessJobQueue
from tutor.pipeline import mocks
from tutor.pipeline.assessment import AnswerError, score
from tutor.pipeline.llm_step import StageError, collect_warnings, generate_validated
from tutor.pipeline.topic import format_chunks, render_markdown, slug, to_package
from tutor.pipeline.topic.models import TopicPackageOut
from tutor.prompts import load_prompt
from tutor.providers.llm import MockLLMClient
from tutor.schemas import Answer, Assessment, SourceIndex, TopicKnowledge


@pytest.fixture(autouse=True)
def no_keys(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "runs_dir", tmp_path)
    monkeypatch.setattr(settings, "openai_api_key", "")
    monkeypatch.setattr(settings, "gemini_api_key", "")
    app.state.queue = InProcessJobQueue()


@pytest.fixture
def index(example) -> SourceIndex:
    return SourceIndex.model_validate(example("source_index"))


def mock_output(index: SourceIndex) -> TopicPackageOut:
    return mocks.topic_package("", format_chunks(index))


def test_slug_handles_turkish():
    assert slug("Işık Tepkimeleri İçin Çözüm") == "isik_tepkimeleri_icin_cozum"


def test_mock_output_converts_to_valid_package(index):
    pkg = to_package(mock_output(index), index, "topic_test")
    assert len(pkg.concept_map.concepts) == 3
    assert pkg.pre_test.kind == "pre"
    assert pkg.concept_map.prerequisites  # mock zincir kurar
    assert all(r.chunk_id for c in pkg.concept_map.concepts for r in c.source_refs)
    # Konu bilgisi tek bir anlatım; md'yi kod başlık ve kaynak listesiyle yazar (P8)
    assert pkg.knowledge.text
    md = render_markdown(pkg.knowledge, index.sources)
    assert md.startswith("# ") and pkg.knowledge.text in md
    assert "Kaynak listesi" in md


def test_knowledge_md_example(example):
    knowledge = TopicKnowledge.model_validate(example("topic_knowledge"))
    md = render_markdown(knowledge)
    assert md.startswith("# Fotosentez\n\nFotosentez, bitkilerin")
    assert "Kaynak listesi" not in md  # kaynak verilmezse liste yok


def test_empty_knowledge_falls_back_to_definitions(index):
    out = mock_output(index)
    out.knowledge = " "
    with collect_warnings() as warnings:
        pkg = to_package(out, index, "t")
    assert any("P8" in w for w in warnings)
    assert all(c.name in pkg.knowledge.text for c in pkg.concept_map.concepts)


def test_unknown_chunk_id_is_dropped(index):
    out = mock_output(index)
    out.concepts[0].chunk_ids = ["ch_999"]
    with collect_warnings() as warnings:
        pkg = to_package(out, index, "t")
    assert any("P30" in w and "ch_999" in w for w in warnings)
    assert [r.chunk_id for r in pkg.concept_map.concepts[0].source_refs] == [None]  # dış bilgi


def test_misspelled_concept_key_is_matched(index):
    out = mock_output(index)
    out.pre_test[0].concept_keys = ["kavarm_1"]  # bir harf yer değiştirmiş
    pkg = to_package(out, index, "t")
    assert pkg.pre_test.questions[0].concept_ids == [pkg.concept_map.concepts[0].id]
    out.pre_test[0].concept_keys = ["tamamen_baska"]
    with collect_warnings() as warnings:
        pkg = to_package(out, index, "t")
    assert any("bilinmeyen kavram anahtarı: 'tamamen_baska'" in w for w in warnings)
    assert len(pkg.pre_test.questions) == len(out.pre_test) - 1  # bağlanamayan soru atıldı


def test_rule_violations_in_tests_are_warnings(index):
    out = mock_output(index)
    out.pre_test = out.pre_test[:1]
    out.post_test[0].options[1].correct = True
    with collect_warnings() as warnings:
        pkg = to_package(out, index, "t")
    assert any("P2" in w for w in warnings) and any("P3" in w for w in warnings)
    assert len(pkg.pre_test.questions) == 1


def test_strict_sources_external_concept_is_a_warning(index):
    out = mock_output(index)
    out.concepts[0].external = True
    with collect_warnings() as warnings:
        to_package(out, index, "t")
    assert not warnings  # strict kapalıyken sorun yok
    strict = index.model_copy(update={"strict_sources": True})
    with collect_warnings() as warnings:
        to_package(out, strict, "t")
    assert any("P31" in w for w in warnings)


async def test_rule_violations_are_saved_without_retry(index):
    calls = []

    def responder(system, user):
        calls.append(user)
        out = mock_output(index)
        out.concepts[0].chunk_ids = ["ch_999"]
        return out

    pkg = await generate_validated(
        role="strong",
        prompt=load_prompt("topic_package"),
        variables={"topic": index.topic, "source_rule": "x", "chunks": format_chunks(index)},
        output_type=TopicPackageOut,
        build=lambda out: to_package(out, index, "t"),
        client=MockLLMClient({TopicPackageOut: responder}),
    )
    assert len(calls) == 1 and pkg.concept_map.concepts  # kural ihlali yeniden denenmez
    saved = list((settings.runs_dir / "llm_warnings").glob("*_topic_package_1.json"))
    assert len(saved) == 1 and "ch_999" in saved[0].read_text()


async def test_broken_output_is_retried_with_feedback(index):
    calls = []

    def responder(system, user):
        calls.append(user)
        out = mock_output(index)
        if len(calls) == 1:
            out.pre_test = []  # şemaya çevrilemez: test boş olamaz
        return out

    pkg = await generate_validated(
        role="strong",
        prompt=load_prompt("topic_package"),
        variables={"topic": index.topic, "source_rule": "x", "chunks": format_chunks(index)},
        output_type=TopicPackageOut,
        build=lambda out: to_package(out, index, "t"),
        client=MockLLMClient({TopicPackageOut: responder}),
    )
    assert len(calls) == 2 and "Önceki çıktındaki hatalar" in calls[1]
    assert list((settings.runs_dir / "llm_rejections").glob("*_topic_package_1.json"))
    assert pkg.pre_test.questions


async def test_generate_validated_gives_up(index):
    def responder(system, user):
        out = mock_output(index)
        out.pre_test = []
        return out

    with pytest.raises(StageError, match="3 denemede"):
        await generate_validated(
            role="strong",
            prompt=load_prompt("topic_package"),
            variables={"topic": "t", "source_rule": "x", "chunks": ""},
            output_type=TopicPackageOut,
            build=lambda out: to_package(out, index, "t"),
            client=MockLLMClient({TopicPackageOut: responder}),
        )


def test_score_concepts(example):
    pre = Assessment.model_validate(example("assessment_pre"))
    answers = [
        Answer(question_id="q_pre_01", option_index=0, response_ms=4000),  # doğru
        Answer(question_id="q_pre_02", option_index=1, response_ms=6000),  # yanlış şık
    ]  # q_pre_03 boş → yanlış
    result = score(pre, "lr_demo", answers)
    assert result.concept_scores == {"c_fotosentez": 1.0, "c_klorofil": 0.0, "c_denklem": 0.0}
    with pytest.raises(AnswerError):
        score(pre, "lr", [Answer(question_id="q_pre_01", option_index=9, response_ms=1)])


@pytest.fixture
async def client():
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as c:
        yield c


async def test_create_topic_end_to_end_with_mock(client, tmp_path):
    files = {
        "files": (
            "notlar.txt",
            "Fotosentez ışıkla olur.\n\nKlorofil yeşil pigmenttir.\n\nGlikoz üretilir.".encode(),
        )
    }
    job = (await client.post("/topics", data={"topic": "Fotosentez"}, files=files)).json()
    stream = (await client.get(f"/jobs/{job['id']}/events")).text
    assert "event: done" in stream and "Ön test hazır" in stream

    summary = (await client.get(f"/topics/{job['id']}")).json()
    assert summary["ready"] and summary["concepts"]

    pre = (await client.get(f"/topics/{job['id']}/pre-test")).json()
    assert "correct" not in json.dumps(pre)
    answers = [
        {"question_id": q["id"], "option_index": 0, "response_ms": 3000} for q in pre["questions"]
    ]
    resp = await client.post(
        f"/topics/{job['id']}/pre-test/answers", json={"learner_id": "lr_x", "answers": answers}
    )
    assert resp.status_code == 204 and resp.content == b""
    saved = json.loads((tmp_path / job["id"] / "04_pre_result_lr_x.json").read_text())
    assert set(saved["concept_scores"].values()) == {1.0}
    timings = json.loads((tmp_path / job["id"] / "timings.json").read_text())
    assert {"ingest", "topic"} <= timings.keys()
    md = (tmp_path / job["id"] / "konu_bilgisi.md").read_text()
    assert md.startswith("# Fotosentez") and "Kaynak listesi" in md


async def test_topic_errors(client):
    bad = {"files": ("x.docx", b"x")}
    assert (await client.post("/topics", data={"topic": "t"}, files=bad)).status_code == 415
    assert (await client.get("/topics/topic_yok")).status_code == 404


async def test_learner_id_cannot_escape_run_dir(client):
    files = {"files": ("n.txt", "Fotosentez ışıkla olur.".encode())}
    job = (await client.post("/topics", data={"topic": "F"}, files=files)).json()
    await client.get(f"/jobs/{job['id']}/events")
    resp = await client.post(
        f"/topics/{job['id']}/pre-test/answers", json={"learner_id": "../../x", "answers": []}
    )
    assert resp.status_code == 422
