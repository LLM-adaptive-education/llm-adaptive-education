"""Değerlendirme üretimi komut satırı (backend klasöründen):

    uv run python -m tutor_eval.generate run --steps agent1 [--models gemini:gemini-2.5-flash]
    uv run python -m tutor_eval.generate status

`run`: adımları sırayla çalıştırır (agent1 → agent2 → agent3 → ton → modb). Biten çalıştırma
atlanır; `--retry-errors` başarısızları yeniden dener. Gerçek üretimde çalışma dizini temiz
olmalı (commit'lenmemiş değişiklik varsa çıktı hangi kodla üretildiği belli olmaz) ve her model
gerçek sağlayıcıya gitmeli; mock'a düşen model varsa durur. Ücretsiz deneme için:

    uv run python -m tutor_eval.generate run --steps agent1 agent2 agent3 ton modb \\
        --out ../runs/eval_mock --allow-mock

`--batch`: Gemini ve OpenAI'nin yapılandırılmış çıktı çağrıları Batch API ile gider (yarı
fiyatına; süre ölçümü anlamsızlaşır, manifest'te `batch: true`). Diğer sağlayıcılar etkilenmez.
`--no-wait` (yalnızca OpenAI): istekler gönderilir, cevap beklenmez; süreç biter. Aynı komut
sonra yeniden çalıştırılınca gelen cevaplar alınır, gerekiyorsa (şemaya uymayan cevap, sonraki
segmentler) yeni istekler gönderilir. Bilgisayar arada kapalı olabilir.

Yerel modellerde donanım bilgisi `EVAL_HARDWARE` ortam değişkeniyle verilir
(ör. "Kaggle 2xT4, AWQ 4-bit"); manifest'e yazılır.
"""

import argparse
import asyncio
from pathlib import Path

from tutor.config import REPO_ROOT

from . import STEPS, Job, collect, git_state, load_config, plan_jobs, provider_used, run_step

DEFAULT_CONFIG = REPO_ROOT / "eval" / "generation.json"
DEFAULT_OUT = REPO_ROOT / "runs" / "eval"


def cmd_run(args: argparse.Namespace) -> None:
    cfg = load_config(args.config)
    models = args.models or None
    targets = sorted({j.model for step in args.steps for j in plan_jobs(cfg, step, models)})
    mocked = [m for m in targets if provider_used(m) == "mock"]
    if mocked and not args.allow_mock:
        raise SystemExit(
            "anahtarı ya da sunucusu tanımlı olmayan modeller mock'a düşer: "
            + ", ".join(mocked)
            + "\n(.env'i kontrol et; ücretsiz deneme için --allow-mock ve ayrı bir --out)"
        )
    if args.no_wait:
        if not args.batch:
            raise SystemExit("--no-wait yalnızca --batch ile")
        others = [m for m in targets if not m.startswith("openai:")]
        if others:
            raise SystemExit("--no-wait yalnızca OpenAI modelleriyle: " + ", ".join(others))
    git = git_state()
    if git["dirty"] and not (args.allow_dirty or args.allow_mock):
        raise SystemExit("çalışma dizininde commit'lenmemiş değişiklik var (--allow-dirty)")
    print(f"commit {git['commit'][:8]} {' '.join(git['tags'])} · çıktı: {args.out}")

    def on_done(job: Job, status: str) -> None:
        extra = f" {job.profile or ''}{('/' + job.tone) if job.tone else ''}"
        print(f"  {status:13} {job.step} {job.topic} {job.model} r{job.repeat}{extra}")

    for step in args.steps:
        print(f"== {step}")
        counts = asyncio.run(
            run_step(
                cfg,
                args.out,
                step,
                models=models,
                concurrency=args.concurrency,
                retry_errors=args.retry_errors,
                batch=args.batch,
                no_wait=args.no_wait,
                on_done=on_done,
            )
        )
        print(f"   {step}: " + ", ".join(f"{k} {v}" for k, v in sorted(counts.items())))


def cmd_status(args: argparse.Namespace) -> None:
    cfg = load_config(args.config)
    manifests = collect(args.out)
    print(
        "| adım | model | planlanan | ok | hata | çağrı | girdi tok | çıktı tok | "
        "düşünme tok | süre (sn) |"
    )
    print("|---|---|---|---|---|---|---|---|---|---|")
    for step in STEPS:
        planned: dict[str, int] = {}
        for j in plan_jobs(cfg, step):
            planned[j.model] = planned.get(j.model, 0) + 1
        for model, n in planned.items():
            ms = [m for m in manifests if m["step"] == step and m["model"] == model]
            if not ms:
                print(f"| {step} | {model} | {n} | 0 | 0 | | | | | |")
                continue
            calls = [m["calls"] for m in ms]
            print(
                f"| {step} | {model} | {n} | {sum(m['status'] == 'ok' for m in ms)} | "
                f"{sum(m['status'] == 'error' for m in ms)} | {sum(c['count'] for c in calls)} | "
                f"{sum(c['input_tokens'] for c in calls)} | "
                f"{sum(c['output_tokens'] for c in calls)} | "
                f"{sum(c['thinking_tokens'] for c in calls)} | "
                f"{sum(m['seconds'] for m in ms):.0f} |"
            )


def main() -> None:
    parser = argparse.ArgumentParser(prog="tutor_eval.generate", description=__doc__.split("\n")[0])
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    sub = parser.add_subparsers(dest="command", required=True)

    run = sub.add_parser("run", help="çıktı üret")
    run.add_argument("--steps", nargs="+", choices=STEPS, required=True)
    run.add_argument("--models", nargs="+", help="yapılandırmadaki listenin yerine")
    run.add_argument("--concurrency", type=int, default=2, help="aynı anda çalıştırma sayısı")
    run.add_argument("--retry-errors", action="store_true")
    run.add_argument("--allow-mock", action="store_true", help="mock'a düşen modellere izin ver")
    run.add_argument("--allow-dirty", action="store_true")
    run.add_argument(
        "--batch",
        action="store_true",
        help="Gemini ve OpenAI çağrıları Batch API ile (yarı fiyatına; cevap dakikalar-saatler)",
    )
    run.add_argument(
        "--no-wait",
        action="store_true",
        help="OpenAI batch: gönder ve çık; aynı komut sonra cevapları alır",
    )
    run.set_defaults(func=cmd_run)

    status = sub.add_parser("status", help="durum ve çağrı özeti")
    status.set_defaults(func=cmd_status)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
