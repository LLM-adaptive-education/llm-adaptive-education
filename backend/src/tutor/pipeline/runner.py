"""Pipeline çalıştırıcısı. Her aşamanın çıktısı `runs/<id>/` altına yazılır; çıktısı zaten
olan aşama yeniden çalıştırılmaz (çöken iş kaldığı yerden devam eder, API maliyeti boşa gitmez).
Aşama süreleri `timings.json` dosyasına yazılır."""

import asyncio
import json
import time
from pathlib import Path

from pydantic import BaseModel, Field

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
    LessonStoryboard,
    Segment,
    SourceIndex,
    TopicKnowledge,
)
from tutor.schemas.source import SourceMode

from .ingest import SourceFile, ingest_files
from .media import MediaBuilder
from .planner import plan_lesson
from .research import ResearchError, research
from .storyboard import build_storyboard
from .topic import build_topic_package, render_markdown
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
    mode: SourceMode = "A"  # A: kullanıcının kaynakları, B: web araştırması
    strict_sources: bool = False
    # Mod A: run_dir/uploads altındaki yollar ("01/notlar.pdf"; dosya adı olduğu gibi)
    files: list[str] = Field(default_factory=list)


async def prepare_topic(ctx: JobContext, inp: TopicInput) -> None:
    """Konu düzeyi işler: (Mod B: web araştırması →) kaynak alma → Agent 1: konu bilgisi +
    kavram haritası + ön test + son test (tek çağrı). Konu bilgisi ayrıca okunabilir md olarak
    `konu_bilgisi.md`'ye yazılır."""
    store = RunStore(ctx.run_dir)
    store.save("00_input", inp)

    if not store.has("01_sources"):
        files: list[Path | SourceFile]
        if inp.mode == "B":
            ctx.emit("progress", "Web'de kaynak aranıyor", stage="research")
            started = time.perf_counter()
            try:
                files, log = await research(inp.topic, inp.language, ctx.run_dir)
            except ResearchError as e:
                if e.log:  # neyin bulunup neden atlandığı başarısız aramada da kaydedilir
                    store.save("00_research", e.log)
                raise
            finally:
                store.record_timing("research", time.perf_counter() - started)
            store.save("00_research", log)
            ctx.emit("progress", "Kaynaklar bulundu", stage="research", sources=len(files))
        else:
            files = [ctx.run_dir / "uploads" / name for name in inp.files]
        ctx.emit("progress", "Kaynaklar okunuyor", stage="ingest")
        started = time.perf_counter()
        index = ingest_files(
            inp.topic,
            files,
            language=inp.language,
            strict_sources=inp.strict_sources,
            mode=inp.mode,
        )
        store.save("01_sources", index)
        store.record_timing("ingest", time.perf_counter() - started)
    index = store.load("01_sources", SourceIndex)

    if not store.has("02_concept_map"):
        ctx.emit("progress", "Konu bilgisi ve testler hazırlanıyor", stage="topic")
        started = time.perf_counter()
        package = await build_topic_package(index, topic_id=ctx.job.id)
        store.save("02_topic_knowledge", package.knowledge)
        (ctx.run_dir / "konu_bilgisi.md").write_text(
            render_markdown(package.knowledge, index.sources), encoding="utf-8"
        )
        store.save("03_pre_test", package.pre_test)
        store.save("03_post_test", package.post_test)
        store.save("02_concept_map", package.concept_map)  # en son: aşamanın bitti işareti
        store.record_timing("topic", time.perf_counter() - started)

    cmap = store.load("02_concept_map", ConceptMap)
    pre = store.load("03_pre_test", Assessment)
    ctx.emit(
        "progress",
        "Ön test hazır",
        stage="ready",
        concepts=len(cmap.concepts),
        pre_test_questions=len(pre.questions),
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
    """Öğrenci düzeyi işler: planlayıcı (kod) → ders mimarı (Agent 2, senaryo) → slayt yazıcı
    (Agent 3, segment başına, paralel) → medya. Her segment hazır olunca `segment_ready` olayı
    yayınlanır (Mimari kararlar 5)."""
    store = RunStore(ctx.run_dir)
    store.save("00_input", inp)
    topic = topic_store(inp.topic_id)
    cmap = topic.load("02_concept_map", ConceptMap)
    knowledge = topic.load("02_topic_knowledge", TopicKnowledge)
    index = topic.load("01_sources", SourceIndex)
    pre = topic.load("03_pre_test", Assessment)
    post = topic.load("03_post_test", Assessment)
    result = topic.load(f"04_pre_result_{inp.learner_id}", AssessmentResult)
    profile = load_profile(inp.learner_id)

    if not store.has("05_plan"):
        started = time.perf_counter()
        store.save(
            "05_plan",
            plan_lesson(
                lesson_id=ctx.job.id, cmap=cmap, pre_test=pre, result=result, profile=profile
            ),
        )
        store.record_timing("plan", time.perf_counter() - started)
    plan = store.load("05_plan", LessonPlan)
    total = len(plan.segments)
    ctx.emit("progress", "Ders planlandı", stage="plan", total_segments=total)

    if not store.has("06_storyboard"):
        ctx.emit("progress", "Ders senaryosu hazırlanıyor", stage="storyboard")
        started = time.perf_counter()
        board = await build_storyboard(plan=plan, knowledge=knowledge, profile=profile)
        store.save("06_storyboard", board)
        store.record_timing("storyboard", time.perf_counter() - started)
    board = store.load("06_storyboard", LessonStoryboard)

    builder = MediaBuilder(ctx.run_dir, avatar_id=plan.avatar_id)
    limit = asyncio.Semaphore(SEGMENT_CONCURRENCY)
    started = time.perf_counter()

    async def produce(i: int) -> Segment:
        name = f"segment_{i:02d}"
        if store.has(name):
            segment = store.load(name, Segment)
        else:
            async with limit:
                written = await write_segment(
                    plan=plan,
                    board=board,
                    planned=plan.segments[i],
                    knowledge=knowledge,
                    cmap=cmap,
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
