"""Değerlendirme üretimi: yapılandırmadaki (`eval/generation.json`) modellerle sistemin kendi
aşamalarını çalıştırır ve çıktıları `runs/eval/` altına yazar. Puanlama yapmaz; değerlendirme
bundan bağımsız çalışır (docs/degerlendirme_plani.md, "Önce üret, sonra değerlendir").

Adımlar ve klasörler (`<model>` = "sağlayıcı__model"):
- agent1: `agent1/<konu>/<model>/r<n>/` — kaynak → Agent 1 (konu bilgisi, harita, testler)
- agent2: `agent2/<konu>/<model>/<profil>_r<n>/` — temel modelin konu paketi → plan → senaryo
- agent3: `agent3/<konu>/<model>/<profil>_r<n>/` — temel modelin senaryosu → segmentler
- ton:    `ton/<konu>/<model>/<ton>_r<n>/` — aynı plan, ton zorlanmış → senaryo + segmentler
- modb:   `modb/<konu>/<model>/r<n>/` — konu adı → web araştırması → Agent 1

Agent 2/3 karşılaştırmasında girdi sabittir: temel modelin (`base_model`) 1. tekrarındaki konu
paketi ve senaryosu. Böylece fark yalnızca ölçülen rolün modelinden gelir. Medya (ses) üretilmez.

Her çalıştırma klasöründe `manifest.json` (koşullar, durum, süre, çağrı özeti), aşama çıktıları,
`timings.json`, `llm_calls.jsonl`, `llm_payloads/` (her çağrının prompt'u ve cevabı) ve varsa
`llm_warnings/` bulunur. Hata da sonuçtur: `status: "error"` ile kaydedilir. `manifest.json`'ı
olan çalıştırma atlanır (yarıda kalan üretim kaldığı yerden sürer)."""

import asyncio
import contextlib
import functools
import json
import os
import shutil
import subprocess
import time
from collections.abc import Awaitable, Callable
from contextvars import ContextVar
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

from tutor.config import REPO_ROOT, settings
from tutor.pipeline.assessment import score
from tutor.pipeline.ingest import ingest_files
from tutor.pipeline.llm_step import use_routes
from tutor.pipeline.planner import plan_lesson
from tutor.pipeline.research import ResearchError, research
from tutor.pipeline.runner import RunStore
from tutor.pipeline.storyboard import build_storyboard
from tutor.pipeline.topic import build_topic_package, render_markdown
from tutor.pipeline.writer import write_segment
from tutor.prompts import load_prompt
from tutor.providers.llm import get_llm_client, llm_batch, log_calls_to, resolved_provider
from tutor.schemas import (
    Assessment,
    ConceptMap,
    LessonPlan,
    LessonStoryboard,
    SourceIndex,
    TopicKnowledge,
)

from .profiles import PROFILES, answers_for

STEPS = ("agent1", "agent2", "agent3", "ton", "modb")
BATCH_PREFIXES = ("gemini:", "openai:")  # `--batch` ile Batch API kullanan sağlayıcılar
PROMPTS = {
    "agent1": ["topic_package"],
    "agent2": ["storyboard"],
    "agent3": ["segment_writer"],
    "ton": ["storyboard", "segment_writer"],
    "modb": ["research", "topic_package"],
}
SEGMENT_CONCURRENCY = 3
# batch'te segmentlerin hepsi aynı anda istenir ki aynı batch işine girsin
# batch kuyruğunun gönderilmeden önce yeni istek beklediği süre; gönder ve çık modunda her şey
# gönderildikten sonra sürecin bitmesi için gereken sessizlik (sn)
BATCH_IDLE = 15.0
NO_WAIT_QUIET = 60.0
_segment_limit: ContextVar[int] = ContextVar("segment_limit", default=SEGMENT_CONCURRENCY)
LANGUAGE = "tr"


@dataclass
class Config:
    base_model: str
    topics_dir: Path
    topics: list[str]
    profiles: list[str]
    tone_profile: str
    tones: list[str]
    repeats: dict[str, int]
    modb_models: list[str]
    models: list[str]
    ton_topics: list[str] | None = None  # ton deneyinin konuları; yoksa bütün konular


def load_config(path: Path) -> Config:
    raw = json.loads(path.read_text(encoding="utf-8"))
    raw.pop("_doc", None)
    raw["topics_dir"] = REPO_ROOT / raw["topics_dir"]
    return Config(**raw)


def model_dir_name(route: str) -> str:
    return route.replace(":", "__").replace("/", "_")


@dataclass(frozen=True)
class Job:
    step: str
    topic: str
    model: str
    repeat: int
    profile: str | None = None
    tone: str | None = None

    def dir(self, out: Path) -> Path:
        name = f"r{self.repeat}"
        if self.tone:
            name = f"{self.tone}_{name}"
        elif self.profile:
            name = f"{self.profile}_{name}"
        return out / self.step / self.topic / model_dir_name(self.model) / name


def plan_jobs(cfg: Config, step: str, models: list[str] | None = None) -> list[Job]:
    """Adımın bütün çalıştırmaları, temel modelinkiler önce."""
    chosen = models or (cfg.modb_models if step == "modb" else cfg.models)
    chosen = sorted(chosen, key=lambda m: m != cfg.base_model)
    n = cfg.repeats[step]
    topics = cfg.ton_topics if step == "ton" and cfg.ton_topics else cfg.topics
    jobs: list[Job] = []
    for model in chosen:
        for topic in topics:
            for r in range(1, n + 1):
                if step in ("agent1", "modb"):
                    jobs.append(Job(step, topic, model, r))
                elif step in ("agent2", "agent3"):
                    jobs += [Job(step, topic, model, r, profile=p) for p in cfg.profiles]
                else:  # ton
                    jobs += [
                        Job(step, topic, model, r, profile=cfg.tone_profile, tone=t)
                        for t in cfg.tones
                    ]
    return jobs


class MissingBase(Exception):
    """Bu çalıştırmanın dayandığı temel çıktı (temel modelin 1. tekrarı) yok ya da başarısız."""


# --- Girdiler ---------------------------------------------------------------------------


def topic_title(cfg: Config, topic: str) -> str:
    return (cfg.topics_dir / topic / "topic.txt").read_text(encoding="utf-8").strip()


def load_source_index(cfg: Config, topic: str) -> SourceIndex:
    folder = cfg.topics_dir / topic
    return ingest_files(topic_title(cfg, topic), [folder / "source.txt"], language=LANGUAGE)


def base_dir(cfg: Config, out: Path, step: str, topic: str, profile: str | None = None) -> Path:
    d = Job(step, topic, cfg.base_model, 1, profile=profile).dir(out)
    manifest = d / "manifest.json"
    if not manifest.exists() or json.loads(manifest.read_text())["status"] != "ok":
        raise MissingBase(f"temel çıktı yok ya da başarısız: {d.relative_to(out)}")
    return d


@dataclass
class TopicBase:
    dir: Path
    knowledge: TopicKnowledge
    cmap: ConceptMap
    pre: Assessment


def load_topic_base(cfg: Config, out: Path, topic: str) -> TopicBase:
    d = base_dir(cfg, out, "agent1", topic)
    store = RunStore(d)
    return TopicBase(
        d,
        store.load("02_topic_knowledge", TopicKnowledge),
        store.load("02_concept_map", ConceptMap),
        store.load("03_pre_test", Assessment),
    )


def make_plan(
    store: RunStore, base: TopicBase, topic: str, profile_key: str, tone: str | None = None
) -> LessonPlan:
    """Plan koddur ve deterministiktir: aynı konu paketi ve profil her modelde aynı planı verir.
    `lesson_id` klasörden değil konu ve profilden türetilir ki planlar birebir aynı olsun."""
    profile = PROFILES[profile_key]
    result = score(
        base.pre, profile.learner_id, answers_for(profile_key, base.pre, base.cmap), base.cmap
    )
    plan = plan_lesson(
        lesson_id=f"eval_{topic}_{profile_key}",
        cmap=base.cmap,
        pre_test=base.pre,
        result=result,
        profile=profile,
        tone=tone,
    )
    store.save("04_pre_result", result)
    store.save("05_plan", plan)
    return plan


# --- Adımlar ----------------------------------------------------------------------------


async def _topic_package(store: RunStore, index: SourceIndex, topic: str) -> None:
    started = time.perf_counter()
    package = await build_topic_package(index, topic_id=f"eval_{topic}")
    store.save("02_topic_knowledge", package.knowledge)
    (store.dir / "konu_bilgisi.md").write_text(
        render_markdown(package.knowledge, index.sources), encoding="utf-8"
    )
    store.save("03_pre_test", package.pre_test)
    store.save("03_post_test", package.post_test)
    store.save("02_concept_map", package.concept_map)
    store.record_timing("topic", time.perf_counter() - started)


async def step_agent1(job: Job, cfg: Config, out: Path, store: RunStore) -> dict:
    index = load_source_index(cfg, job.topic)
    store.save("01_sources", index)
    await _topic_package(store, index, job.topic)
    return {}


async def step_modb(job: Job, cfg: Config, out: Path, store: RunStore) -> dict:
    title = topic_title(cfg, job.topic)
    provider = job.model.partition(":")[0]
    started = time.perf_counter()
    try:
        client = get_llm_client(provider)
        try:
            files, log = await research(title, LANGUAGE, store.dir, client=client)
        finally:
            await client.aclose()
    except ResearchError as e:
        if e.log:
            store.save("00_research", e.log)
        raise
    finally:
        store.record_timing("research", time.perf_counter() - started)
    store.save("00_research", log)
    index = ingest_files(title, files, language=LANGUAGE, mode="B")
    store.save("01_sources", index)
    await _topic_package(store, index, job.topic)
    return {"research_model": settings.llm_research}


async def _storyboard(store: RunStore, plan: LessonPlan, base: TopicBase, profile_key: str):
    started = time.perf_counter()
    board = await build_storyboard(
        plan=plan, knowledge=base.knowledge, profile=PROFILES[profile_key]
    )
    store.save("06_storyboard", board)
    store.record_timing("storyboard", time.perf_counter() - started)
    return board


async def _segments(
    store: RunStore, plan: LessonPlan, board: LessonStoryboard, base: TopicBase
) -> None:
    """Segmentler paralel yazılır (uygulamadaki gibi en fazla 3). Başarılı segmentler hata
    olsa da kaydedilir; biri bile başarısızsa çalıştırma hata sayılır."""
    limit = asyncio.Semaphore(_segment_limit.get())
    started = time.perf_counter()

    async def one(i: int) -> None:
        async with limit:
            seg = await write_segment(
                plan=plan,
                board=board,
                planned=plan.segments[i],
                knowledge=base.knowledge,
                cmap=base.cmap,
            )
        store.save(f"segment_{i:02d}", seg)
        store.record_timing(f"segment_{i:02d}", time.perf_counter() - started)

    results = await asyncio.gather(
        *(one(i) for i in range(len(plan.segments))), return_exceptions=True
    )
    failed = [f"segment_{i:02d}: {r}" for i, r in enumerate(results) if isinstance(r, Exception)]
    if failed:
        raise RuntimeError(f"{len(failed)}/{len(results)} segment başarısız: " + "; ".join(failed))


async def step_agent2(job: Job, cfg: Config, out: Path, store: RunStore) -> dict:
    base = load_topic_base(cfg, out, job.topic)
    plan = make_plan(store, base, job.topic, job.profile)
    await _storyboard(store, plan, base, job.profile)
    return {"base": {"agent1": str(base.dir.relative_to(out))}}


async def step_agent3(job: Job, cfg: Config, out: Path, store: RunStore) -> dict:
    base = load_topic_base(cfg, out, job.topic)
    board_dir = base_dir(cfg, out, "agent2", job.topic, job.profile)
    plan = make_plan(store, base, job.topic, job.profile)
    board = RunStore(board_dir).load("06_storyboard", LessonStoryboard)
    await _segments(store, plan, board, base)
    return {
        "base": {
            "agent1": str(base.dir.relative_to(out)),
            "agent2": str(board_dir.relative_to(out)),
        }
    }


async def step_ton(job: Job, cfg: Config, out: Path, store: RunStore) -> dict:
    base = load_topic_base(cfg, out, job.topic)
    plan = make_plan(store, base, job.topic, job.profile, tone=job.tone)
    board = await _storyboard(store, plan, base, job.profile)
    await _segments(store, plan, board, base)
    return {"base": {"agent1": str(base.dir.relative_to(out))}}


STEP_FUNCS: dict[str, Callable[[Job, Config, Path, RunStore], Awaitable[dict]]] = {
    "agent1": step_agent1,
    "agent2": step_agent2,
    "agent3": step_agent3,
    "ton": step_ton,
    "modb": step_modb,
}


# --- Çalıştırma ve manifest -------------------------------------------------------------


@functools.cache
def git_state() -> dict:
    """Kodun git durumu; süreç başında bir kez okunur. Üretim sürerken repo değişse (commit,
    düzenleme) de manifest'lere üretimi yapan kodun durumu yazılır."""

    def git(*args: str) -> str:
        return subprocess.run(
            ["git", *args], cwd=REPO_ROOT, capture_output=True, text=True, check=False
        ).stdout.strip()

    commit = git("rev-parse", "HEAD")
    if not commit:  # git deposu olmayan ortam (ör. Kaggle): commit dışarıdan verilir
        return {
            "commit": os.environ.get("EVAL_GIT_COMMIT", ""),
            "dirty": False,
            "tags": os.environ.get("EVAL_GIT_TAGS", "").split(),
        }
    return {
        "commit": commit,
        "dirty": bool(git("status", "--porcelain")),
        "tags": git("tag", "--points-at", "HEAD").split() or [],
    }


def provider_used(route: str) -> str:
    """Anahtar yoksa sağlayıcı mock'a düşer; manifest bunu açıkça yazar."""
    return resolved_provider(route.partition(":")[0])


def summarize_calls(run_dir: Path) -> dict:
    path = run_dir / "llm_calls.jsonl"
    records = (
        [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
        if path.exists()
        else []
    )
    usage = [r["usage"] for r in records if r.get("usage")]
    return {
        "count": len(records),
        "errors": sum(1 for r in records if r.get("error")),
        "input_tokens": sum(u["input_tokens"] for u in usage),
        "output_tokens": sum(u["output_tokens"] for u in usage),
        "thinking_tokens": sum(u.get("thinking_tokens", 0) for u in usage),
        "latency_ms": sum(r["latency_ms"] for r in records),
        "wait_ms": sum(u.get("wait_ms", 0) for u in usage),  # sağlayıcı sınırı beklemesi
        "model_versions": sorted({u["model_version"] for u in usage if u.get("model_version")}),
    }


def settings_snapshot() -> dict:
    return {
        "llm_max_attempts": settings.llm_max_attempts,
        "evren_max_tokens": settings.evren_max_tokens,
        "evren_max_concurrency": settings.evren_max_concurrency,
        "evren_busy_retries": settings.evren_busy_retries,
        "evren_max_per_model": settings.evren_max_per_model,
        "evren_timeout_seconds": settings.evren_timeout_seconds,
        "local_timeout_seconds": settings.local_timeout_seconds,
        "openai_reasoning_effort": settings.openai_reasoning_effort,
        "alibaba_thinking_models": settings.alibaba_thinking_models,
        "alibaba_max_tokens": settings.alibaba_max_tokens,
        "evren_thinking_models": settings.evren_thinking_models,
        "local_max_tokens": settings.local_max_tokens,
        "local_thinking_models": settings.local_thinking_models,
        "anthropic_max_tokens": settings.anthropic_max_tokens,
        "words_per_second": settings.words_per_second,
        "mock_llm_delay_seconds": settings.mock_llm_delay_seconds,
    }


async def run_job(
    job: Job, cfg: Config, out: Path, *, retry_errors: bool = False, batch: bool = False
) -> str:
    """Tek çalıştırma. Dönüş: "ok", "error", "skipped" ya da "missing_base"."""
    d = job.dir(out)
    manifest_path = d / "manifest.json"
    if manifest_path.exists():
        previous = json.loads(manifest_path.read_text())["status"]
        if previous == "ok" or not retry_errors:
            return "skipped"
    if d.exists():  # yarıda kalmış ya da yeniden denenecek çalıştırma baştan başlar
        shutil.rmtree(d)
    store = RunStore(d)
    started_at = datetime.now(UTC).isoformat()
    started = time.perf_counter()
    status, error, extra = "ok", None, {}
    try:
        with log_calls_to(d), use_routes(strong=job.model, fast=job.model):
            extra = await STEP_FUNCS[job.step](job, cfg, out, store)
    except MissingBase:
        shutil.rmtree(d)
        return "missing_base"
    except Exception as e:  # hata da sonuçtur
        status, error = "error", f"{type(e).__name__}: {e}"
    manifest = {
        "step": job.step,
        "topic": job.topic,
        "model": job.model,
        "provider_used": provider_used(job.model),
        "repeat": job.repeat,
        "profile": job.profile,
        "tone": job.tone,
        "status": status,
        "error": error,
        "started_at": started_at,
        "seconds": round(time.perf_counter() - started, 1),
        "batch": batch and job.model.startswith(BATCH_PREFIXES),  # süre batch beklemesini içerir
        "calls": summarize_calls(d),
        "warnings": len(list((d / "llm_warnings").glob("*.json"))),
        "rejections": len(list((d / "llm_rejections").glob("*.json"))),
        "prompts": {name: load_prompt(name, LANGUAGE).id for name in PROMPTS[job.step]},
        "git": git_state(),
        "settings": settings_snapshot(),
        "hardware": os.environ.get("EVAL_HARDWARE") if job.model.startswith("local:") else None,
        **extra,
    }
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    return status


async def run_step(
    cfg: Config,
    out: Path,
    step: str,
    *,
    models: list[str] | None = None,
    concurrency: int = 2,
    retry_errors: bool = False,
    batch: bool = False,
    no_wait: bool = False,
    on_done: Callable[[Job, str], None] | None = None,
) -> dict[str, int]:
    """Adımın bütün çalıştırmaları; aynı anda en fazla `concurrency` çalıştırma. Adımlar
    birbirine dayanır (agent2 → agent1'in, agent3 → agent2'nin temel çıktısı); sırayla
    çalıştırılır. `batch`: Gemini ve OpenAI çağrıları Batch API ile (yarı fiyatına,
    gecikmeli); bütün çalıştırmalar (ve segmentler) aynı anda başlar ki istekleri aynı batch
    işine girsin. `no_wait` (yalnızca OpenAI batch): istekler gönderilir, cevap beklenmez;
    her şey gönderilince süreç biter, cevabı gelmemiş çalıştırmalar "waiting" sayılır (manifest
    yazılmaz, sonraki çalıştırma kayıttaki işlerden devam eder)."""
    jobs = plan_jobs(cfg, step, models)
    limit = asyncio.Semaphore(max(concurrency, len(jobs)) if batch else concurrency)
    counts: dict[str, int] = {}

    async def one(job: Job) -> None:
        async with limit:
            status = await run_job(job, cfg, out, retry_errors=retry_errors, batch=batch)
        counts[status] = counts.get(status, 0) + 1
        if on_done:
            on_done(job, status)

    if batch:
        token = _segment_limit.set(1000)
        # OpenAI batch işlerinin kaydı: süreç kapanırsa yeniden başlatınca cevaplar oradan
        async with llm_batch(
            idle=BATCH_IDLE,
            openai_state=out / "_batch" / f"openai_{step}.json",
            openai_wait=not no_wait,
        ) as openai:
            runs = asyncio.gather(*(one(j) for j in jobs))
            if no_wait and openai is not None:
                quiet = openai.settled(NO_WAIT_QUIET, check=NO_WAIT_QUIET / 12)
                settled = asyncio.ensure_future(quiet)
                await asyncio.wait({runs, settled}, return_when=asyncio.FIRST_COMPLETED)
                settled.cancel()
                if not runs.done():
                    runs.cancel()
                    waiting = len(jobs) - sum(counts.values())
                    counts["waiting"] = waiting
                with contextlib.suppress(asyncio.CancelledError):
                    await runs
                released = openai.release(lambda d: (Path(d) / "manifest.json").exists())
                counts["openai_sent"] = openai.sent
                counts["openai_received"] = openai.received
                counts["openai_pending"] = openai.waiting() + released
            else:
                await runs
        _segment_limit.reset(token)
    else:
        await asyncio.gather(*(one(j) for j in jobs))
    return counts


def collect(out: Path) -> list[dict]:
    """`out` altındaki bütün manifest'ler (durum ve maliyet tabloları için)."""
    return [
        json.loads(p.read_text(encoding="utf-8")) for p in sorted(out.glob("*/*/*/*/manifest.json"))
    ]
