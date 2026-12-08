"""Agent 2 ve Agent 3 çıktılarının kodla ölçülen metrikleri (docs/degerlendirme_plani.md, D3 ve
D5). LLM gerekmez.

- Okunabilirlik (Agent 3, D3): Ateşman (1997) okunabilirlik puanı
  198,825 − 40,175 × (hece / kelime) − 2,610 × (kelime / cümle); hece = ünlü sayısı. Seslendirme
  (`say.spoken`) ve ekran yazıları (metin nesneleri; LaTeX hariç) ayrı ölçülür. Ekran yazıları
  noktalama taşımadığı için her metin nesnesi bir cümle sayılır. Aralıklar: 90–100 çok kolay,
  70–89 kolay, 50–69 orta güçlükte, 30–49 zor, 1–29 çok zor.
- Derinlik–içerik uyumu (Agent 3, D5): segmentin seslendirme süresi (kelime /
  `words_per_second`) ile planın hedef süresinin oranı, derinliğe göre (`recap`, `standard`,
  `detailed`); `detailed` segmentlerin aynı dersteki `standard` segmentlerden uzun olduğu derslerin
  payı.
- Plan uyumu (Agent 2): modelin ham çıktısı (onarımdan önce, `llm_payloads/`) plana göre: aynı
  segmentler aynı sırada (P15), slayt süreleri toplamı hedefin ±%20'si (P16), `detailed`
  segmentte çözümlü örnek (P17), segment başına en çok bir görsel (P29).

Kullanım (backend klasöründen):
    uv run python -m tutor_eval.metrics.content [--out ../runs/eval] [--write]
`--write` sonuçları `eval/content/scores.json` dosyasına yazar.
"""

import argparse
import json
import re
import statistics
from collections import defaultdict
from pathlib import Path

from tutor.config import REPO_ROOT, settings
from tutor.pipeline.storyboard.rules import DURATION_TOLERANCE

DEFAULT_OUT = REPO_ROOT / "runs" / "eval"
SCORES = REPO_ROOT / "eval" / "content" / "scores.json"
WORD = re.compile(r"[^\W\d_]+(?:['’][^\W\d_]+)?", re.U)
VOWELS = re.compile(r"[aeıioöuüâîû]", re.I)
SENTENCE = re.compile(r"[.!?…]+")
DEPTHS = ("recap", "standard", "detailed")


# --- Okunabilirlik ---


def atesman(sentences: list[str]) -> dict | None:
    """Cümle listesinin Ateşman puanı ve bileşenleri; kelime yoksa None."""
    words = [w for s in sentences for w in WORD.findall(s)]
    n_sent = sum(1 for s in sentences if WORD.search(s))
    if not words or not n_sent:
        return None
    syl = sum(max(1, len(VOWELS.findall(w))) for w in words)
    spw, wps = syl / len(words), len(words) / n_sent
    return {
        "score": round(198.825 - 40.175 * spw - 2.610 * wps, 1),
        "syllables_per_word": round(spw, 3),
        "words_per_sentence": round(wps, 2),
        "words": len(words),
    }


def split_sentences(text: str) -> list[str]:
    return [s for s in SENTENCE.split(text) if s.strip()]


def segment_texts(seg: dict) -> tuple[list[str], list[str]]:
    """(seslendirme cümleleri, ekran yazıları)."""
    spoken, screen = [], []
    for scene in seg["scenes"]:
        objects = list(scene.get("initial") or [])
        for step in scene["steps"]:
            if step.get("object"):
                objects.append(step["object"])
            if step.get("say") and step["say"].get("spoken"):
                spoken.extend(split_sentences(step["say"]["spoken"]))
        screen.extend(o["text"] for o in objects if o.get("type") == "text" and o.get("text"))
    return spoken, screen


def spoken_words(seg: dict) -> int:
    return sum(len(WORD.findall(s)) for s in segment_texts(seg)[0])


# --- Agent 3 ---


def lesson_dirs(out: Path, step: str):
    for manifest in sorted(out.glob(f"{step}/*/*/*/manifest.json")):
        m = json.loads(manifest.read_text(encoding="utf-8"))
        if m.get("status") == "ok" and not m.get("tone"):
            yield manifest.parent, m


def agent3_rows(out: Path) -> list[dict]:
    rows = []
    for d, m in lesson_dirs(out, "agent3"):
        plan = json.loads((d / "05_plan.json").read_text(encoding="utf-8"))
        wps = m.get("settings", {}).get("words_per_second", settings.words_per_second)
        segs = []
        for planned in plan["segments"]:
            f = d / f"segment_{planned['order']:02d}.json"
            if not f.exists():
                continue
            seg = json.loads(f.read_text(encoding="utf-8"))
            spoken, screen = segment_texts(seg)
            words = spoken_words(seg)
            segs.append(
                {
                    "segment": planned["segment_id"],
                    "depth": planned["depth"],
                    "target_s": planned["target_duration_sec"],
                    "spoken_s": round(words / wps, 1),
                    "ratio": round(words / wps / planned["target_duration_sec"], 3),
                    "spoken": atesman(spoken),
                    "screen": atesman(screen),
                }
            )
        rows.append(
            {
                "topic": m["topic"],
                "model": m["model"],
                "profile": m["profile"],
                "segments": segs,
            }
        )
    return rows


def _median(xs: list[float]) -> float | None:
    return round(statistics.median(xs), 3) if xs else None


def _mean(xs: list[float]) -> float | None:
    return round(statistics.mean(xs), 2) if xs else None


def agent3_summary(rows: list[dict]) -> list[dict]:
    by_model: dict[str, list[dict]] = defaultdict(list)
    for r in rows:
        by_model[r["model"]].append(r)
    out = []
    for model, lessons in sorted(by_model.items()):
        segs = [s for r in lessons for s in r["segments"]]
        order = []
        for r in lessons:
            per = {d: [s["spoken_s"] for s in r["segments"] if s["depth"] == d] for d in DEPTHS}
            if per["detailed"] and per["standard"]:
                order.append(statistics.mean(per["detailed"]) > statistics.mean(per["standard"]))
        row = {
            "model": model,
            "lessons": len(lessons),
            "segments": len(segs),
            "atesman_spoken": _mean([s["spoken"]["score"] for s in segs if s["spoken"]]),
            "words_per_sentence": _mean(
                [s["spoken"]["words_per_sentence"] for s in segs if s["spoken"]]
            ),
            "atesman_screen": _mean([s["screen"]["score"] for s in segs if s["screen"]]),
            "duration_ratio": _median([s["ratio"] for s in segs]),
        }
        for d in DEPTHS:
            row[f"ratio_{d}"] = _median([s["ratio"] for s in segs if s["depth"] == d])
        row["detailed_longer"] = round(sum(order) / len(order), 3) if order else None
        out.append(row)
    return out


# --- Agent 2 ---


def last_output(d: Path, prompt: str) -> dict | None:
    """Klasördeki son başarılı çağrının ham çıktısı."""
    best = None
    for f in (d / "llm_payloads").glob("*.json"):
        p = json.loads(f.read_text(encoding="utf-8"))
        if p["prompt_id"].startswith(prompt) and p.get("output") is not None:
            if best is None or p["at"] > best["at"]:
                best = p
    return None if best is None else best["output"]


def plan_fit(output: dict, plan: dict) -> dict:
    wanted = [s["segment_id"] for s in plan["segments"]]
    got = [s.get("segment_id") for s in output.get("segments", [])]
    row = {"p15": got == wanted, "p16": [], "p17": [], "p29": []}
    for planned, seg in zip(plan["segments"], output.get("segments", []), strict=False):
        slides = seg.get("slides") or []
        total = sum(s.get("est_seconds", 0) for s in slides)
        target = planned["target_duration_sec"]
        row["p16"].append(abs(total - target) <= DURATION_TOLERANCE * target)
        if planned["depth"] == "detailed":
            row["p17"].append(any(s.get("kind") == "worked_example" for s in slides))
        row["p29"].append(sum(1 for s in slides if s.get("visual_idea")) <= 1)
    return row


def agent2_summary(out: Path) -> list[dict]:
    by_model: dict[str, list[dict]] = defaultdict(list)
    missing: dict[str, int] = defaultdict(int)
    for d, m in lesson_dirs(out, "agent2"):
        output = last_output(d, "storyboard")
        if output is None:
            missing[m["model"]] += 1
            continue
        plan = json.loads((d / "05_plan.json").read_text(encoding="utf-8"))
        by_model[m["model"]].append(plan_fit(output, plan))
    rows = []
    for model, fits in sorted(by_model.items()):

        def rate(key: str, fits=fits) -> float | None:
            xs = [x for f in fits for x in f[key]]
            return round(sum(xs) / len(xs), 3) if xs else None

        rows.append(
            {
                "model": model,
                "storyboards": len(fits),
                "no_payload": missing[model],
                "p15_same_segments": round(sum(f["p15"] for f in fits) / len(fits), 3),
                "p16_duration_ok": rate("p16"),
                "p17_worked_example": rate("p17"),
                "p29_one_visual": rate("p29"),
            }
        )
    return rows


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
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--write", action="store_true", help=f"sonuçları {SCORES} dosyasına yaz")
    args = parser.parse_args()
    rows = agent3_rows(args.out)
    result = {
        "agent3": agent3_summary(rows),
        "agent2_plan_fit": agent2_summary(args.out),
        "agent3_segments": rows,
    }
    print(f"## Agent 3: okunabilirlik ve derinlik\n\n{markdown(result['agent3'])}")
    print(f"\n## Agent 2: plan uyumu (ham çıktı)\n\n{markdown(result['agent2_plan_fit'])}")
    if args.write:
        SCORES.parent.mkdir(parents=True, exist_ok=True)
        SCORES.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", "utf-8")
        print(f"\nyazıldı: {SCORES.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
