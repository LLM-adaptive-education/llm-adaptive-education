"""Konu uç noktaları: konu oluşturma (Mod A), ön test, cevap gönderme."""

import re
from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, File, Form, HTTPException, Request, UploadFile

from tutor.config import settings
from tutor.jobs import Job, JobContext
from tutor.pipeline.assessment import AnswerError, score
from tutor.pipeline.ingest import SUPPORTED_SUFFIXES
from tutor.pipeline.runner import RunStore, TopicInput, prepare_topic
from tutor.schemas import (
    AnswersIn,
    Assessment,
    AssessmentResult,
    ConceptMap,
    ConceptResult,
    PublicAssessment,
    Results,
    SourceIndex,
    TopicSource,
    TopicSummary,
)
from tutor.schemas.common import Id
from tutor.schemas.source import SourceMode

router = APIRouter(prefix="/topics", tags=["topics"])

MAX_FILE_BYTES = 20 * 1024 * 1024
MAX_TEXT_CHARS = 200_000
"""Yapıştırılan metnin üst sınırı (konu paketinin kaynak sınırıyla aynı)."""


@router.post("", response_model=Job, status_code=202)
async def create_topic(
    request: Request,
    topic: Annotated[str, Form(min_length=1, max_length=200)],
    files: Annotated[list[UploadFile], File()] = [],  # noqa: B006 (FastAPI varsayılanı kopyalar)
    text: Annotated[str, Form(max_length=MAX_TEXT_CHARS)] = "",
    strict_sources: Annotated[bool, Form()] = False,
    mode: Annotated[SourceMode, Form()] = "A",
) -> Job:
    """Yeni konu. İlerleme: GET /jobs/{id}/events.

    - Mod A: kaynak dosyaları ve/veya yapıştırılan metin; en az biri gerekir. Yapıştırılan
      metin, adı konu olan bir `.txt` dosyası gibi işlenir.
    - Mod B: yalnızca konu; kaynakları web araştırması bulur. Dosya ve metin verilmez."""
    if mode == "B":
        if files or text.strip():
            raise HTTPException(422, "web araştırmasında dosya ya da metin verilmez")
        inp = TopicInput(topic=topic, language=settings.default_language, mode="B")
        return request.app.state.queue.submit("topic", lambda ctx: prepare_topic(ctx, inp))
    uploads: list[tuple[str, bytes]] = []
    for f in files:
        name = Path(f.filename or f"file_{len(uploads) + 1}").name
        if Path(name).suffix.lower() not in SUPPORTED_SUFFIXES:
            raise HTTPException(415, f"desteklenmeyen dosya türü: {name}")
        data = await f.read()
        if len(data) > MAX_FILE_BYTES:
            raise HTTPException(413, f"dosya çok büyük: {name}")
        uploads.append((f"{len(uploads) + 1:02d}/{name}", data))
    if text.strip():
        stem = re.sub(r"[\\/:*?\"<>|\s]+", "_", topic).strip("._") or "text"
        uploads.append((f"{len(uploads) + 1:02d}/{stem}.txt", text.strip().encode("utf-8")))
    if not uploads:
        raise HTTPException(422, "en az bir dosya ya da metin gerekli")
    inp = TopicInput(
        topic=topic,
        language=settings.default_language,
        strict_sources=strict_sources,
        files=[name for name, _ in uploads],
    )

    async def run(ctx: JobContext) -> None:
        upload_dir = ctx.run_dir / "uploads"
        for name, data in uploads:  # her dosya kendi klasöründe: aynı adlı dosyalar çakışmaz
            path = upload_dir / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        await prepare_topic(ctx, inp)

    return request.app.state.queue.submit("topic", run)


def _store(topic_id: str) -> RunStore:
    run_dir = settings.runs_dir / topic_id
    if not topic_id.startswith("topic_") or not run_dir.is_dir():
        raise HTTPException(404, "konu bulunamadı")
    return RunStore(run_dir)


@router.get("/{topic_id}", response_model=TopicSummary)
def get_topic(topic_id: str) -> TopicSummary:
    store = _store(topic_id)
    if not store.has("02_concept_map"):
        return TopicSummary(id=topic_id, ready=False)
    cmap = store.load("02_concept_map", ConceptMap)
    index = store.load("01_sources", SourceIndex)
    return TopicSummary(
        id=topic_id,
        ready=True,
        topic=cmap.topic,
        mode=index.mode,
        concepts=[cmap.concept(cid).name for cid in cmap.main_order()],
        sources=[TopicSource(title=s.title, uri=s.uri) for s in index.sources],
    )


@router.get("/{topic_id}/pre-test", response_model=PublicAssessment)
def get_pre_test(topic_id: str) -> PublicAssessment:
    """Tarayıcıya giden ön test: doğru cevabı içermez."""
    store = _store(topic_id)
    if not store.has("02_concept_map"):
        raise HTTPException(409, "ön test henüz hazır değil")
    return PublicAssessment.from_assessment(store.load("03_pre_test", Assessment))


def _score_and_save(store: RunStore, kind: str, body: AnswersIn) -> AssessmentResult:
    if not store.has("02_concept_map"):
        raise HTTPException(409, "test henüz hazır değil")
    try:
        result = score(
            store.load(f"03_{kind}_test", Assessment),
            body.learner_id,
            body.answers,
            store.load("02_concept_map", ConceptMap),
        )
    except AnswerError as e:
        raise HTTPException(422, str(e)) from e
    prefix = "04" if kind == "pre" else "06"
    store.save(f"{prefix}_{kind}_result_{body.learner_id}", result)
    return result


@router.post("/{topic_id}/pre-test/answers", status_code=204)
def submit_pre_test(topic_id: str, body: AnswersIn) -> None:
    """Cevapları puanlayıp kaydeder. Sonuç öğrenciye gösterilmez (karar); yanıt boştur."""
    _score_and_save(_store(topic_id), "pre", body)


@router.get("/{topic_id}/post-test", response_model=PublicAssessment)
def get_post_test(topic_id: str) -> PublicAssessment:
    store = _store(topic_id)
    if not store.has("02_concept_map"):
        raise HTTPException(409, "son test henüz hazır değil")
    return PublicAssessment.from_assessment(store.load("03_post_test", Assessment))


def _results(store: RunStore, learner_id: str) -> Results:
    cmap = store.load("02_concept_map", ConceptMap)

    def scores(name: str) -> dict[str, float]:
        if not store.has(name):
            return {}
        return store.load(name, AssessmentResult).concept_scores

    pre = scores(f"04_pre_result_{learner_id}")
    post = scores(f"06_post_result_{learner_id}")
    return Results(
        topic=cmap.topic,
        concepts=[
            ConceptResult(
                concept_id=cid, name=cmap.concept(cid).name, pre=pre.get(cid), post=post.get(cid)
            )
            for cid in cmap.main_order()
        ],
    )


@router.post("/{topic_id}/post-test/answers", response_model=Results)
def submit_post_test(topic_id: str, body: AnswersIn) -> Results:
    """Son testi puanlar ve ön test ile ana kavram bazında karşılaştırmayı döner (sonuç ekranı)."""
    store = _store(topic_id)
    _score_and_save(store, "post", body)
    return _results(store, body.learner_id)


@router.get("/{topic_id}/results/{learner_id}", response_model=Results)
def get_results(topic_id: str, learner_id: Id) -> Results:
    store = _store(topic_id)
    if not store.has("02_concept_map"):
        raise HTTPException(409, "konu hazır değil")
    return _results(store, learner_id)
