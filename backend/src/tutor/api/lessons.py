"""Ders uç noktaları: ders üretimi, segmentler, medya dosyaları.

`POST /lessons` gerçek akıştır (planlayıcı → segment yazıcı → medya). `POST /lessons/example`
elle yazılmış örnek dersi yalnızca medya aşamasından geçirir; ders motorunu geliştirmek içindir."""

import json

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import FileResponse

from tutor.config import REPO_ROOT, settings
from tutor.jobs import Job, JobContext
from tutor.pipeline.media import MediaBuilder
from tutor.pipeline.runner import LessonInput, RunStore, prepare_lesson
from tutor.schemas import BuiltLesson, Lesson, LessonInfo, LessonPlan, LessonRequest

router = APIRouter(prefix="/lessons", tags=["lessons"])

EXAMPLE_LESSON = REPO_ROOT / "shared" / "examples" / "lesson.example.json"


@router.post("", response_model=Job, status_code=202)
async def create_lesson(body: LessonRequest, request: Request) -> Job:
    """Ön testi çözülmüş bir konu için öğrenciye özel ders üretir.

    İlerleme: GET /jobs/{id}/events. Önce `progress` (stage=plan, total_segments),
    ardından her segment için `segment_ready`."""
    topic = settings.runs_dir / body.topic_id
    if not body.topic_id.startswith("topic_") or not (topic / "02_concept_map.json").exists():
        raise HTTPException(404, "konu bulunamadı ya da hazır değil")
    if not (topic / f"04_pre_result_{body.learner_id}.json").exists():
        raise HTTPException(409, "bu öğrenci için ön test sonucu yok")
    if not (settings.runs_dir / "learners" / f"{body.learner_id}.json").exists():
        raise HTTPException(404, "öğrenci bulunamadı")
    inp = LessonInput(topic_id=body.topic_id, learner_id=body.learner_id)

    async def run(ctx: JobContext) -> None:
        await prepare_lesson(ctx, inp)

    return request.app.state.queue.submit("lesson", run)


@router.post("/example", response_model=Job, status_code=202)
async def build_example_lesson(request: Request) -> Job:
    """Örnek dersi segment segment hazırlar; her segment hazır olunca `segment_ready` gelir."""
    lesson = Lesson.model_validate(json.loads(EXAMPLE_LESSON.read_text(encoding="utf-8")))
    total = len(lesson.segments)

    async def run(ctx: JobContext) -> None:
        store = RunStore(ctx.run_dir)
        builder = MediaBuilder(ctx.run_dir, avatar_id=lesson.avatar_id)
        ctx.emit("progress", "Ders planlandı", stage="plan", total_segments=total)
        built_segments = []
        for seg in lesson.segments:
            built = await builder.build_segment(seg, lesson.language)
            built_segments.append(built)
            store.save(f"segment_{seg.order:02d}", built)
            ctx.emit(
                "segment_ready", "segment hazır", segment_index=seg.order, total_segments=total
            )
        built_lesson = BuiltLesson.model_validate(
            lesson.model_copy(update={"segments": built_segments}).model_dump()
        )
        store.save("built_lesson", built_lesson)

    return request.app.state.queue.submit("lesson", run)


def _run_dir(lesson_id: str):
    run_dir = settings.runs_dir / lesson_id
    if not lesson_id.startswith("lesson_") or not run_dir.is_dir():
        raise HTTPException(404, "ders bulunamadı")
    return run_dir


@router.get("/{lesson_id}/info", response_model=LessonInfo)
def get_lesson_info(lesson_id: str) -> LessonInfo:
    """Sayfa yenilenince durumu toparlamak için: kaç segment var, hangileri hazır."""
    store = RunStore(_run_dir(lesson_id))
    plan = store.load("05_plan", LessonPlan) if store.has("05_plan") else None
    ready = sorted(int(p.stem.split("_")[1]) for p in store.dir.glob("segment_[0-9][0-9].json"))
    return LessonInfo(
        id=lesson_id,
        total_segments=len(plan.segments) if plan else None,
        segment_titles=[s.concept_name for s in plan.segments] if plan else [],
        ready_segments=ready,
        finished=store.has("built_lesson"),
    )


@router.get("/{lesson_id}/segments/{index}")
def get_segment(lesson_id: str, index: int) -> dict:
    """Hazır olan tek segment (BuiltLesson'daki Segment şekli)."""
    path = _run_dir(lesson_id) / f"segment_{index:02d}.json"
    if not path.exists():
        raise HTTPException(409, "segment henüz hazır değil")
    return json.loads(path.read_text(encoding="utf-8"))


@router.get("/{lesson_id}", response_model=BuiltLesson)
def get_lesson(lesson_id: str) -> BuiltLesson:
    store = RunStore(_run_dir(lesson_id))
    if not store.has("built_lesson"):
        raise HTTPException(409, "ders henüz hazır değil")
    return store.load("built_lesson", BuiltLesson)


@router.get("/{lesson_id}/assets/{name}")
def get_asset(lesson_id: str, name: str) -> FileResponse:
    assets = (_run_dir(lesson_id) / "assets").resolve()
    path = (assets / name).resolve()
    if path.parent != assets or not path.is_file():
        raise HTTPException(404, "dosya bulunamadı")
    return FileResponse(path)
