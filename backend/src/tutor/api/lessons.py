"""Ders uç noktaları: dersin JSON'u, medya dosyaları ve geliştirme için örnek ders.

Ders üretimi (planlayıcı + segment yazıcı) Faz 2'de eklenecek. Şimdilik
`POST /lessons/example` elle yazılmış örnek `Lesson`'ı medya aşamasından geçirir; böylece
ders motoru gerçek akışla (iş → SSE → segmentler → ses dosyaları) geliştirilebilir."""

import json

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import FileResponse

from tutor.config import REPO_ROOT, settings
from tutor.jobs import Job, JobContext
from tutor.pipeline.media import MediaBuilder
from tutor.pipeline.runner import RunStore
from tutor.schemas import BuiltLesson, Lesson

router = APIRouter(prefix="/lessons", tags=["lessons"])

EXAMPLE_LESSON = REPO_ROOT / "shared" / "examples" / "lesson.example.json"


@router.post("/example", response_model=Job, status_code=202)
async def build_example_lesson(request: Request) -> Job:
    """Örnek dersi segment segment üretir; her segment hazır olunca `segment_ready` olayı gelir."""
    lesson = Lesson.model_validate(json.loads(EXAMPLE_LESSON.read_text(encoding="utf-8")))

    async def run(ctx: JobContext) -> None:
        store = RunStore(ctx.run_dir)
        builder = MediaBuilder(ctx.run_dir)
        built_segments = []
        for seg in lesson.segments:
            ctx.emit("progress", f"segment {seg.order + 1} hazırlanıyor", stage="media")
            built = await builder.build_segment(seg, lesson.language)
            built_segments.append(built)
            (ctx.run_dir / f"segment_{seg.order:02d}.json").write_text(
                built.model_dump_json(indent=2), encoding="utf-8"
            )
            ctx.emit("segment_ready", "segment hazır", segment_index=seg.order)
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
