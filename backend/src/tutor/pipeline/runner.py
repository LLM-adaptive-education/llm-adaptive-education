"""Pipeline çalıştırıcısı. Her aşamanın çıktısı `runs/<id>/` altına yazılır; çıktısı zaten
olan aşama yeniden çalıştırılmaz (çöken iş kaldığı yerden devam eder, API maliyeti boşa gitmez).
Aşama süreleri `timings.json` dosyasına yazılır."""

import json
import time
from pathlib import Path

from pydantic import BaseModel

from tutor.jobs import JobContext
from tutor.schemas import Assessment, ConceptMap, SourceIndex

from .concepts import build_topic_package
from .ingest import ingest_files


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
