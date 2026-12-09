"""Model karar matrisi (docs/degerlendirme_plani.md, D9). LLM gerekmez; diğer betiklerin
`scores.json` dosyalarını birleştirir:
`eval/judge` (hakem), `eval/agent1`, `eval/content` ve `eval/system` (kod).

- Rol başına (Agent 1, 2, 3) model satırları: kalite, medyan ve 90. yüzdelik süre, liste fiyatıyla
  çağrı başına maliyet, hata oranı (geçersiz JSON ya da API hatası).
- Kalite: Agent 2 ve 3'te ikili karşılaştırmanın Bradley–Terry puanı; karşılaştırma için ortalama
  bir modele karşı kazanma olasılığına çevrilir (q = 1 / (1 + e^−bt)). Agent 1'de tek bir kalite
  sayısı yok (çözücü tavanda, kavram haritası F1'i bu modellerle ölçülmedi); kural metrikleri
  yan yana verilir.
- Tek modelli yapılandırma: toplam bekleme = konu hazırlığı (Agent 1 medyanı) + dersin başlaması
  (Agent 2 medyanı + Agent 3 medyanı). Oynatıcı ilk segment hazır olunca başlar, kalan segmentler
  oynatılırken yazılır (8 Aralık, uçtan uca ölçüm; önceki tanım Agent 3'ün 90. yüzdeliğiydi);
  ders başına maliyet = Agent 1 + Agent 2 + ders başına ortalama segment × Agent 3.
- Batch API ile üretilen çağrıların süresi kuyruk beklemesidir: Gemini Agent 2/3 süresi uygulama
  kayıtlarından (`runs/` kökü, 1 Aralık'tan önce) alınır; gpt-6-luna Agent 1/2'de yalnızca birkaç
  Batch dışı çağrı vardır (işaretli); gpt-6.1-terra'nın süresi yoktur. Maliyet liste fiyatıyla
  (Batch indirimi yok; fiyatlar `system.PRICES`, 8 Aralık) hesaplanır; EVREN için fiyat yok.
- Karar kuralları planda sonuçlardan önce sabitlendi (%10 kalite payı, 3 dk bekleme).
- Konu türü ve kaynak uzunluğu kırılımı: Agent 3 karşılaştırmaları konu alt kümelerinde.

Kullanım (backend klasöründen):
    uv run python -m tutor_eval.metrics.decision [--write]
`--write`: `eval/decision/scores.json`, `matrix.md` ve SVG grafikler.
"""

import argparse
import json
import math
from html import escape
from pathlib import Path

from tutor.config import REPO_ROOT
from tutor_eval.judge.aggregate import pairwise_scores
from tutor_eval.judge.items import DEFAULT_JUDGE

from .system import FREE_PROVIDERS, PRICES

EVAL = REPO_ROOT / "eval"
JUDGE_ROOT = REPO_ROOT / "runs" / "eval_judge"
OUT = EVAL / "decision"
ROLES = {"agent1": "topic_package", "agent2": "storyboard", "agent3": "segment_writer"}
QUALITY_MARGIN, MAX_WAIT_S = 0.10, 180  # plan, D9 (sonuçlardan önce sabitlendi)
DOMESTIC = ("evren:", "local:")
TOPIC_SPLITS = {
    "sayısal": {"newton", "turev"},
    "sözel": {"kurtulus_savasi", "ipek_yolu", "fotosentez", "isg_korunma"},
    "kısa kaynak": {"fotosentez", "turev"},  # ~1.250–1.500 kelime
    "uzun kaynak": {"newton", "kurtulus_savasi", "ipek_yolu", "isg_korunma"},  # ~2.300–2.700
}
LOCAL_MEMORY = {  # Kaggle'da kullanılan biçim (degerlendirme_plani.md)
    "local:Qwen/Qwen2.5-7B-Instruct": "fp16, ~16 GB (24 GB sınıfı)",
    "local:Qwen/Qwen2.5-14B-Instruct": "AWQ 4 bit, ~10 GB (16–24 GB sınıfı)",
}


def _load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def canonical(model: str) -> str:
    """Tarihli sürüm adı (Agent 3'te deepseek) ana adla birleşir."""
    return model.removesuffix("-1017")


def win_prob(bt: float | None) -> float | None:
    return None if bt is None else round(1 / (1 + math.exp(-bt)), 3)


def list_cost(model: str, row: dict) -> float | None:
    provider, name = model.split(":", 1)
    if provider in FREE_PROVIDERS:
        return 0.0
    price = PRICES.get(name)
    if not price or row.get("mean_in") is None:
        return None
    return round((row["mean_in"] * price[0] + row["mean_out"] * price[1]) / 1e6, 4)


def call_rows(system: dict) -> dict[tuple[str, str], dict]:
    """(model, rol) → süre ve maliyet; Batch çağrılarında süre uygulama kayıtlarından."""
    app = {(r["model"], r["prompt"]): r for r in system["calls"] if r["source"] == "uygulama"}
    out = {}
    for r in system["calls"]:
        role = next((k for k, v in ROLES.items() if v == r["prompt"]), None)
        if r["source"] != "eval" or role is None:
            continue
        model = canonical(r["model"])
        row = {
            "calls": r["calls"],
            "error_rate": r["error_rate"],
            "median_s": r["median_s"],
            "p90_s": r["p90_s"],
            "timed": r.get("timed"),
            "latency_from": "eval",
            "cost_per_call": list_cost(model, r),
            "mean_out": r["mean_out"],
        }
        if (r.get("timed") or 0) < 5 and (model, r["prompt"]) in app:
            a = app[(model, r["prompt"])]
            row |= {
                "median_s": a["median_s"],
                "p90_s": a["p90_s"],
                "timed": a.get("timed"),
                "latency_from": "uygulama",
            }
        elif r.get("timed"):
            if r["timed"] < 5:
                row["latency_from"] = f"eval (yalnızca {r['timed']} çağrı; gerisi Batch)"
        else:
            row |= {"median_s": None, "p90_s": None, "latency_from": "yok (Batch)"}
        out[(model, role)] = row
    return out


def pareto(rows: list[dict], quality: str, cost: str) -> set[str]:
    """Pareto sınırı: hem daha iyi hem daha hızlı/ucuz (biri eşit olabilir) model yok."""
    pts = [r for r in rows if r.get(quality) is not None and r.get(cost) is not None]
    front = set()
    for r in pts:
        dominated = any(
            o is not r
            and o[quality] >= r[quality]
            and o[cost] <= r[cost]
            and (o[quality] > r[quality] or o[cost] < r[cost])
            for o in pts
        )
        if not dominated:
            front.add(r["model"])
    return front


def build() -> dict:
    judge = _load(EVAL / "judge" / "scores.json")
    agent1 = {r["model"]: r for r in _load(EVAL / "agent1" / "scores.json")["summary"]}
    content = {canonical(r["model"]): r for r in _load(EVAL / "content" / "scores.json")["agent3"]}
    plan_fit = {r["model"]: r for r in _load(EVAL / "content" / "scores.json")["agent2_plan_fit"]}
    calls = call_rows(_load(EVAL / "system" / "scores.json"))
    faith = judge["faithfulness"]
    models = sorted(judge["pairwise_agent3"]["models"])
    seg_per_lesson = sum(c["segments"] for c in content.values()) / sum(
        c["lessons"] for c in content.values()
    )

    roles: dict[str, list[dict]] = {k: [] for k in ROLES}
    for m in models:
        a1 = agent1.get(m, {})
        c = calls.get((m, "agent1"), {})
        roles["agent1"].append(
            {
                "model": m,
                **{k: c.get(k) for k in ("median_s", "p90_s", "latency_from", "cost_per_call")},
                "error_rate": c.get("error_rate"),
                "runs_ok": f"{a1.get('ok')}/{a1.get('runs')}",
                "p43_violations": a1.get("p43_violations"),
                "overview_mains": a1.get("overview_mains"),
                "cycles": a1.get("cycles"),
                "unmeasured_mains": a1.get("unmeasured_mains"),
                "longest_correct_rate": a1.get("longest_correct_rate"),
                "solver_source": judge["solver"].get(m, {}).get("source", {}).get("accuracy"),
            }
        )
        for role, key, check in (
            ("agent2", "pairwise_agent2", "storyboard_checklist"),
            ("agent3", "pairwise_agent3", "segment_checklist"),
        ):
            bt = judge[key]["models"].get(m, {})
            c = calls.get((m, role), {})
            row = {
                "model": m,
                "bt": bt.get("bt"),
                "ci95": bt.get("ci95"),
                "quality": win_prob(bt.get("bt")),
                "checklist": judge[check].get(m, {}).get("mean"),
                **{k: c.get(k) for k in ("median_s", "p90_s", "latency_from", "cost_per_call")},
                "error_rate": c.get("error_rate"),
            }
            if role == "agent2":
                pf = plan_fit.get(m, {})
                row |= {
                    "p16_duration_ok": pf.get("p16_duration_ok"),
                    "p17_worked_example": pf.get("p17_worked_example"),
                }
            else:
                f, ct = faith.get(m, {}), content.get(m, {})
                row |= {
                    "lesson_checklist": judge["lesson_checklist"].get(m, {}).get("mean"),
                    "supported_rate": f.get("supported_rate"),
                    "contradicted": f.get("contradicted"),
                    "atesman_spoken": ct.get("atesman_spoken"),
                    "duration_ratio": ct.get("duration_ratio"),
                }
            roles[role].append(row)

    configs = []
    for m in models:
        r = {role: next(x for x in roles[role] if x["model"] == m) for role in ROLES}
        waits = [r["agent1"]["median_s"], r["agent2"]["median_s"], r["agent3"]["median_s"]]
        costs = [r["agent1"]["cost_per_call"], r["agent2"]["cost_per_call"]]
        a3_cost = r["agent3"]["cost_per_call"]
        configs.append(
            {
                "model": m,
                "quality_agent3": r["agent3"]["quality"],
                "quality_agent2": r["agent2"]["quality"],
                "wait_s": None if None in waits else round(sum(waits), 1),
                "topic_wait_s": waits[0],
                "lesson_start_s": None if None in waits[1:] else round(sum(waits[1:]), 1),
                "cost_per_lesson": None
                if None in costs or a3_cost is None
                else round(sum(costs) + seg_per_lesson * a3_cost, 4),
                "domestic": m.startswith(DOMESTIC),
                "local_memory": LOCAL_MEMORY.get(m),
            }
        )

    for role in ("agent2", "agent3"):
        for kind, col in (("speed", "median_s"), ("cost", "cost_per_call")):
            front = pareto(roles[role], "quality", col)
            for row in roles[role]:
                row[f"pareto_{kind}"] = row["model"] in front

    breakdown = {}
    task = "judge_pairwise_segment"
    for name, topics in TOPIC_SPLITS.items():
        s = pairwise_scores(JUDGE_ROOT, task, DEFAULT_JUDGE[task], topics)
        breakdown[name] = {
            "games": s.get("games"),
            "models": {m: v["bt"] for m, v in s.get("models", {}).items()},
        }
    return {
        "segments_per_lesson": round(seg_per_lesson, 2),
        "roles": roles,
        "configs": configs,
        "recommendations": recommend(configs),
        "agent3_breakdown": breakdown,
    }


def recommend(configs: list[dict]) -> dict:
    """Plandaki karar kuralları (D9), tek modelli yapılandırmalarla."""
    ok = [c for c in configs if c["quality_agent3"] is not None]
    timed = [c for c in ok if c["wait_s"] is not None and c["wait_s"] <= MAX_WAIT_S]
    default = max(timed, key=lambda c: c["quality_agent3"]) if timed else None
    rec: dict = {"default": default and default["model"]}
    if default:
        floor = default["quality_agent3"] * (1 - QUALITY_MARGIN)
        good = [c for c in ok if c["quality_agent3"] >= floor]
        fast = [c for c in good if c["wait_s"] is not None]
        cheap = [c for c in good if c["cost_per_lesson"] is not None]
        rec |= {
            "quality_floor": round(floor, 3),
            "fast": min(fast, key=lambda c: c["wait_s"])["model"] if fast else None,
            "cheap": min(cheap, key=lambda c: c["cost_per_lesson"])["model"] if cheap else None,
            "cheap_unpriced": sorted(c["model"] for c in good if c["cost_per_lesson"] is None),
        }
    dom = [c for c in ok if c["domestic"]]
    loc = [c for c in ok if c["model"].startswith("local:")]
    rec["domestic"] = max(dom, key=lambda c: c["quality_agent3"])["model"] if dom else None
    rec["local"] = max(loc, key=lambda c: c["quality_agent3"])["model"] if loc else None
    return rec


# --- Çıktılar ---


def _fmt(v) -> str:
    if v is None:
        return "—"
    if isinstance(v, bool):
        return "✓" if v else ""
    if isinstance(v, list):
        return "[" + ", ".join(map(str, v)) + "]"
    return str(v)


def table(rows: list[dict], keys: list[str]) -> str:
    lines = ["| " + " | ".join(keys) + " |", "|" + "---|" * len(keys)]
    lines += ["| " + " | ".join(_fmt(r.get(k)) for k in keys) + " |" for r in rows]
    return "\n".join(lines)


def markdown(result: dict) -> str:
    roles = result["roles"]
    by_q = {k: sorted(v, key=lambda r: -(r.get("quality") or -1)) for k, v in roles.items()}
    parts = [
        "# Model karar matrisi (D9)\n",
        "Üreten: `python -m tutor_eval.metrics.decision --write`. Kalite q: ortalama bir modele "
        "karşı kazanma olasılığı (Bradley–Terry). Süre saniye, maliyet $ (liste fiyatı). "
        "Pareto: başka bir model hem daha iyi hem daha hızlı/ucuz değil.\n",
        "## Agent 3 (segment metni)\n",
        table(
            by_q["agent3"],
            [
                "model",
                "quality",
                "ci95",
                "checklist",
                "lesson_checklist",
                "supported_rate",
                "contradicted",
                "atesman_spoken",
                "duration_ratio",
                "median_s",
                "p90_s",
                "cost_per_call",
                "error_rate",
                "pareto_speed",
                "pareto_cost",
            ],
        ),
        "\n## Agent 2 (senaryo)\n",
        table(
            by_q["agent2"],
            [
                "model",
                "quality",
                "ci95",
                "checklist",
                "p16_duration_ok",
                "p17_worked_example",
                "median_s",
                "p90_s",
                "cost_per_call",
                "error_rate",
                "pareto_speed",
                "pareto_cost",
            ],
        ),
        "\n## Agent 1 (konu paketi)\n",
        table(
            roles["agent1"],
            [
                "model",
                "runs_ok",
                "p43_violations",
                "overview_mains",
                "cycles",
                "unmeasured_mains",
                "longest_correct_rate",
                "solver_source",
                "median_s",
                "p90_s",
                "cost_per_call",
                "error_rate",
            ],
        ),
        "\n## Tek modelli yapılandırma\n",
        table(
            sorted(result["configs"], key=lambda c: -(c["quality_agent3"] or -1)),
            [
                "model",
                "quality_agent3",
                "quality_agent2",
                "topic_wait_s",
                "lesson_start_s",
                "wait_s",
                "cost_per_lesson",
            ],
        ),
        "\n## Öneriler (plandaki kurallar)\n",
        "\n".join(f"- {k}: {_fmt(v)}" for k, v in result["recommendations"].items()),
        "\n## Agent 3 kırılımı (Bradley–Terry)\n",
    ]
    br = result["agent3_breakdown"]
    models = sorted(
        {m for b in br.values() for m in b["models"]},
        key=lambda m: -max(b["models"].get(m, -9) for b in br.values()),
    )
    rows = [{"model": m, **{k: b["models"].get(m) for k, b in br.items()}} for m in models]
    parts.append(table(rows, ["model", *br]))
    parts.append("\n" + ", ".join(f"{k}: {b['games']} karşılaştırma" for k, b in br.items()))
    return "\n".join(parts) + "\n"


def short(model: str) -> str:
    return model.split(":", 1)[1].removeprefix("Qwen/").removesuffix("-Instruct")


def scatter_svg(
    points: list[tuple[str, float, float]],
    xlabel: str,
    ylabel: str,
    title: str,
    log_x: bool = False,
) -> str:
    """Tek renkli nokta grafiği; her nokta doğrudan etiketli (renk kimlik taşımaz)."""
    w, h, ml, mr, mt, mb = 720, 440, 70, 150, 50, 56
    xs = [p[1] for p in points]
    ys = [p[2] for p in points]
    fx = (lambda v: math.log10(max(v, 1e-4))) if log_x else (lambda v: v)
    x0, x1 = min(map(fx, xs)), max(map(fx, xs))
    y0, y1 = min(ys), max(ys)
    padx, pady = (x1 - x0) * 0.08 or 1, (y1 - y0) * 0.1 or 0.1
    x0, x1, y0, y1 = x0 - padx, x1 + padx, max(0, y0 - pady), min(1, y1 + pady)
    if not log_x:
        x0 = max(0, x0)

    def px(v: float) -> float:
        return ml + (fx(v) - x0) / (x1 - x0) * (w - ml - mr)

    def py(v: float) -> float:
        return h - mb - (v - y0) / (y1 - y0) * (h - mt - mb)

    ink, sub, grid, dot = "#1f2328", "#59636e", "#e4e7eb", "#2a62c9"
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" '
        f'font-family="system-ui, sans-serif" font-size="12">',
        f'<rect width="{w}" height="{h}" fill="#ffffff"/>',
        f'<text x="{ml}" y="26" font-size="15" font-weight="600" fill="{ink}">'
        f"{escape(title)}</text>",
    ]
    for i in range(5):
        yv = y0 + (y1 - y0) * i / 4
        out.append(
            f'<line x1="{ml}" x2="{w - mr}" y1="{py(yv):.1f}" y2="{py(yv):.1f}" stroke="{grid}"/>'
            f'<text x="{ml - 8}" y="{py(yv) + 4:.1f}" text-anchor="end" fill="{sub}">'
            f"{yv:.2f}</text>"
        )
    if log_x:
        nice = [m * 10**k for k in range(-4, 5) for m in (1, 2, 5)]
        ticks = [t for t in nice if x0 <= fx(t) <= x1]
    else:
        step = (x1 - x0) / 5
        ticks = [x0 + step * i for i in range(6)]
    for t in ticks:
        x = px(t)
        label = f"{t:g}" if log_x else f"{t:.0f}"
        out.append(
            f'<text x="{x:.1f}" y="{h - mb + 18}" text-anchor="middle" fill="{sub}">{label}</text>'
        )
    out.append(
        f'<line x1="{ml}" x2="{w - mr}" y1="{h - mb}" y2="{h - mb}" stroke="{sub}"/>'
        f'<text x="{(ml + w - mr) / 2}" y="{h - 12}" text-anchor="middle" fill="{ink}">'
        f"{escape(xlabel)}</text>"
        f'<text transform="translate(18 {(mt + h - mb) / 2}) rotate(-90)" text-anchor="middle" '
        f'fill="{ink}">{escape(ylabel)}</text>'
    )
    placed: list[tuple[float, float, float]] = []  # etiket: (x başı, x sonu, y)
    for name, x, y in sorted(points, key=lambda p: -p[2]):
        cx, cy = px(x), py(y)
        ly, lx, lw = cy + 4, cx + 9, 7 * len(name)
        while any(a < lx + lw and lx < b and abs(ly - c) < 14 for a, b, c in placed):
            ly += 14
        placed.append((lx, lx + lw, ly))
        out.append(
            f"<g><title>{escape(name)}: {x:g}, q {y}</title>"
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="5" fill="{dot}" stroke="#fff" '
            f'stroke-width="2"/>'
            f'<text x="{lx:.1f}" y="{ly:.1f}" fill="{ink}">{escape(name)}</text></g>'
        )
    out.append("</svg>")
    return "\n".join(out)


def forest_svg(rows: list[dict], title: str) -> str:
    """Bradley–Terry puanı ve %95 güven aralığı, model başına bir satır."""
    rows = [r for r in rows if r.get("bt") is not None]
    rows.sort(key=lambda r: -r["bt"])
    w, rh, ml, mr, mt = 720, 30, 190, 40, 56
    h = mt + rh * len(rows) + 50
    lo = min(r["ci95"][0] for r in rows)
    hi = max(r["ci95"][1] for r in rows)
    lo, hi = math.floor(lo), math.ceil(hi)

    def px(v: float) -> float:
        return ml + (v - lo) / (hi - lo) * (w - ml - mr)

    ink, sub, grid, dot = "#1f2328", "#59636e", "#e4e7eb", "#2a62c9"
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" '
        f'font-family="system-ui, sans-serif" font-size="12">',
        f'<rect width="{w}" height="{h}" fill="#ffffff"/>',
        f'<text x="20" y="28" font-size="15" font-weight="600" fill="{ink}">{escape(title)}</text>',
    ]
    for t in range(lo, hi + 1):
        out.append(
            f'<line x1="{px(t):.1f}" x2="{px(t):.1f}" y1="{mt - 8}" y2="{h - 40}" '
            f'stroke="{sub if t == 0 else grid}"/>'
            f'<text x="{px(t):.1f}" y="{h - 24}" text-anchor="middle" fill="{sub}">{t}</text>'
        )
    out.append(
        f'<text x="{(ml + w - mr) / 2}" y="{h - 6}" text-anchor="middle" fill="{ink}">'
        "Bradley–Terry puanı (0 = ortalama model), %95 bootstrap aralığı</text>"
    )
    for i, r in enumerate(rows):
        y = mt + rh * i + rh / 2
        a, b = r["ci95"]
        out.append(
            f"<g><title>{escape(r['model'])}: {r['bt']} [{a}, {b}]</title>"
            f'<text x="{ml - 12}" y="{y + 4:.1f}" text-anchor="end" fill="{ink}">'
            f"{escape(short(r['model']))}</text>"
            f'<line x1="{px(a):.1f}" x2="{px(b):.1f}" y1="{y:.1f}" y2="{y:.1f}" stroke="{dot}" '
            f'stroke-width="2" stroke-linecap="round"/>'
            f'<circle cx="{px(r["bt"]):.1f}" cy="{y:.1f}" r="5" fill="{dot}" stroke="#fff" '
            f'stroke-width="2"/></g>'
        )
    out.append("</svg>")
    return "\n".join(out)


def charts(result: dict) -> dict[str, str]:
    out = {}
    for role, label in (("agent3", "Agent 3 (segment)"), ("agent2", "Agent 2 (senaryo)")):
        rows = result["roles"][role]
        out[f"{role}_bt.svg"] = forest_svg(rows, f"{label}: ikili karşılaştırma sıralaması")
        pts = [
            (short(r["model"]), r["median_s"], r["quality"])
            for r in rows
            if r["median_s"] is not None and r["quality"] is not None
        ]
        out[f"{role}_quality_speed.svg"] = scatter_svg(
            pts,
            "Çağrı başına medyan süre (sn, log)",
            "Kalite q",
            f"{label}: kalite ve süre",
            log_x=True,
        )
        pts = [
            (short(r["model"]), r["cost_per_call"], r["quality"])
            for r in rows
            if r["cost_per_call"] and r["quality"] is not None
        ]
        out[f"{role}_quality_cost.svg"] = scatter_svg(
            pts,
            "Çağrı başına maliyet ($, liste fiyatı, log)",
            "Kalite q",
            f"{label}: kalite ve maliyet (ücretli API modelleri)",
            log_x=True,
        )
    pts = [
        (short(c["model"]), c["wait_s"], c["quality_agent3"])
        for c in result["configs"]
        if c["wait_s"] is not None
    ]
    out["config_quality_wait.svg"] = scatter_svg(
        pts,
        "Toplam bekleme (sn, log): Agent 1 + Agent 2 + ilk segment (Agent 3)",
        "Agent 3 kalite q",
        "Tek modelli yapılandırma: kalite ve toplam bekleme",
        log_x=True,
    )
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--write", action="store_true", help=f"sonuçları {OUT} altına yaz")
    args = parser.parse_args()
    result = build()
    md = markdown(result)
    print(md)
    if args.write:
        OUT.mkdir(parents=True, exist_ok=True)
        (OUT / "scores.json").write_text(
            json.dumps(result, ensure_ascii=False, indent=2) + "\n", "utf-8"
        )
        (OUT / "matrix.md").write_text(md, "utf-8")
        for name, svg in charts(result).items():
            (OUT / name).write_text(svg + "\n", "utf-8")
        print(f"yazıldı: {OUT.relative_to(REPO_ROOT)}/")


if __name__ == "__main__":
    main()
