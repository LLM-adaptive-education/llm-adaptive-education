import json
from pathlib import Path

import pytest

from tutor.config import REPO_ROOT, settings
from tutor_eval.generate import Config, Job, plan_jobs, run_job, run_step


@pytest.fixture
def cfg():
    return Config(
        base_model="gemini:gemini-2.5-flash",
        topics_dir=REPO_ROOT / "eval" / "concept_maps" / "topics",
        topics=["fotosentez"],
        profiles=["a", "b"],
        tone_profile="a",
        tones=["formal", "friendly_humorous"],
        repeats={"agent1": 1, "agent2": 1, "agent3": 1, "ton": 1, "modb": 1},
        modb_models=["gemini:gemini-2.5-flash"],
        models=["gemini:gemini-2.5-flash", "openai:gpt-4.1"],
    )


@pytest.fixture(autouse=True)
def tmp_runs(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "runs_dir", tmp_path / "runs")
    monkeypatch.setattr(settings, "mock_llm_delay_seconds", 0)


def manifest(out, job: Job) -> dict:
    return json.loads((job.dir(out) / "manifest.json").read_text())


def test_plan_jobs_counts_and_base_first(cfg):
    jobs = plan_jobs(cfg, "agent2")
    assert len(jobs) == 2 * 1 * 2  # model × konu × profil
    assert jobs[0].model == cfg.base_model
    assert len(plan_jobs(cfg, "ton")) == 2 * 2  # model × ton
    assert {j.model for j in plan_jobs(cfg, "modb")} == {cfg.base_model}


def test_ton_topics_limits_only_ton(cfg):
    cfg.topics = ["fotosentez", "turev"]
    cfg.ton_topics = ["turev"]
    assert {j.topic for j in plan_jobs(cfg, "ton")} == {"turev"}
    assert {j.topic for j in plan_jobs(cfg, "agent2")} == {"fotosentez", "turev"}


async def test_batch_flag_without_key_runs_mock_and_is_recorded(cfg, tmp_path):
    out = tmp_path / "eval"
    cfg.models.append("alibaba:qwen3.8-flash")
    assert set(await run_step(cfg, out, "agent1", batch=True)) == {"ok"}
    m = manifest(out, Job("agent1", "fotosentez", cfg.base_model, 1))
    assert m["batch"] is True
    assert manifest(out, Job("agent1", "fotosentez", "openai:gpt-4.1", 1))["batch"] is True
    # Batch API yalnızca Gemini ve OpenAI'de; diğerleri normal istekle
    assert manifest(out, Job("agent1", "fotosentez", "alibaba:qwen3.8-flash", 1))["batch"] is False


async def test_no_wait_sends_and_exits_without_manifest(cfg, tmp_path, monkeypatch):
    # Gönder ve çık: OpenAI istekleri gönderilir, manifest yazılmaz; iş sürerken yeniden
    # çalıştırmak aynı istekleri (aynı gövde ve klasör) yeniden göndermez.
    from test_llm_providers import _FakeOpenAIBatchAPI

    from tutor.providers.llm import openai_batch
    from tutor_eval import generate

    monkeypatch.setattr(settings, "openai_api_key", "test")
    monkeypatch.setattr(generate, "BATCH_IDLE", 0.05)
    monkeypatch.setattr(generate, "NO_WAIT_QUIET", 0.3)
    remote: dict = {}
    fakes: list = []

    def fake_client(**kwargs):
        fakes.append(_FakeOpenAIBatchAPI(remote, hold=True))
        return fakes[-1]

    monkeypatch.setattr(openai_batch, "AsyncOpenAI", fake_client)
    out = tmp_path / "eval"
    jobs = plan_jobs(cfg, "agent1", ["openai:gpt-4.1"])
    counts = await run_step(cfg, out, "agent1", models=["openai:gpt-4.1"], batch=True, no_wait=True)
    assert counts["waiting"] == len(jobs) == counts["openai_sent"] == counts["openai_pending"]
    assert not list(out.glob("agent1/*/*/*/manifest.json"))
    again = await run_step(cfg, out, "agent1", models=["openai:gpt-4.1"], batch=True, no_wait=True)
    assert again["openai_sent"] == 0 and again["waiting"] == len(jobs)
    assert fakes[-1].created == []


async def test_no_wait_keeps_answers_of_unfinished_runs(tmp_path, monkeypatch):
    # Bir çalıştırmanın bazı istekleri bitti, diğeri sürüyor: çalıştırma bitmediği için
    # kullanılan cevaplar kayıtta kullanılmamış kalır; sonraki çalıştırma yeniden göndermez.
    import asyncio

    from test_llm_providers import Out, _FakeOpenAIBatchAPI

    from tutor.providers.llm import get_llm_client, llm_batch, log_calls_to

    monkeypatch.setattr(settings, "openai_api_key", "test")
    state = tmp_path / "openai.json"
    remote: dict = {}
    run_dir = tmp_path / "job"

    async def run(fake, users):
        async with llm_batch(idle=0.05, poll=0.01, openai_state=state, openai_wait=False) as b:
            b.client = fake
            with log_calls_to(run_dir):
                client = get_llm_client("openai")
                calls = [
                    asyncio.ensure_future(
                        client.generate(
                            prompt_id="p", system="s", user=u, output_type=Out, model="m"
                        )
                    )
                    for u in users
                ]
                settled = asyncio.ensure_future(b.settled(quiet=0.2, check=0.02))
                await asyncio.wait({*calls, settled}, return_when=asyncio.ALL_COMPLETED, timeout=2)
                settled.cancel()
                for c in calls:
                    c.cancel()
            released = b.release(lambda d: (Path(d) / "manifest.json").exists())
            return b, released

    first = _FakeOpenAIBatchAPI(remote)  # "bir" hemen biter
    await run(first, ["bir"])
    held = _FakeOpenAIBatchAPI(remote, hold_new=True)  # "iki" sürüyor; çalıştırma bitmedi
    b, released = await run(held, ["bir", "iki"])
    assert released == 1 and len(held.created) == 1  # yalnızca "iki" gönderildi
    again = _FakeOpenAIBatchAPI(remote, hold=True)
    b, _ = await run(again, ["bir", "iki"])
    assert again.created == []  # "bir"in cevabı kayıttan, "iki" bekliyor


async def test_steps_chain_and_write_manifests(cfg, tmp_path):
    out = tmp_path / "eval"
    for step in ("agent1", "agent2", "agent3", "ton"):
        counts = await run_step(cfg, out, step, concurrency=4)
        assert set(counts) == {"ok"}, (step, counts)

    a3 = Job("agent3", "fotosentez", "openai:gpt-4.1", 1, profile="a")
    m = manifest(out, a3)
    assert m["status"] == "ok" and m["provider_used"] == "mock"
    assert m["base"]["agent2"] == "agent2/fotosentez/gemini__gemini-2.5-flash/a_r1"
    assert m["calls"]["count"] >= 1 and m["prompts"]["segment_writer"].startswith("segment_writer@")
    d = a3.dir(out)
    assert list(d.glob("segment_*.json")) and list((d / "llm_payloads").glob("*.json"))

    # Plan koddur: aynı konu paketi ve profil her modelde aynı planı verir.
    base_plan = Job("agent2", "fotosentez", cfg.base_model, 1, profile="a").dir(out)
    assert (d / "05_plan.json").read_text() == (base_plan / "05_plan.json").read_text()

    ton = Job("ton", "fotosentez", "openai:gpt-4.1", 1, profile="a", tone="formal")
    assert json.loads((ton.dir(out) / "05_plan.json").read_text())["tone"] == "formal"

    # Biten çalıştırma atlanır.
    assert await run_job(a3, cfg, out) == "skipped"
    # Çağrılar yalnızca çalıştırma klasörlerine yazılır.
    assert not (settings.runs_dir / "llm_calls.jsonl").exists()


async def test_missing_base_is_reported(cfg, tmp_path):
    job = Job("agent3", "fotosentez", "openai:gpt-4.1", 1, profile="a")
    assert await run_job(job, cfg, tmp_path / "eval") == "missing_base"
    assert not job.dir(tmp_path / "eval").exists()


async def test_failed_run_is_recorded(cfg, tmp_path, monkeypatch):
    from tutor_eval import generate

    async def boom(*args):
        raise RuntimeError("sağlayıcı yok")

    monkeypatch.setitem(generate.STEP_FUNCS, "agent1", boom)
    job = Job("agent1", "fotosentez", cfg.base_model, 1)
    out = tmp_path / "eval"
    assert await run_job(job, cfg, out) == "error"
    assert manifest(out, job)["error"] == "RuntimeError: sağlayıcı yok"
    assert await run_job(job, cfg, out) == "skipped"
    assert await run_job(job, cfg, out, retry_errors=True) == "error"
