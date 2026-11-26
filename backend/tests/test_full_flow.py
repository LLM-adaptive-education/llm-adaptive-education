"""Uçtan uca akış (mock sağlayıcılarla): profil → konu → ön test → ders → son test → sonuç."""

import json

import httpx
import pytest

from tutor.api.main import app
from tutor.config import settings
from tutor.jobs import InProcessJobQueue
from tutor.schemas import BuiltLesson, Segment

SOURCE = (
    "Fotosentez bitkilerin ışık enerjisiyle glikoz üretmesidir.\n\n"
    "Klorofil kırmızı ve mavi ışığı soğurur, yeşil ışığı yansıtır.\n\n"
    "Fotosentezde karbondioksit ve su kullanılır, oksijen açığa çıkar."
)


@pytest.fixture(autouse=True)
def no_keys(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "runs_dir", tmp_path)
    monkeypatch.setattr(settings, "openai_api_key", "")
    monkeypatch.setattr(settings, "gemini_api_key", "")
    app.state.queue = InProcessJobQueue()


@pytest.fixture
async def client():
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as c:
        yield c


def events(text: str) -> list[dict]:
    out = []
    for block in text.strip().split("\n\n"):
        fields = dict(line.split(": ", 1) for line in block.splitlines())
        out.append(json.loads(fields["data"]))
    return out


def answer_all(topic: str, kind: str, correct: bool) -> list[dict]:
    """Testteki bütün soruları doğru ya da yanlış cevaplar. Şıklar karıştırıldığı için (P5)
    doğru şık, kaydedilmiş testten (`03_<kind>_test.json`) okunur."""
    test = json.loads((settings.runs_dir / topic / f"03_{kind}_test.json").read_text())
    return [
        {
            "question_id": q["id"],
            "option_index": next(i for i, o in enumerate(q["options"]) if o["correct"] == correct),
            "response_ms": 2000,
        }
        for q in test["questions"]
    ]


async def test_full_flow(client, example):
    profile = example("learner_profile")
    profile.pop("learner_id"), profile.pop("language")
    learner = (await client.post("/learners", json=profile)).json()["learner_id"]

    topic = (
        await client.post(
            "/topics", data={"topic": "Fotosentez"}, files={"files": ("n.txt", SOURCE.encode())}
        )
    ).json()["id"]
    await client.get(f"/jobs/{topic}/events")

    # Ön testte hepsi yanlış → hepsi detaylı anlatılır
    body = {"learner_id": learner, "answers": answer_all(topic, "pre", correct=False)}
    assert (await client.post(f"/topics/{topic}/pre-test/answers", json=body)).status_code == 204

    lesson = (await client.post("/lessons", json={"topic_id": topic, "learner_id": learner})).json()
    stream = events((await client.get(f"/jobs/{lesson['id']}/events")).text)
    plan_event = next(e for e in stream if e["data"].get("stage") == "plan")
    total = plan_event["data"]["total_segments"]
    ready = sorted(e["data"]["segment_index"] for e in stream if e["type"] == "segment_ready")
    assert total >= 1 and ready == list(range(total)) and stream[-1]["type"] == "done"

    info = (await client.get(f"/lessons/{lesson['id']}/info")).json()
    titles = info.pop("segment_titles")
    assert len(titles) == total and all(titles)
    assert info == {
        "id": lesson["id"],
        "total_segments": total,
        "ready_segments": ready,
        "finished": True,
    }
    seg = Segment.model_validate((await client.get(f"/lessons/{lesson['id']}/segments/0")).json())
    assert seg.depth == "detailed" and seg.interest_theme_used in ("spor", "müzik")
    built = BuiltLesson.model_validate((await client.get(f"/lessons/{lesson['id']}")).json())
    assert built.learner_id == learner and len(built.segments) == total

    results = (
        await client.post(
            f"/topics/{topic}/post-test/answers",
            json={"learner_id": learner, "answers": answer_all(topic, "post", correct=True)},
        )
    ).json()
    assert {(c["pre"], c["post"]) for c in results["concepts"]} == {(0.0, 1.0)}
    again = (await client.get(f"/topics/{topic}/results/{learner}")).json()
    assert again == results


async def test_lesson_requires_pre_test(client, example):
    profile = example("learner_profile")
    profile.pop("learner_id"), profile.pop("language")
    learner = (await client.post("/learners", json=profile)).json()["learner_id"]
    topic = (
        await client.post(
            "/topics", data={"topic": "F"}, files={"files": ("n.txt", SOURCE.encode())}
        )
    ).json()["id"]
    await client.get(f"/jobs/{topic}/events")
    resp = await client.post("/lessons", json={"topic_id": topic, "learner_id": learner})
    assert resp.status_code == 409
    resp = await client.post("/lessons", json={"topic_id": "topic_yok", "learner_id": learner})
    assert resp.status_code == 404


async def test_topic_from_pasted_text_only(client):
    resp = await client.post("/topics", data={"topic": "Fotosentez / giriş", "text": SOURCE})
    assert resp.status_code == 202
    topic = resp.json()["id"]
    await client.get(f"/jobs/{topic}/events")
    assert (await client.get(f"/topics/{topic}")).json()["ready"]
    upload_dir = settings.runs_dir / topic / "uploads"
    uploads = sorted(str(p.relative_to(upload_dir)) for p in upload_dir.rglob("*") if p.is_file())
    assert uploads == ["01/Fotosentez_giriş.txt"]
    sources = json.loads((settings.runs_dir / topic / "01_sources.json").read_text())
    assert sources["sources"][0]["title"] == "Fotosentez giriş"


async def test_topic_needs_file_or_text(client):
    resp = await client.post("/topics", data={"topic": "Fotosentez", "text": "   "})
    assert resp.status_code == 422


async def test_unreadable_file_error_is_shown_without_class_name(client):
    files = {"files": ("bozuk.docx", b"bu bir word dosyasi degil")}
    topic = (await client.post("/topics", data={"topic": "F"}, files=files)).json()["id"]
    stream = events((await client.get(f"/jobs/{topic}/events")).text)
    assert stream[-1]["type"] == "error"
    assert stream[-1]["message"] == "dosya okunamadı: bozuk.docx"


async def test_topic_from_web_research_mode_b(client):
    resp = await client.post("/topics", data={"topic": "Fotosentez", "mode": "B"})
    assert resp.status_code == 202
    topic = resp.json()["id"]
    stream = events((await client.get(f"/jobs/{topic}/events")).text)
    assert stream[-1]["type"] == "done"
    assert any(e["data"].get("stage") == "research" for e in stream)
    summary = (await client.get(f"/topics/{topic}")).json()
    assert summary["ready"] and summary["mode"] == "B"
    assert [s["uri"] for s in summary["sources"]] == [
        f"https://mock.invalid/kaynak-{n}" for n in range(1, 4)
    ]
    assert (settings.runs_dir / topic / "00_research.json").exists()
    md = (settings.runs_dir / topic / "konu_bilgisi.md").read_text()
    assert "https://mock.invalid/kaynak-1" in md


async def test_mode_b_rejects_files_and_text(client):
    files = {"files": ("n.txt", SOURCE.encode())}
    resp = await client.post("/topics", data={"topic": "F", "mode": "B"}, files=files)
    assert resp.status_code == 422
    resp = await client.post("/topics", data={"topic": "F", "mode": "B", "text": SOURCE})
    assert resp.status_code == 422
