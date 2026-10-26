import json

import httpx
import pytest

from tutor.api.main import app
from tutor.config import settings
from tutor.jobs import InProcessJobQueue
from tutor.pipeline import mocks
from tutor.pipeline.assessment import AnswerError, score
from tutor.pipeline.llm_step import StageError, generate_validated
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
    assert pkg.pre_test.kind == "pre" and pkg.pre_test.total_seconds <= 300
    assert pkg.concept_map.prerequisites  # mock zincir kurar
    assert all(r.chunk_id for c in pkg.concept_map.concepts for r in c.source_refs)
    # Konu bilgisi: her kavramın kimliğiyle bir bölümü var (P8)
    ids = [c.id for c in pkg.concept_map.concepts]
    assert [s.concept_id for s in pkg.knowledge.sections] == ids
    md = render_markdown(pkg.knowledge, index.sources)
    for c in pkg.concept_map.concepts:
        assert f"## {c.id} — {c.name}" in md
    assert "Sık yanılgılar" in md and "[ch_01]" in md and "Kaynak listesi" in md


def test_knowledge_md_example(example):
    knowledge = TopicKnowledge.model_validate(example("topic_knowledge"))
    md = render_markdown(knowledge)
    assert md.startswith("# Fotosentez\n\n## Genel bakış")
    assert "`sogurma-yansitma-karisikligi`: Yaprağın yeşil ışığı" in md
    assert "- **Kaynaktaki örnekler:**\n    - —" in md  # boş örnek listesi
    multi = knowledge.model_copy(deep=True)
    multi.sections[0].explanation = "Birinci satır.\nİkinci satır."
    assert "- **Açıklama:** Birinci satır. İkinci satır.\n" in render_markdown(multi)


def test_section_fields_are_required(index):
    out = mock_output(index)
    out.concepts[0].explanation = " "
    with pytest.raises(ValueError, match="P9"):
        to_package(out, index, "t")
    out = mock_output(index)
    out.concepts[1].misconceptions = []
    with pytest.raises(ValueError, match="P9"):
        to_package(out, index, "t")


def test_option_misconception_must_be_listed_in_knowledge(index):
    out = mock_output(index)
    out.pre_test[0].options[1].misconception = "uydurma etiket"
    with pytest.raises(ValueError, match="P4.*uydurma_etiket"):
        to_package(out, index, "t")


def test_unknown_chunk_id_is_rejected(index):
    out = mock_output(index)
    out.concepts[0].chunk_ids = ["ch_999"]
    with pytest.raises(ValueError, match="bilinmeyen parça"):
        to_package(out, index, "t")


def test_misspelled_concept_key_is_matched(index):
    out = mock_output(index)
    key = out.concepts[0].key  # "kavram_1"
    out.pre_test[0].concept_keys = ["kavarm_1"]  # bir harf yer değiştirmiş
    pkg = to_package(out, index, "t")
    assert pkg.pre_test.questions[0].concept_ids == [pkg.concept_map.concepts[0].id]
    out.pre_test[0].concept_keys = ["tamamen_baska"]
    with pytest.raises(ValueError, match=f"yalnızca şu anahtarları kullan.*{key}"):
        to_package(out, index, "t")


def test_every_concept_must_be_measured(index):
    out = mock_output(index)
    out.pre_test = out.pre_test[:1]
    with pytest.raises(ValueError, match="P2"):
        to_package(out, index, "t")


def test_strict_sources_rejects_external_concepts(index):
    out = mock_output(index)
    out.concepts[0].external = True
    to_package(out, index, "t")  # strict kapalıyken kabul
    strict = index.model_copy(update={"strict_sources": True})
    with pytest.raises(ValueError, match="sadece verilen kaynaklar"):
        to_package(out, strict, "t")


async def test_generate_validated_retries_with_error_feedback(index):
    calls = []

    def responder(system, user):
        calls.append(user)
        out = mock_output(index)
        if len(calls) == 1:
            out.concepts[0].chunk_ids = ["ch_999"]  # ilk deneme hatalı
        return out

    client = MockLLMClient({TopicPackageOut: responder})
    pkg = await generate_validated(
        role="strong",
        prompt=load_prompt("topic_package"),
        variables={"topic": index.topic, "source_rule": "x", "chunks": format_chunks(index)},
        output_type=TopicPackageOut,
        build=lambda out: to_package(out, index, "t"),
        client=client,
    )
    assert len(calls) == 2 and "Önceki çıktındaki hatalar" in calls[1] and "ch_999" in calls[1]
    rejected = list((settings.runs_dir / "llm_rejections").glob("*_topic_package_1.json"))
    assert len(rejected) == 1 and "ch_999" in rejected[0].read_text()
    assert pkg.concept_map.concepts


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


def test_score_concepts_and_misconceptions(example):
    pre = Assessment.model_validate(example("assessment_pre"))
    answers = [
        Answer(question_id="q_pre_01", option_index=0, response_ms=4000),  # doğru
        Answer(question_id="q_pre_02", option_index=1, response_ms=6000),  # yanılgı
    ]  # q_pre_03 boş → yanlış
    result = score(pre, "lr_demo", answers)
    assert result.concept_scores == {"c_fotosentez": 1.0, "c_klorofil": 0.0, "c_denklem": 0.0}
    assert result.misconceptions == {"c_klorofil": ["sogurma-yansitma-karisikligi"]}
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
    assert "correct" not in json.dumps(pre) and "misconception" not in json.dumps(pre)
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
    assert md.startswith("# Fotosentez") and "## c_" in md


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
