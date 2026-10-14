"""Konu uç noktaları: konu oluşturma (Mod A), ön test, cevap gönderme."""

from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, File, Form, HTTPException, Request, UploadFile
from pydantic import BaseModel

from tutor.config import settings
from tutor.jobs import Job, JobContext
from tutor.pipeline.assessment import AnswerError, score
from tutor.pipeline.ingest import SUPPORTED_SUFFIXES
from tutor.pipeline.runner import RunStore, TopicInput, prepare_topic
from tutor.schemas import Answer, Assessment, ConceptMap, PublicAssessment
from tutor.schemas.common import Id

router = APIRouter(prefix="/topics", tags=["topics"])

MAX_FILE_BYTES = 20 * 1024 * 1024


@router.post("", response_model=Job, status_code=202)
async def create_topic(
    request: Request,
    topic: Annotated[str, Form(min_length=1, max_length=200)],
    files: Annotated[list[UploadFile], File()],
    strict_sources: Annotated[bool, Form()] = False,
) -> Job:
    """Mod A: kaynak dosyalarıyla yeni konu. İlerleme: GET /jobs/{id}/events."""
    uploads: list[tuple[str, bytes]] = []
    for n, f in enumerate(files, start=1):
        name = Path(f.filename or f"dosya_{n}").name
        if Path(name).suffix.lower() not in SUPPORTED_SUFFIXES:
            raise HTTPException(415, f"desteklenmeyen dosya türü: {name}")
        data = await f.read()
        if len(data) > MAX_FILE_BYTES:
            raise HTTPException(413, f"dosya çok büyük: {name}")
        uploads.append((f"{n:02d}_{name}", data))
    inp = TopicInput(
        topic=topic,
        language=settings.default_language,
        strict_sources=strict_sources,
        files=[name for name, _ in uploads],
    )

    async def run(ctx: JobContext) -> None:
        upload_dir = ctx.run_dir / "uploads"
        upload_dir.mkdir(exist_ok=True)
        for name, data in uploads:
            (upload_dir / name).write_bytes(data)
        await prepare_topic(ctx, inp)

    return request.app.state.queue.submit("topic", run)


def _store(topic_id: str) -> RunStore:
    run_dir = settings.runs_dir / topic_id
    if not topic_id.startswith("topic_") or not run_dir.is_dir():
        raise HTTPException(404, "konu bulunamadı")
    return RunStore(run_dir)


class TopicSummary(BaseModel):
    id: str
    ready: bool
    topic: str | None = None
    concepts: list[str] = []


@router.get("/{topic_id}", response_model=TopicSummary)
def get_topic(topic_id: str) -> TopicSummary:
    store = _store(topic_id)
    if not store.has("02_concept_map"):
        return TopicSummary(id=topic_id, ready=False)
    cmap = store.load("02_concept_map", ConceptMap)
    return TopicSummary(
        id=topic_id, ready=True, topic=cmap.topic, concepts=[c.name for c in cmap.concepts]
    )


@router.get("/{topic_id}/pre-test", response_model=PublicAssessment)
def get_pre_test(topic_id: str) -> PublicAssessment:
    """Tarayıcıya giden ön test: doğru cevap ve yanılgı etiketi içermez."""
    store = _store(topic_id)
    if not store.has("02_concept_map"):
        raise HTTPException(409, "ön test henüz hazır değil")
    return PublicAssessment.from_assessment(store.load("03_pre_test", Assessment))


class AnswersIn(BaseModel):
    learner_id: Id  # dosya adına yazılır; güvenli kimlik deseni zorunlu
    answers: list[Answer]


@router.post("/{topic_id}/pre-test/answers", status_code=204)
def submit_pre_test(topic_id: str, body: AnswersIn) -> None:
    """Cevapları puanlayıp kaydeder. Sonuç öğrenciye gösterilmez (karar); yanıt boştur."""
    store = _store(topic_id)
    if not store.has("02_concept_map"):
        raise HTTPException(409, "ön test henüz hazır değil")
    try:
        result = score(store.load("03_pre_test", Assessment), body.learner_id, body.answers)
    except AnswerError as e:
        raise HTTPException(422, str(e)) from e
    store.save(f"04_pre_result_{body.learner_id}", result)
