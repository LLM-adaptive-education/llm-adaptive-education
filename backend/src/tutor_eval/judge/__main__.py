"""Hakem iş akışının komutları (orkestratör talimatı: eval/judge/ORKESTRATOR.md).

Kullanım (backend klasöründen):
    uv run python -m tutor_eval.judge prepare                 # bütün görevlerin maddeleri
    uv run python -m tutor_eval.judge prepare-verify          # sadakat aşama 2 (aşama 1'den sonra)
    uv run python -m tutor_eval.judge prepare-perturb         # bilinen hata ekleme maddeleri
    uv run python -m tutor_eval.judge human-form              # insan etiketleme formu (HTML)
    uv run python -m tutor_eval.judge next TASK JUDGE [--set all|calib|pilot|repeat] [--n 5]
    uv run python -m tutor_eval.judge run TASK JUDGE [--set …] [--effort low]  # orkestratörsüz
    uv run python -m tutor_eval.judge log TASK JUDGE ID...     # orkestratörün grup kaydı
    uv run python -m tutor_eval.judge validate TASK JUDGE [--repeat]
    uv run python -m tutor_eval.judge retire TASK JUDGE [--repeat]   # düzeltilemeyeni kenara al
    uv run python -m tutor_eval.judge status
    uv run python -m tutor_eval.judge aggregate [--write]
"""

import argparse
import json
from pathlib import Path

from tutor.config import REPO_ROOT

from . import TASKS
from .items import build_all, verify_items, write_items
from .store import ROOT, load_answer, log_batch, pending, records, retire_invalid, summary, validate

RUNS = REPO_ROOT / "runs" / "eval"
SCORES = REPO_ROOT / "eval" / "judge" / "scores.json"


def main() -> None:
    ap = argparse.ArgumentParser(prog="tutor_eval.judge")
    ap.add_argument("--root", type=Path, default=ROOT)
    ap.add_argument("--runs", type=Path, default=RUNS)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("prepare")
    p = sub.add_parser("prepare-perturb")
    p.add_argument("--dry-run", action="store_true", help="yazma, yalnızca say ve örnek göster")
    sub.add_parser("human-form")
    p = sub.add_parser("prepare-verify")
    p.add_argument("--judge", default="haiku")
    p = sub.add_parser("next")
    p.add_argument("task", choices=list(TASKS))
    p.add_argument("judge", choices=["haiku", "sonnet"])
    p.add_argument("--set", default="all", choices=["all", "calib", "pilot", "repeat", "perturb"])
    p.add_argument("--n", type=int, default=5)
    p = sub.add_parser("run", help="orkestratörsüz: her grup için ayrı bir `claude -p`")
    p.add_argument("task", choices=list(TASKS))
    p.add_argument("judge", choices=["haiku", "sonnet"])
    p.add_argument("--set", default="all", choices=["all", "calib", "pilot", "repeat", "perturb"])
    p.add_argument("--n", type=int, default=None, help="grup büyüklüğü (varsayılan: görev tablosu)")
    p.add_argument("--parallel", type=int, default=4)
    p.add_argument("--max-groups", type=int, default=None)
    p.add_argument("--claude-cmd", default="claude", help="test için sahte komut verilebilir")
    p.add_argument("--dry-run", action="store_true", help="çalıştırma, komutu göster")
    p.add_argument(
        "--effort",
        default="",
        choices=["", "default", "low", "medium", "high"],
        help="düşünme seviyesi (varsayılan: Sonnet low, Haiku CLI varsayılanı; default: CLI'ninki)",
    )
    p = sub.add_parser("log")
    p.add_argument("task", choices=list(TASKS))
    p.add_argument("judge")
    p.add_argument("ids", nargs="+")
    p.add_argument("--note", default="")
    for name in ("validate", "retire"):
        p = sub.add_parser(name)
        p.add_argument("task", choices=list(TASKS))
        p.add_argument("judge", choices=["haiku", "sonnet"])
        p.add_argument("--repeat", action="store_true")
    sub.add_parser("status")
    p = sub.add_parser("aggregate")
    p.add_argument("--write", action="store_true")
    args = ap.parse_args()
    root: Path = args.root

    if args.cmd == "prepare":
        for task, items in build_all(args.runs).items():
            new = write_items(root, task, items)
            print(f"{task}: {len(items)} madde ({new} yeni)")
    elif args.cmd == "prepare-perturb":
        from .perturb import build

        for task, items in build(root).items():
            kinds: dict[str, int] = {}
            for it in items:
                kinds[it.ctx["perturb"]] = kinds.get(it.ctx["perturb"], 0) + 1
            new = 0 if args.dry_run else write_items(root, task, items)
            print(f"{task}: {len(items)} madde {kinds} ({new} yeni)")
    elif args.cmd == "human-form":
        from .human import build_form

        out = root / "insan" / "form.html"
        info = build_form(root, out)
        print(json.dumps(info, ensure_ascii=False))
        print(f"form: {out}")
        print(f"etiket dosyasını (Dışa aktar) buraya koy: {root / 'insan'}/etiket_<ad>.json")
    elif args.cmd == "prepare-verify":
        stage1 = []
        for rec in records(root, "judge_faithfulness"):
            if "unsampled" in rec["sets"]:  # kapsam dışı (store.SAMPLE_HALF)
                continue
            out = load_answer(root, "judge_faithfulness", args.judge, rec)
            if out is not None:
                v = json.loads(
                    (root / "judge_faithfulness" / "variables" / f"{rec['id']}.json").read_text(
                        encoding="utf-8"
                    )
                )
                stage1.append((rec, v, out))
        items = verify_items(stage1)
        new = write_items(root, "judge_faithfulness_verify", items)
        print(
            f"judge_faithfulness_verify: {len(items)} madde ({new} yeni), {len(stage1)} segmentten"
        )
    elif args.cmd == "next":
        print(
            json.dumps(
                pending(root, args.task, args.judge, args.set, args.n), ensure_ascii=False, indent=1
            )
        )
    elif args.cmd == "run":
        import shlex

        from .runner import run

        result = run(
            root,
            args.task,
            args.judge,
            args.set,
            args.n,
            args.parallel,
            args.max_groups,
            shlex.split(args.claude_cmd),
            args.dry_run,
            effort=None if args.effort == "default" else args.effort,
        )
        print(json.dumps(result, ensure_ascii=False), flush=True)
        if result.get("stopped"):
            raise SystemExit(3)  # kabuk döngüsü sonraki göreve geçmesin (`|| break`)
    elif args.cmd == "log":
        print(
            json.dumps(
                log_batch(root, args.task, args.judge, args.ids, args.note), ensure_ascii=False
            )
        )
    elif args.cmd == "validate":
        status = validate(root, args.task, args.judge, args.repeat)
        counts: dict[str, int] = {}
        for s in status.values():
            counts[s["state"]] = counts.get(s["state"], 0) + 1
        print(json.dumps(counts, ensure_ascii=False))
        for item_id, s in status.items():
            if s["state"] == "invalid":
                print(f"  {item_id}: " + " | ".join(s["errors"][:3]))
    elif args.cmd == "retire":
        print(f"{retire_invalid(root, args.task, args.judge, args.repeat)} cevap kenara alındı")
    elif args.cmd == "status":
        for task, row in summary(root).items():
            print(task, json.dumps(row, ensure_ascii=False))
    elif args.cmd == "aggregate":
        from .aggregate import all_scores

        scores = all_scores(root)
        text = json.dumps(scores, ensure_ascii=False, indent=1)
        if args.write:
            SCORES.parent.mkdir(parents=True, exist_ok=True)
            SCORES.write_text(text + "\n", encoding="utf-8")
            print(f"yazıldı: {SCORES}")
        else:
            print(text)


if __name__ == "__main__":
    main()
