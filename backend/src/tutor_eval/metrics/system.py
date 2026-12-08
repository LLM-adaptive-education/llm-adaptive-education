"""Sistem metrikleri (docs/degerlendirme_plani.md, D7): `runs/` kayıtlarından çağrı süresi,
token, maliyet, hata oranı; aşama süreleri; kural uyarıları. LLM gerekmez.

Kaynaklar:
- `llm_calls.jsonl`: `runs/` kökündeki (uygulama) ve `runs/eval/**` altındaki (üretim; Mod B
  `eval_modb` olarak ayrı) bütün kayıtlar. Model × prompt başına: çağrı, hata oranı, medyan ve
  90. yüzdelik süre, ortalama token, saniye başına çıktı token'ı, çağrı başına tahmini maliyet.
- `timings.json`: uygulama çalıştırmalarının aşama süreleri (`runs/topic_*`, `runs/lesson_*`).
  Segmentler paralel yazıldığı için segment aşamasının süresi en geç biten segmenttir.
- `llm_warnings/`: kural kimliği (P28, P43…) başına uyarı sayısı.

Maliyet, aşağıdaki fiyat tablosuyla tahmindir (1M token başına, girdi/çıktı, liste; 8 Aralık'ta
sağlayıcı sayfalarından doğrulandı). Alibaba: International (Singapur) bölgesi, `alibaba_base_url`;
ücretsiz kota (Singapur'da model başına 1M token, 90 gün) düşülmez; deepseek'te gündüz (peak,
08–22 UTC+8) fiyatı. Gemini 2.5 Flash fiyat sayfasından kalktı (1 Aralık'tan beri istekler
gemini-3.5-flash-lite'a yönleniyor, fiyatı aynı: 0,30 / 2,50, çıktıya düşünme dahil). EVREN (kurum
içi, kredi) ve Claude (abonelik) için fiyat yok.
26 Kasım'dan önceki Gemini kayıtlarında düşünme token'ları yoktur; maliyet düşük görünür.

Kullanım (backend klasöründen):
    uv run python -m tutor_eval.metrics.system [--runs ../runs] [--write]
"""

import argparse
import json
import re
import statistics
from collections import Counter, defaultdict
from pathlib import Path

from tutor.config import REPO_ROOT
from tutor.providers.llm import PROVIDERS

DEFAULT_RUNS = REPO_ROOT / "runs"
SCORES = REPO_ROOT / "eval" / "system" / "scores.json"
PRICES = {  # model → (girdi, çıktı) $/1M token
    "gemini-2.5-flash": (0.30, 2.50),
    "gpt-4.1": (2.00, 8.00),
    "gpt-4o-mini": (0.15, 0.60),
    "gpt-6-luna": (0.10, 0.50),
    "gpt-6.1-terra": (1.00, 5.00),
    "qwen4-max": (1.50, 4.50),
    "qwen3.8-flash": (0.15, 0.47),
    "deepseek-v4.1-flash": (0.30, 1.20),  # gece (off-peak) 0,15 / 0,60
    "deepseek-v4.1-flash-1017": (0.30, 1.20),
    "claude-sonnet-5-5": (2.00, 10.00),
    "claude-haiku-5-5": (0.10, 0.50),
}
FREE_PROVIDERS = {"local", "mock"}
RULE = re.compile(r"^(P\d+)")


def p90(xs: list[float]) -> float:
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(round(0.9 * (len(xs) - 1))))]


def read_calls(runs: Path) -> list[dict]:
    files = [runs / "llm_calls.jsonl", *sorted(runs.glob("eval/**/llm_calls.jsonl"))]
    out = []
    for f in files:
        if f.exists():
            parts = f.relative_to(runs).parts
            # Mod B (D6) çağrıları ayrı: 7 Aralık'ta istenen modele başka model cevap verdi
            source = (
                ("eval_modb" if parts[1:2] == ("modb",) else "eval")
                if parts[:1] == ("eval",)
                else "uygulama"
            )
            for line in f.read_text(encoding="utf-8").splitlines():
                if line.strip():
                    out.append({**json.loads(line), "source": source})
    return out


def cost(provider: str, model: str, usage: dict | None, batch: bool = False) -> float | None:
    """Çağrının maliyeti; Batch API çağrıları yarı fiyatına."""
    if provider in FREE_PROVIDERS:
        return 0.0
    price = PRICES.get(model)
    if not price or not usage:
        return None
    full = (usage["input_tokens"] * price[0] + usage["output_tokens"] * price[1]) / 1e6
    return full / 2 if batch else full


def call_table(calls: list[dict]) -> list[dict]:
    groups: dict[tuple, list[dict]] = defaultdict(list)
    for c in calls:
        # mock ve testlerin sahte sağlayıcıları (eski kayıtlarda kalmış olabilir) sayılmaz
        if c["provider"] not in PROVIDERS or c["provider"] == "mock":
            continue
        name = c["prompt_id"].split("@")[0]
        groups[(c["source"], c["provider"], c["model"], name)].append(c)
    rows = []
    for (source, provider, model, name), cs in sorted(groups.items()):
        ok = [c for c in cs if not c.get("error") and c.get("usage")]
        # batch çağrılarının süresi kuyruk beklemesidir, hız ölçümüne girmez
        timed = [c for c in ok if not c.get("batch")]
        # sağlayıcı sınırı yüzünden beklenen süre (EVREN 429/503) hıza katılmaz
        lat = [(c["latency_ms"] - c["usage"].get("wait_ms", 0)) / 1000 for c in timed]
        out_tok = [c["usage"]["output_tokens"] for c in ok]
        timed_tok = [c["usage"]["output_tokens"] for c in timed]
        costs = [
            x
            for c in ok
            if (x := cost(provider, model, c["usage"], c.get("batch", False))) is not None
        ]
        mean_in = statistics.mean(c["usage"]["input_tokens"] for c in ok) if ok else None
        thinking = [c["usage"].get("thinking_tokens", 0) for c in ok]
        mean_think = statistics.mean(thinking) if thinking else None
        rows.append(
            {
                "source": source,
                "model": f"{provider}:{model}",
                "prompt": name,
                "calls": len(cs),
                "error_rate": round(1 - len(ok) / len(cs), 3),
                "timed": len(lat),
                "median_s": round(statistics.median(lat), 1) if lat else None,
                "p90_s": round(p90(lat), 1) if lat else None,
                "mean_in": None if mean_in is None else round(mean_in),
                "mean_out": round(statistics.mean(out_tok)) if ok else None,
                "mean_thinking": None if mean_think is None else round(mean_think),
                "out_tok_per_s": round(sum(timed_tok) / sum(lat), 1) if lat and sum(lat) else None,
                "cost_per_call": round(statistics.mean(costs), 4) if costs else None,
            }
        )
    return rows


def stage_table(runs: Path) -> list[dict]:
    stages: dict[str, list[float]] = defaultdict(list)
    for f in runs.glob("*/timings.json"):
        t = json.loads(f.read_text(encoding="utf-8"))
        segs = [v for k, v in t.items() if k.startswith("segment_")]
        for k, v in t.items():
            if not k.startswith("segment_"):
                stages[k].append(v)
        if segs:
            stages["segments (hepsi)"].append(max(segs))
    return [
        {
            "stage": k,
            "runs": len(v),
            "median_s": round(statistics.median(v), 1),
            "p90_s": round(p90(v), 1),
        }
        for k, v in sorted(stages.items())
    ]


def warning_table(runs: Path) -> list[dict]:
    counts: Counter = Counter()
    for d in [runs / "llm_warnings", *runs.glob("eval/**/llm_warnings")]:
        for f in d.glob("*.json"):
            w = json.loads(f.read_text(encoding="utf-8"))
            prompt = w["prompt_id"].split("@")[0]
            for msg in w["warnings"]:
                m = RULE.match(msg)
                counts[(prompt, m.group(1) if m else "diğer")] += 1
    return [{"prompt": p, "rule": r, "count": n} for (p, r), n in counts.most_common()]


def markdown(rows: list[dict]) -> str:
    if not rows:
        return "(kayıt yok)"
    keys = list(rows[0])
    lines = ["| " + " | ".join(keys) + " |", "|" + "---|" * len(keys)]
    for r in rows:
        lines.append("| " + " | ".join("" if r[k] is None else str(r[k]) for k in keys) + " |")
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--runs", type=Path, default=DEFAULT_RUNS)
    parser.add_argument("--write", action="store_true", help=f"sonuçları {SCORES} dosyasına yaz")
    args = parser.parse_args()
    result = {
        "calls": call_table(read_calls(args.runs)),
        "stages": stage_table(args.runs),
        "warnings": warning_table(args.runs),
    }
    for title, key in (
        ("Çağrılar", "calls"),
        ("Aşama süreleri (uygulama)", "stages"),
        ("Kural uyarıları", "warnings"),
    ):
        print(f"\n## {title}\n\n{markdown(result[key])}")
    if args.write:
        SCORES.parent.mkdir(parents=True, exist_ok=True)
        SCORES.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", "utf-8")
        print(f"\nyazıldı: {SCORES.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
