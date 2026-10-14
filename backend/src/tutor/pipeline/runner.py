"""Pipeline çalıştırıcısı. Her aşamanın çıktısı `runs/<id>/` altına yazılır; çıktısı zaten
olan aşama yeniden çalıştırılmaz (çöken iş kaldığı yerden devam eder, API maliyeti boşa gitmez).
Aşama süreleri `timings.json` dosyasına yazılır."""

import asyncio
import json
import time
from pathlib import Path

from pydantic import BaseModel

from tutor.config import settings
from tutor.jobs import JobContext
from tutor.schemas import (
    Assessment,
    AssessmentResult,
    BuiltLesson,
    ConceptMap,
    LearnerProfile,
    Lesson,
    LessonPlan,
    Segment,
    SourceIndex,
)

from .concepts import build_topic_package
from .ingest import ingest_files
from .media import MediaBuilder
from .planner import plan_lesson
from .writer import write_segment

SEGMENT_CONCURRENCY = 3
"""Aynı anda üretilen segment sayısı. Segmentler sırayla başlatılır; öncelik sıradakinde."""


class RunStore:
    def __init__(self, run_dir: Path) -> None:
        self.dir = run_dir
        self.dir.mkdir(parents=True, exist_ok=True)

    def path(self, name: str) -> Path:
        return self.dir / f"{name}.json"

    def has(self, name: str) -> bool:
        return self.path(name).exists()

    def save(self, name: str, obj: BaseModel) -> None:
        self.path(name).write_text(obj.model_dump_json(indent=2), encoding="utf-8")

    def load[M: BaseModel](self, name: str, model: type[M]) -> M:
        return model.model_validate_json(self.path(name).read_text(encoding="utf-8"))

    def record_timing(self, stage: str, seconds: float) -> None:
        path = self.dir / "timings.json"
        timings = json.loads(path.read_text()) if path.exists() else {}
        timings[stage] = round(seconds, 3)
        path.write_text(json.dumps(timings, indent=2), encoding="utf-8")


class TopicInput(BaseModel):
    topic: str
    language: str = "tr"
    strict_sources: bool = False
    files: list[str]  # run_dir/uploads altındaki dosya adları


async def prepare_topic(ctx: JobContext, inp: TopicInput) -> None:
    """Konu düzeyi işler: kaynak alma → kavram haritası + ön test + son test."""
    store = RunStore(ctx.run_dir)
    store.save("00_input", inp)

    if not store.has("01_sources"):
        ctx.emit("progress", "Kaynaklar okunuyor", stage="ingest")
        started = time.perf_counter()
        files = [ctx.run_dir / "uploads" / name for name in inp.files]
        index = ingest_files(
            inp.topic, files, language=inp.language, strict_sources=inp.strict_sources
        )
        store.save("01_sources", index)
        store.record_timing("ingest", time.perf_counter() - started)
    index = store.load("01_sources", SourceIndex)

    if not store.has("02_concept_map"):
        ctx.emit(
            "progress", "Kavramlar çıkarılıyor ve test hazırlanıyor", stage="concepts_and_tests"
        )
        started = time.perf_counter()
        package = await build_topic_package(index, topic_id=ctx.job.id)
        store.save("03_pre_test", package.pre_test)
        store.save("03_post_test", package.post_test)
        store.save("02_concept_map", package.concept_map)  # en son: aşamanın bitti işareti
        store.record_timing("concepts_and_tests", time.perf_counter() - started)

    cmap = store.load("02_concept_map", ConceptMap)
    pre = store.load("03_pre_test", Assessment)
    ctx.emit(
        "progress",
        "Ön test hazır",
        stage="ready",
        concepts=len(cmap.concepts),
        pre_test_questions=len(pre.questions),
        pre_test_seconds=pre.total_seconds,
    )


def topic_store(topic_id: str) -> RunStore:
    return RunStore(settings.runs_dir / topic_id)


def load_profile(learner_id: str) -> LearnerProfile:
    path = settings.runs_dir / "learners" / f"{learner_id}.json"
    return LearnerProfile.model_validate_json(path.read_text(encoding="utf-8"))


class LessonInput(BaseModel):
    topic_id: str
    learner_id: str


async def prepare_lesson(ctx: JobContext, inp: LessonInput) -> None:
    """Öğrenci düzeyi işler: planlayıcı (kod) → segment yazıcı (paralel) → medya.
    Her segment hazır olunca `segment_ready` olayı yayınlanır (Mimari kararlar 5)."""
    store = RunStore(ctx.run_dir)
    store.save("00_input", inp)
    topic = topic_store(inp.topic_id)
    cmap = topic.load("02_concept_map", ConceptMap)
    index = topic.load("01_sources", SourceIndex)
    pre = topic.load("03_pre_test", Assessment)
    post = topic.load("03_post_test", Assessment)
    result = topic.load(f"04_pre_result_{inp.learner_id}", AssessmentResult)
    profile = load_profile(inp.learner_id)

    if not store.has("05_plan"):
        started = time.perf_counter()
        store.save(
            "05_plan",
            plan_lesson(lesson_id=ctx.job.id, cmap=cmap, result=result, profile=profile),
        )
        store.record_timing("plan", time.perf_counter() - started)
    plan = store.load("05_plan", LessonPlan)
    total = len(plan.segments)
    ctx.emit("progress", "Ders planlandı", stage="plan", total_segments=total)

    builder = MediaBuilder(ctx.run_dir)
    limit = asyncio.Semaphore(SEGMENT_CONCURRENCY)
    started = time.perf_counter()

    async def produce(i: int) -> Segment:
        name = f"segment_{i:02d}"
        if store.has(name):
            segment = store.load(name, Segment)
        else:
            async with limit:
                written = await write_segment(
                    plan=plan, planned=plan.segments[i], cmap=cmap, index=index
                )
                segment = await builder.build_segment(written, plan.language)
            store.save(name, segment)
            store.record_timing(name, time.perf_counter() - started)
        ctx.emit("segment_ready", "segment hazır", segment_index=i, total_segments=total)
        return segment

    segments = await asyncio.gather(*(produce(i) for i in range(total)))
    lesson = Lesson(
        lesson_id=ctx.job.id,
        learner_id=inp.learner_id,
        topic=plan.topic,
        language=plan.language,
        avatar_id=plan.avatar_id,
        source_mode=index.mode,
        pre_test_id=pre.id,
        post_test_id=post.id,
        segments=list(segments),
    )
    store.save("built_lesson", BuiltLesson.model_validate(lesson.model_dump()))
