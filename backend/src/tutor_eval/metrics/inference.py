"""Ön test çıkarımının (P44) doğruluğu: bilgi durumu baştan belli sahte öğrencilerle simülasyon
(docs/degerlendirme_plani.md, D4). LLM gerekmez.

Her konu paketi (kavram haritası + ön test) için sahte öğrenciler üretilir:
1. Bilgi durumu anlatım birimleri (alt kavramlar; alt kavramı olmayan ana kavram) üzerinde
   seçilir ve haritaya göre tutarlı hale getirilir: bilinen bir kavramın gerektirdikleri
   (`ConceptMap.requires`: ön koşullar ve alt kavramlar) da bilinir.
2. Soru, ölçtüğü kavramların hepsi biliniyorsa `1 - kayma` olasılıkla, değilse tahminle
   (1 / şık sayısı) doğru cevaplanır.
3. Cevaplar sistemin kendi puanlamasından (`tutor.pipeline.assessment.score`) geçer; her birimin
   puanı gerçek bilgi durumuyla karşılaştırılır.

Karar, planlayıcının kararıdır (`planner.KNOWN`): puan ≥ 1 → biliniyor (atlanır ya da kısa tekrar),
değilse anlatılır; 0 → ayrıntılı anlatılır.
- gereksiz atlama: bilmediği birime "biliniyor" denmesi (öğrenci içeriği kaçırır; en zararlısı)
- gereksiz anlatım: bildiği birime "biliniyor" denmemesi
- çıkarımla 0 yanılgısı: çıkarımla 0 verilen birimin aslında biliniyor olması (P44 bulgusu)

Profiller: hiç (her birim %5), temel (ders sırasında ilk yarı ana kavramlar), kısmi (%50),
ileri (%90).

Kullanım (backend klasöründen):
    uv run python -m tutor_eval.metrics.inference [--out ../runs/eval] [--learners 200] [--write]
"""

import argparse
import json
import math
import random
import statistics
from collections import defaultdict
from pathlib import Path

from pydantic import ValidationError

from tutor.config import REPO_ROOT
from tutor.pipeline.assessment import score
from tutor.pipeline.planner import KNOWN, units
from tutor.schemas import Answer, Assessment, ConceptMap

DEFAULT_OUT = REPO_ROOT / "runs" / "eval"
SCORES = REPO_ROOT / "eval" / "inference" / "scores.json"
SLIP = 0.10
PROFILES = ("hiç", "temel", "kısmi", "ileri")
RATE = {"hiç": 0.05, "kısmi": 0.5, "ileri": 0.9}


class Map:
    """Haritanın simülasyonda kullanılan hali: birimler ve gerektirme ilişkileri."""

    def __init__(self, cmap: ConceptMap) -> None:
        self.cmap = cmap
        self.units = [u for _, u in units(cmap)]
        self.main_units = {
            m.id: [c.id for c in cmap.children(m.id)] or [m.id] for m in cmap.main_concepts()
        }
        self.requires = {c.id: cmap.requires(c.id) for c in cmap.concepts}

    def expand(self, concept_ids) -> set[str]:
        """Kavramları birimlere açar (ana kavram → alt kavramları)."""
        out: set[str] = set()
        for cid in concept_ids:
            out |= set(self.main_units.get(cid, [cid]))
        return out

    def close(self, known: set[str]) -> set[str]:
        """Bilinenin gerektirdiklerini ekler; bütün birimleri bilinen ana kavramın
        gerektirdiklerini de. Değişiklik kalmayana kadar."""
        known = set(known)
        while True:
            before = len(known)
            for u in list(known):
                known |= self.expand(self.requires.get(u, set()))
            for main, us in self.main_units.items():
                if set(us) <= known:
                    known |= self.expand(self.requires[main])
            if len(known) == before:
                return known

    def knows(self, known: set[str], concept_id: str) -> bool:
        return set(self.main_units.get(concept_id, [concept_id])) <= known


def sample_state(m: Map, profile: str, rng: random.Random) -> set[str]:
    if profile == "temel":
        order = m.cmap.main_order()
        first = order[: math.ceil(len(order) / 2)]
        known = m.expand(first)
    else:
        known = {u for u in m.units if rng.random() < RATE[profile]}
    return m.close(known)


def answer(m: Map, test: Assessment, known: set[str], rng: random.Random) -> list[Answer]:
    out = []
    for q in test.questions:
        correct = next((i for i, o in enumerate(q.options) if o.correct), None)
        if correct is None:  # doğru şıkkı olmayan soru (P3 ihlali): her cevap yanlış sayılır
            out.append(
                Answer(
                    question_id=q.id,
                    option_index=rng.randrange(len(q.options)),
                    response_ms=5000,
                )
            )
            continue
        if all(m.knows(known, cid) for cid in q.concept_ids):
            ok = rng.random() >= SLIP
        else:
            ok = rng.random() < 1 / len(q.options)
        wrong = [i for i in range(len(q.options)) if i != correct]
        out.append(
            Answer(
                question_id=q.id,
                option_index=correct if ok else rng.choice(wrong),
                response_ms=5000,
            )
        )
    return out


def auroc(scores: list[float], truth: list[bool]) -> float | None:
    pos = [s for s, t in zip(scores, truth, strict=True) if t]
    neg = [s for s, t in zip(scores, truth, strict=True) if not t]
    if not pos or not neg:
        return None
    wins = sum((p > n) + 0.5 * (p == n) for p in pos for n in neg)
    return wins / (len(pos) * len(neg))


def simulate(cmap: ConceptMap, pre: Assessment, learners: int, seed: str) -> dict:
    """Profil başına metrikler. Ölçülmeyen birim (puan yok) anlatılır, AUROC'ta 0,5 sayılır."""
    m = Map(cmap)
    out = {}
    for profile in PROFILES:
        rng = random.Random(f"{seed}/{profile}")
        c: dict[str, int] = defaultdict(int)
        all_scores, all_truth = [], []
        for _ in range(learners):
            known = sample_state(m, profile, rng)
            result = score(pre, "lr_sim", answer(m, pre, known, rng), cmap)
            inferred = set(result.inferred)
            for u in m.units:
                truth = u in known
                s = result.concept_scores.get(u)
                said_known = s is not None and s >= KNOWN
                c["units"] += 1
                c["known"] += truth
                c["measured"] += s is not None and u not in inferred
                c["inferred"] += u in inferred
                c["unmeasured"] += s is None
                c["correct"] += said_known == truth
                c["false_skip"] += said_known and not truth
                c["false_teach"] += truth and not said_known
                if u in inferred:
                    c["inferred_correct"] += said_known == truth
                    if s == 0:
                        c["inferred_zero"] += 1
                        c["inferred_zero_wrong"] += truth
                all_scores.append(0.5 if s is None else s)
                all_truth.append(truth)
        unknown = c["units"] - c["known"]

        def ratio(a: int, b: int) -> float | None:
            return round(a / b, 3) if b else None

        out[profile] = {
            "units": len(m.units),
            "known_share": ratio(c["known"], c["units"]),
            "accuracy": ratio(c["correct"], c["units"]),
            "false_skip_rate": ratio(c["false_skip"], unknown),
            "false_teach_rate": ratio(c["false_teach"], c["known"]),
            "measured_share": ratio(c["measured"], c["units"]),
            "inferred_share": ratio(c["inferred"], c["units"]),
            "unmeasured_share": ratio(c["unmeasured"], c["units"]),
            "inferred_accuracy": ratio(c["inferred_correct"], c["inferred"]),
            "inferred_zero_wrong_rate": ratio(c["inferred_zero_wrong"], c["inferred_zero"]),
            "auroc": None if (a := auroc(all_scores, all_truth)) is None else round(a, 3),
        }
    return out


def _load(d: Path) -> tuple[ConceptMap, Assessment] | None:
    try:
        cmap = ConceptMap.model_validate_json((d / "02_concept_map.json").read_text("utf-8"))
        pre = Assessment.model_validate_json((d / "03_pre_test.json").read_text("utf-8"))
    except (FileNotFoundError, ValidationError):
        return None
    return cmap, pre


def collect(out: Path, learners: int, app_runs: Path | None, app_label: str) -> list[dict]:
    rows = []
    for p in sorted(out.glob("agent1/*/*/*/manifest.json")):
        man = json.loads(p.read_text(encoding="utf-8"))
        loaded = _load(p.parent) if man["status"] == "ok" else None
        if loaded:
            seed = str(p.parent.relative_to(out))
            rows.append(
                {
                    "topic": man["topic"],
                    "model": man["model"],
                    "repeat": man["repeat"],
                    "profiles": simulate(*loaded, learners, seed),
                }
            )
    if app_runs:
        for d in sorted(app_runs.glob("topic_*")):
            if loaded := _load(d):
                rows.append(
                    {
                        "topic": d.name,
                        "model": app_label,
                        "repeat": 1,
                        "profiles": simulate(*loaded, learners, d.name),
                    }
                )
    return rows


KEYS = (
    "accuracy",
    "false_skip_rate",
    "false_teach_rate",
    "inferred_share",
    "unmeasured_share",
    "inferred_accuracy",
    "inferred_zero_wrong_rate",
    "auroc",
)


def summarize(rows: list[dict]) -> list[dict]:
    by: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for r in rows:
        for profile, v in r["profiles"].items():
            by[(r["model"], profile)].append(v)
    out = []
    for (model, profile), vs in by.items():
        row = {"model": model, "profile": profile, "maps": len(vs)}
        for k in KEYS:
            xs = [v[k] for v in vs if v[k] is not None]
            row[k] = round(statistics.mean(xs), 3) if xs else None
        out.append(row)
    return out


LABELS = {
    "model": "model",
    "profile": "profil",
    "maps": "harita",
    "accuracy": "doğruluk",
    "false_skip_rate": "gereksiz atlama",
    "false_teach_rate": "gereksiz anlatım",
    "inferred_share": "çıkarım payı",
    "unmeasured_share": "ölçülmeyen",
    "inferred_accuracy": "çıkarım doğruluğu",
    "inferred_zero_wrong_rate": "çıkarımla 0 yanılgısı",
    "auroc": "AUROC",
}


def markdown(summary: list[dict]) -> str:
    keys = list(LABELS)
    lines = ["| " + " | ".join(LABELS[k] for k in keys) + " |", "|" + "---|" * len(keys)]
    for s in summary:
        lines.append("| " + " | ".join("" if s[k] is None else str(s[k]) for k in keys) + " |")
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--learners", type=int, default=200, help="profil başına sahte öğrenci")
    parser.add_argument("--app-runs", type=Path, help="uygulamanın runs/ klasörü (topic_*)")
    parser.add_argument("--app-label", default="uygulama (runs/topic_*)")
    parser.add_argument("--write", action="store_true", help=f"sonuçları {SCORES} dosyasına yaz")
    args = parser.parse_args()
    rows = collect(args.out, args.learners, args.app_runs, args.app_label)
    summary = summarize(rows)
    print(markdown(summary))
    if args.write:
        SCORES.parent.mkdir(parents=True, exist_ok=True)
        payload = {"slip": SLIP, "learners": args.learners, "summary": summary, "runs": rows}
        SCORES.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", "utf-8")
        print(f"yazıldı: {SCORES.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
