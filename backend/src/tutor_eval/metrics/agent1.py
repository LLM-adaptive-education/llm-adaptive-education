"""Agent 1 çıktılarının kodla ölçülen metrikleri (docs/degerlendirme_plani.md, D1 ve D2).

Kavram haritası (P43): ana/alt kavram sayıları ve sınır dışı olanlar, "genel bakış / giriş" türü
ana kavram, ön koşul döngüsü, kaynak etiketi olmayan kavram.
Testler (P2, P3, P5, P6; IWF madde yazım ölçütlerinin kodla bakılabilenleri):
- en uzun şık doğru mu (şans düzeyi: 1 / şık sayısı) ve doğru şıkkın diğerlerine göre uzunluğu,
- soru kökünde en çok kelime paylaşan şık doğru mu (ipucu sızıntısının kaba göstergesi),
- "hepsi / hiçbiri" şıkları, olumsuz kök,
- tam bir doğru şık, tekrar eden şık (P3); her ana kavram ölçülüyor mu (P2); son testte ön
  testin sorusu tekrar ediyor mu (P6).

Kullanım (backend klasöründen):
    uv run python -m tutor_eval.metrics.agent1 [--out ../runs/eval] [--write]
`--write` sonuçları `eval/agent1/scores.json` dosyasına yazar.
"""

import argparse
import json
import re
import statistics
from collections import defaultdict
from pathlib import Path

from pydantic import ValidationError

from tutor.config import REPO_ROOT
from tutor.schemas import Assessment, ConceptMap

DEFAULT_OUT = REPO_ROOT / "runs" / "eval"
SCORES = REPO_ROOT / "eval" / "agent1" / "scores.json"
MAIN_RANGE = (3, 8)
SUB_RANGE = (2, 5)

OVERVIEW = re.compile(r"genel bakış|\bgiriş|\bnedir\b|temel kavramlar|\bönsöz", re.I)
ALL_NONE = re.compile(r"\b(hepsi|hiçbiri|tümü|yukarıdakiler(in)?)\b", re.I)
NEGATIVE = re.compile(r"\b(değildir|yanlıştır|olamaz|yoktur|değil(dir)?)\b", re.I)
WORD = re.compile(r"\w+", re.U)
STOP = {
    "bir",
    "ve",
    "ile",
    "bu",
    "da",
    "de",
    "için",
    "en",
    "olan",
    "hangisi",
    "aşağıdakilerden",
    "ne",
    "mi",
    "mı",
    "nedir",
    "olarak",
    "gibi",
    "daha",
    "çok",
    "her",
    "o",
    "şu",
}


def _words(text: str) -> set[str]:
    return {w for w in (x.casefold() for x in WORD.findall(text)) if len(w) > 2 and w not in STOP}


def concept_map_metrics(cmap: ConceptMap) -> dict:
    mains = cmap.main_concepts()
    subs_per_main = [len(cmap.children(m.id)) for m in mains]
    return {
        "main_concepts": len(mains),
        "subconcepts": len(cmap.concepts) - len(mains),
        "subs_min": min(subs_per_main, default=0),
        "subs_max": max(subs_per_main, default=0),
        "main_out_of_range": not MAIN_RANGE[0] <= len(mains) <= MAIN_RANGE[1],
        "mains_sub_out_of_range": sum(not SUB_RANGE[0] <= n <= SUB_RANGE[1] for n in subs_per_main),
        "overview_mains": [m.name for m in mains if OVERVIEW.search(m.name)],
        "prerequisites": len(cmap.prerequisites),
        "links": len(cmap.links),
        "cycle": cmap.cycle() is not None,
        "unsourced_concepts": sum(not c.source_refs for c in cmap.concepts),
    }


def question_metrics(q) -> dict:
    texts = [o.text for o in q.options]
    correct = [i for i, o in enumerate(q.options) if o.correct]
    c = correct[0] if len(correct) == 1 else None
    lengths = [len(t) for t in texts]
    longest = max(range(len(texts)), key=lengths.__getitem__)
    unique_longest = lengths.count(lengths[longest]) == 1
    stem_words = _words(q.stem)
    overlaps = [len(_words(t) & stem_words) for t in texts]
    top = max(overlaps)
    others = [lengths[i] for i in range(len(texts)) if i != c]
    return {
        "options": len(texts),
        "one_correct": c is not None,
        "duplicate_options": len({t.strip().casefold() for t in texts}) < len(texts),
        "longest_is_correct": c is not None and unique_longest and longest == c,
        "correct_length_ratio": (lengths[c] / statistics.mean(others))
        if c is not None and others
        else None,
        "stem_overlap_is_correct": c is not None
        and top > 0
        and overlaps.count(top) == 1
        and overlaps[c] == top,
        "all_none_option": any(ALL_NONE.search(t) for t in texts),
        "negative_stem": bool(NEGATIVE.search(q.stem)),
    }


def assessment_metrics(test: Assessment, cmap: ConceptMap) -> dict:
    qs = [question_metrics(q) for q in test.questions]
    n = len(qs)
    known = {c.id for c in cmap.concepts}
    measured = {cmap.main_of(cid) for q in test.questions for cid in q.concept_ids if cid in known}
    ratios = [m["correct_length_ratio"] for m in qs if m["correct_length_ratio"] is not None]
    return {
        "questions": n,
        "chance": round(statistics.mean(1 / m["options"] for m in qs), 3) if n else None,
        "longest_is_correct": sum(m["longest_is_correct"] for m in qs),
        "stem_overlap_is_correct": sum(m["stem_overlap_is_correct"] for m in qs),
        "correct_length_ratio": round(statistics.mean(ratios), 2) if ratios else None,
        "all_none_option": sum(m["all_none_option"] for m in qs),
        "negative_stem": sum(m["negative_stem"] for m in qs),
        "not_one_correct": sum(not m["one_correct"] for m in qs),
        "duplicate_options": sum(m["duplicate_options"] for m in qs),
        "unknown_concept_refs": sum(
            1 for q in test.questions for cid in q.concept_ids if cid not in known
        ),
        "unmeasured_mains": [m.name for m in cmap.main_concepts() if m.id not in measured],
    }


def run_metrics(run_dir: Path) -> dict:
    manifest = json.loads((run_dir / "manifest.json").read_text(encoding="utf-8"))
    row = {
        "topic": manifest["topic"],
        "model": manifest["model"],
        "repeat": manifest["repeat"],
        "status": manifest["status"],
        "error": manifest["error"],
        "seconds": manifest["seconds"],
        "calls": manifest["calls"]["count"],
        "output_tokens": manifest["calls"]["output_tokens"],
        "warnings": manifest["warnings"],
        "rejections": manifest.get("rejections", 0),
    }
    if manifest["status"] != "ok":
        return row
    cmap = ConceptMap.model_validate_json((run_dir / "02_concept_map.json").read_text("utf-8"))
    pre = Assessment.model_validate_json((run_dir / "03_pre_test.json").read_text("utf-8"))
    post = Assessment.model_validate_json((run_dir / "03_post_test.json").read_text("utf-8"))
    stems = {q.stem.strip().casefold() for q in pre.questions}
    row["map"] = concept_map_metrics(cmap)
    row["pre"] = assessment_metrics(pre, cmap)
    row["post"] = assessment_metrics(post, cmap)
    row["post_repeats_pre"] = sum(q.stem.strip().casefold() in stems for q in post.questions)
    return row


def collect(out: Path) -> list[dict]:
    return [run_metrics(p.parent) for p in sorted(out.glob("agent1/*/*/*/manifest.json"))]


def app_topic_metrics(runs_dir: Path, label: str) -> list[dict]:
    """Uygulamanın kendi konu çalıştırmaları (`runs/topic_*`; değerlendirme üretimi değil):
    eski Gemini çıktılarıyla karşılaştırma için. Model kayıtta yok; `label` ile adlandırılır."""
    rows = []
    for d in sorted(runs_dir.glob("topic_*")):
        names = ("02_concept_map", "03_pre_test", "03_post_test")
        if not all((d / f"{n}.json").exists() for n in names):
            continue
        try:
            cmap = ConceptMap.model_validate_json((d / "02_concept_map.json").read_text("utf-8"))
            pre = Assessment.model_validate_json((d / "03_pre_test.json").read_text("utf-8"))
            post = Assessment.model_validate_json((d / "03_post_test.json").read_text("utf-8"))
        except ValidationError:  # bugünkü şemadan önce (12 Kasım öncesi) yazılmış çalıştırma
            print(f"atlandı (eski şema): {d.name}")
            continue
        stems = {q.stem.strip().casefold() for q in pre.questions}
        rows.append(
            {
                "topic": d.name,
                "model": label,
                "repeat": 1,
                "status": "ok",
                "error": None,
                "seconds": None,
                "calls": None,
                "output_tokens": None,
                "warnings": None,
                "rejections": None,
                "map": concept_map_metrics(cmap),
                "pre": assessment_metrics(pre, cmap),
                "post": assessment_metrics(post, cmap),
                "post_repeats_pre": sum(q.stem.strip().casefold() in stems for q in post.questions),
            }
        )
    return rows


def summarize(rows: list[dict]) -> list[dict]:
    """Model başına özet: başarılı çalıştırmaların ortalamaları ve toplamları."""
    by_model: dict[str, list[dict]] = defaultdict(list)
    for r in rows:
        by_model[r["model"]].append(r)
    out = []
    for model, rs in by_model.items():
        ok = [r for r in rs if r["status"] == "ok"]
        tests = [r[k] for r in ok for k in ("pre", "post")]
        q = sum(t["questions"] for t in tests)

        def rate(key: str, tests: list[dict] = tests, q: int = q) -> float | None:
            return round(sum(t[key] for t in tests) / q, 2) if q else None

        def mean(xs):
            xs = [x for x in xs if x is not None]
            return round(statistics.mean(xs), 2) if xs else None

        out.append(
            {
                "model": model,
                "runs": len(rs),
                "ok": len(ok),
                "median_seconds": statistics.median(secs)
                if (secs := [r["seconds"] for r in ok if r["seconds"]])
                else None,
                "mean_output_tokens": mean([r["output_tokens"] for r in ok]),
                "mean_main": mean([r["map"]["main_concepts"] for r in ok]),
                "mean_sub": mean([r["map"]["subconcepts"] for r in ok]),
                "p43_violations": sum(
                    r["map"]["main_out_of_range"] + r["map"]["mains_sub_out_of_range"] for r in ok
                ),
                "overview_mains": sum(len(r["map"]["overview_mains"]) for r in ok),
                "cycles": sum(r["map"]["cycle"] for r in ok),
                "questions": q,
                "longest_correct_rate": rate("longest_is_correct"),
                "chance": mean([t["chance"] for t in tests]),
                "stem_overlap_correct_rate": rate("stem_overlap_is_correct"),
                "correct_length_ratio": mean([t["correct_length_ratio"] for t in tests]),
                "all_none": sum(t["all_none_option"] for t in tests),
                "negative_stem": sum(t["negative_stem"] for t in tests),
                "p3_problems": sum(t["not_one_correct"] + t["duplicate_options"] for t in tests),
                "unmeasured_mains": sum(len(t["unmeasured_mains"]) for t in tests),
                "post_repeats_pre": sum(r["post_repeats_pre"] for r in ok),
                "mean_warnings": mean([r["warnings"] for r in ok]),
            }
        )
    return out


COLUMNS = [
    ("model", "model"),
    ("ok", "ok"),
    ("runs", "çalıştırma"),
    ("median_seconds", "medyan sn"),
    ("mean_main", "ana"),
    ("mean_sub", "alt"),
    ("p43_violations", "P43 ihlali"),
    ("overview_mains", "genel bakış"),
    ("cycles", "döngü"),
    ("questions", "soru"),
    ("longest_correct_rate", "en uzun = doğru"),
    ("chance", "şans"),
    ("stem_overlap_correct_rate", "kökle örtüşen = doğru"),
    ("correct_length_ratio", "doğru/çeldirici uzunluk"),
    ("unmeasured_mains", "ölçülmeyen ana"),
    ("p3_problems", "P3"),
    ("post_repeats_pre", "P6 tekrar"),
    ("mean_warnings", "uyarı"),
]


def markdown(summary: list[dict]) -> str:
    head = "| " + " | ".join(label for _, label in COLUMNS) + " |"
    sep = "|" + "---|" * len(COLUMNS)
    lines = [head, sep]
    for s in summary:
        cells = ("" if s[k] is None else str(s[k]) for k, _ in COLUMNS)
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--write", action="store_true", help=f"sonuçları {SCORES} dosyasına yaz")
    parser.add_argument(
        "--app-runs", type=Path, help="uygulamanın runs/ klasörü: topic_* çıktıları da ölçülür"
    )
    parser.add_argument("--app-label", default="uygulama (runs/topic_*)")
    args = parser.parse_args()
    rows = collect(args.out)
    if args.app_runs:
        rows += app_topic_metrics(args.app_runs, args.app_label)
    summary = summarize(rows)
    print(markdown(summary))
    if args.write:
        SCORES.parent.mkdir(parents=True, exist_ok=True)
        SCORES.write_text(
            json.dumps({"summary": summary, "runs": rows}, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        print(f"yazıldı: {SCORES.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
