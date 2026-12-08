"""Hakem cevaplarından puanlar (docs/hakem_rubrigi.md). LLM gerekmez.

- Kontrol listeleri: model başına her maddenin "evet" oranı (uygulanamazlar hariç) ve ortalaması.
- Sadakat: ifade sayıları ve oranları; "çelişiyor" son etiketi aşama 2'den (Sonnet); kanıt
  alıntısı konu bilgisinde birebir geçmeyen ifade sayısı (aşama 1).
- İkili karşılaştırma: Bradley–Terry puanı (beraberlik yarım galibiyet), bootstrap güven aralığı,
  sıra tutarlılığı, uzun olanın kazanma oranı.
- Ton: doğru tahmin oranı ve karışıklık matrisi. Çözücü: kaynakla / kaynaksız doğru oranı.
- Uyum (Krippendorff α): Haiku–Sonnet (kalibrasyon kümesi) ve aynı hakemin iki cevabı (tekrar
  kümesi).
"""

import json
import math
import random
import re
import statistics
from collections import defaultdict
from pathlib import Path

from .checks import evidence_in_source
from .models import Check
from .store import load_answer
from .store import records as all_records

BOOTSTRAP = 500
TARGET = {"k5": "k5_worked_example", "k12": "k12_no_repetition", "k13": "k13_screen_not_verbatim"}
DETECT_MIN, FALSE_ALARM_MAX = 0.8, 0.1  # hata ekleme eşikleri (degerlendirme_plani.md)
# Kalibrasyonda eşiği geçemeyen maddeler (4 Aralık, hakem_rubrigi.md): oranları yazılır ama
# model ortalamasına girmez. AGREE_ONLY: cevapların neredeyse hepsi "evet", α anlamsız; uyum
# yüzdesiyle raporlanır (ortalamaya girer).
NOT_REPORTED = {
    "judge_segment_checklist": {
        "k1_terms_explained",
        "k3_intuition_first",
        "k12_no_repetition",
        "k13_screen_not_verbatim",
    }
}
AGREE_ONLY = {
    "judge_segment_checklist": {"k2_sentences_clear", "k7_language_level", "k14_screen_relevant"}
}


def records(root: Path, task: str) -> list[dict]:
    """Model puanlarına giren maddeler: bilinen hata ekleme (`perturb`) ve kapsam dışı
    (`unsampled`) maddeler hariç."""
    return [
        r
        for r in all_records(root, task)
        if "perturb" not in r["sets"] and "unsampled" not in r["sets"]
    ]


def krippendorff_alpha(units: list[list], level: str = "nominal") -> float | None:
    """units: her birim için puanlayıcıların değerleri (None = yok). nominal ya da interval."""
    units = [[v for v in u if v is not None] for u in units]
    units = [u for u in units if len(u) >= 2]
    n = sum(len(u) for u in units)
    if n < 2:
        return None

    def delta(a, b) -> float:
        return float(a != b) if level == "nominal" else (a - b) ** 2

    do = (
        sum(
            sum(delta(a, b) for i, a in enumerate(u) for j, b in enumerate(u) if i != j)
            / (len(u) - 1)
            for u in units
        )
        / n
    )
    values = [v for u in units for v in u]
    de = sum(delta(a, b) for i, a in enumerate(values) for j, b in enumerate(values) if i != j) / (
        n * (n - 1)
    )
    if de == 0:
        return 1.0 if do == 0 else None
    return round(1 - do / de, 3)


# --- Kontrol listeleri ---


def _checks(out) -> dict[str, str]:
    return {k: v.answer for k, v in out if isinstance(v, Check)}


def checklist_scores(root: Path, task: str, judge: str) -> dict:
    tally: dict[str, dict[str, list[int]]] = defaultdict(lambda: defaultdict(list))
    for rec in records(root, task):
        out = load_answer(root, task, judge, rec)
        if out is None:
            continue
        for key, ans in _checks(out).items():
            if ans != "na":
                tally[rec["key"]["model"]][key].append(ans == "yes")
    skip = NOT_REPORTED.get(task, set())
    result = {}
    for model, by_key in sorted(tally.items()):
        rates = {k: round(sum(v) / len(v), 3) for k, v in sorted(by_key.items())}
        result[model] = {
            "mean": round(statistics.mean(v for k, v in rates.items() if k not in skip), 3),
            "not_reported": sorted(skip & rates.keys()),
            "items": rates,
            "n": max(len(v) for v in by_key.values()),
        }
    return result


# --- Sadakat ---


def _variables(root: Path, task: str, item_id: str) -> dict:
    return json.loads((root / task / "variables" / f"{item_id}.json").read_text(encoding="utf-8"))


def faithfulness_scores(root: Path, judge1: str = "haiku", judge2: str = "sonnet") -> dict:
    verify = {
        r["ctx"]["stage1"]: (r, load_answer(root, "judge_faithfulness_verify", judge2, r))
        for r in records(root, "judge_faithfulness_verify")
    }
    rows: dict[str, dict] = defaultdict(
        lambda: {
            "segments": 0,
            "claims": 0,
            "supported": 0,
            "not_in_source": 0,
            "contradicted_stage1": 0,
            "contradicted": 0,
            "verify_pending": 0,
            "evidence_not_verbatim": 0,
        }
    )
    for rec in records(root, "judge_faithfulness"):
        out = load_answer(root, "judge_faithfulness", judge1, rec)
        if out is None:
            continue
        row = rows[rec["key"]["model"]]
        row["segments"] += 1
        labels = [c.label for c in out.claims]
        if rec["id"] in verify and verify[rec["id"]][1] is not None:
            for v in verify[rec["id"]][1].verdicts:
                labels[v.claim_index] = v.label
        elif "contradicted" in labels:
            row["verify_pending"] += 1
        row["claims"] += len(labels)
        row["contradicted_stage1"] += sum(c.label == "contradicted" for c in out.claims)
        knowledge = _variables(root, "judge_faithfulness", rec["id"])["knowledge"]
        row["evidence_not_verbatim"] += sum(
            c.label != "not_in_source" and not evidence_in_source(c.evidence, knowledge)
            for c in out.claims
        )
        for lab in labels:
            row[lab] += 1
    result = {}
    for model, row in sorted(rows.items()):
        n = row["claims"] or 1
        result[model] = {
            **row,
            "supported_rate": round(row["supported"] / n, 3),
            "not_in_source_rate": round(row["not_in_source"] / n, 3),
            "contradicted_per_segment": round(row["contradicted"] / max(row["segments"], 1), 3),
            "stage1_false_alarm": (
                round(1 - row["contradicted"] / row["contradicted_stage1"], 3)
                if row["contradicted_stage1"] and not row["verify_pending"]
                else None
            ),
        }
    return result


# --- İkili karşılaştırma ---


def bradley_terry(games: list[tuple[str, str, float]], iters: int = 500) -> dict[str, float]:
    """games: (a, b, a'nın puanı: 1, 0,5, 0). Hunter'ın MM algoritması; her çifte küçük bir
    önsel beraberlik eklenir (hiç kazanmayan model sonsuza gitmesin). Döner: log güç, ortalama 0."""
    models = sorted({m for a, b, _ in games for m in (a, b)})
    wins: dict[str, float] = defaultdict(float)
    n: dict[tuple[str, str], float] = defaultdict(float)
    for a, b, s in games:
        wins[a] += s
        wins[b] += 1 - s
        n[(a, b)] += 1
        n[(b, a)] += 1
    for i, a in enumerate(models):
        for b in models[i + 1 :]:
            wins[a] += 0.1
            wins[b] += 0.1
            n[(a, b)] += 0.2
            n[(b, a)] += 0.2
    p = dict.fromkeys(models, 1.0)
    for _ in range(iters):
        new = {}
        for a in models:
            denom = sum(n[(a, b)] / (p[a] + p[b]) for b in models if b != a and n[(a, b)])
            new[a] = wins[a] / denom if denom else p[a]
        g = math.exp(statistics.mean(math.log(v) for v in new.values()))
        p = {m: v / g for m, v in new.items()}
    return {m: round(math.log(v), 3) for m, v in p.items()}


def _outcome(out, rec) -> float:
    return {"A": 1.0, "B": 0.0, "tie": 0.5}[out.winner]


def pairwise_scores(
    root: Path, task: str, judge: str = "sonnet", topics: set[str] | None = None
) -> dict:
    """topics: yalnızca bu konuların karşılaştırmaları (konu türü kırılımı, D9)."""
    recs = {
        r["id"]: r for r in records(root, task) if topics is None or r["key"].get("topic") in topics
    }
    answers = {i: load_answer(root, task, judge, r) for i, r in recs.items()}
    games, decisive_longer, aspects = [], [], defaultdict(int)
    consistent = inconsistent = 0
    mirrors = {r["ctx"]["mirror_of"]: i for i, r in recs.items() if "mirror_of" in r["ctx"]}
    for i, rec in recs.items():
        out = answers[i]
        if out is None:
            continue
        a, b = rec["ctx"]["a"], rec["ctx"]["b"]
        s = _outcome(out, rec)
        partner = mirrors.get(i) or rec["ctx"].get("mirror_of")
        if partner and answers.get(partner) is not None:
            other = answers[partner]
            other_a = recs[partner]["ctx"]["a"]
            s_other_for_a = (
                _outcome(other, recs[partner])
                if other_a == a
                else 1 - _outcome(other, recs[partner])
            )
            if s != s_other_for_a:
                s = 0.5
                inconsistent += 1
            else:
                consistent += 1
        games.append((a, b, s))
        aspects[out.deciding_aspect] += 1
        if s != 0.5:
            v = _variables(root, task, i)
            la, lb = len(v["text_a"]), len(v["text_b"])
            if la != lb:
                decisive_longer.append((s == 1.0) == (la > lb))
    if not games:
        return {}
    rng = random.Random(0)
    boots = defaultdict(list)
    for _ in range(BOOTSTRAP):
        for m, v in bradley_terry([rng.choice(games) for _ in games], iters=200).items():
            boots[m].append(v)
    point = bradley_terry(games)
    return {
        "games": len(games),
        "ties": sum(s == 0.5 for *_, s in games),
        "mirror_consistency": round(consistent / (consistent + inconsistent), 3)
        if consistent + inconsistent
        else None,
        "longer_wins": round(sum(decisive_longer) / len(decisive_longer), 3)
        if decisive_longer
        else None,
        "deciding_aspect": dict(sorted(aspects.items())),
        "models": {
            m: {
                "bt": point[m],
                "ci95": [
                    round(sorted(boots[m])[int(0.025 * len(boots[m]))], 3),
                    round(sorted(boots[m])[int(0.975 * len(boots[m])) - 1], 3),
                ],
            }
            for m in sorted(point, key=lambda m: -point[m])
        },
    }


# --- Ton ve çözücü ---


def tone_scores(root: Path, judge: str = "haiku") -> dict:
    rows: dict[str, dict] = defaultdict(
        lambda: {"n": 0, "correct": 0, "confusion": defaultdict(int)}
    )
    for rec in records(root, "judge_tone"):
        out = load_answer(root, "judge_tone", judge, rec)
        if out is None:
            continue
        for model in (rec["key"]["model"], "_hepsi"):
            row = rows[model]
            row["n"] += 1
            row["correct"] += out.tone == rec["ctx"]["truth"]
            row["confusion"][f"{rec['ctx']['truth']}→{out.tone}"] += 1
    return {
        m: {
            "n": r["n"],
            "accuracy": round(r["correct"] / r["n"], 3),
            "confusion": dict(r["confusion"]),
        }
        for m, r in sorted(rows.items())
    }


def solver_scores(root: Path, judge: str = "haiku") -> dict:
    rows: dict[str, dict] = defaultdict(lambda: defaultdict(lambda: [0, 0]))
    for rec in records(root, "solver"):
        out = load_answer(root, "solver", judge, rec)
        if out is None:
            continue
        correct = rec["ctx"]["correct"]
        k = rec["key"]
        for a in out.answers:
            for name in (k["condition"], f"{k['condition']}_{k['test']}"):
                cell = rows[k["model"]][name]
                cell[0] += a.option_index == correct[a.question_id]
                cell[1] += 1
    return {
        m: {name: {"accuracy": round(c / n, 3), "n": n} for name, (c, n) in sorted(cells.items())}
        for m, cells in sorted(rows.items())
    }


# --- Bilinen hata ekleme ---


def _rate(xs: list[float]) -> float | None:
    return round(sum(xs) / len(xs), 3) if xs else None


def _mentions(text: str, number: str) -> bool:
    return re.search(rf"(?<![\d.,]){number}(?![\d.,])", text) is not None


def perturb_scores(root: Path) -> dict:
    """Hakem başına yakalama oranları (doğru cevap bilinir). Sadakatte `final`: Haiku aşama 1 +
    Sonnet aşama 2 (tam çalıştırmadaki düzen)."""
    out: dict = {}
    pert = {
        t: [r for r in all_records(root, t) if "perturb" in r["sets"]]
        for t in ("judge_faithfulness", "judge_segment_checklist", "judge_pairwise_segment")
    }
    verify = {
        r["ctx"]["stage1"]: load_answer(root, "judge_faithfulness_verify", "sonnet", r)
        for r in all_records(root, "judge_faithfulness_verify")
    }
    by_id = {r["id"]: r for r in all_records(root, "judge_faithfulness")}
    for judge in ("haiku", "sonnet"):
        f = {"detected": [], "mentioned": [], "false_alarm": []}
        final = []
        for rec in pert["judge_faithfulness"]:
            ans = load_answer(root, "judge_faithfulness", judge, rec)
            if ans is None:
                continue
            new = rec["ctx"]["new"]
            labels = [c.label for c in ans.claims]
            hits = [i for i, c in enumerate(ans.claims) if _mentions(c.claim, new)]
            f["mentioned"].append(bool(hits))
            f["detected"].append(any(labels[i] == "contradicted" for i in hits))
            if judge == "haiku" and verify.get(rec["id"]) is not None:
                for v in verify[rec["id"]].verdicts:
                    labels[v.claim_index] = v.label
                final.append(any(labels[i] == "contradicted" for i in hits))
            src = by_id.get(rec["ctx"]["source"])
            sans = load_answer(root, "judge_faithfulness", judge, src) if src else None
            if sans is not None:
                f["false_alarm"].append(any(c.label == "contradicted" for c in sans.claims))
        c = {k: {"detected": [], "source_yes": [], "others_changed": []} for k in TARGET}
        for rec in pert["judge_segment_checklist"]:
            ans = load_answer(root, "judge_segment_checklist", judge, rec)
            if ans is None:
                continue
            kind = rec["ctx"]["perturb"]
            got = _checks(ans)
            c[kind]["detected"].append(got[TARGET[kind]] == "no")
            src = next(
                (
                    r
                    for r in all_records(root, "judge_segment_checklist")
                    if r["id"] == rec["ctx"]["source"]
                ),
                None,
            )
            sans = load_answer(root, "judge_segment_checklist", judge, src) if src else None
            if sans is not None:
                base = _checks(sans)
                c[kind]["source_yes"].append(base[TARGET[kind]] == "yes")
                others = [k for k in got if k != TARGET[kind]]
                c[kind]["others_changed"].append(
                    sum(got[k] != base[k] for k in others) / len(others)
                )
        p = {"correct": [], "tie": [], "correct_when_degraded_longer": []}
        for rec in pert["judge_pairwise_segment"]:
            ans = load_answer(root, "judge_pairwise_segment", judge, rec)
            if ans is None:
                continue
            ok = ans.winner == rec["ctx"]["expected"]
            p["correct"].append(ok)
            p["tie"].append(ans.winner == "tie")
            if rec["ctx"]["longer_degraded"]:
                p["correct_when_degraded_longer"].append(ok)
        faith = {k: _rate(v) for k, v in f.items()} | {"n": len(f["detected"])}
        if judge == "haiku":
            faith["final_detected"] = _rate(final) if len(final) == len(f["detected"]) else None
        check = {
            k: {name: _rate(v) for name, v in d.items()} | {"n": len(d["detected"])}
            for k, d in c.items()
        }
        pair = {k: _rate(v) for k, v in p.items()} | {"n": len(p["correct"])}
        det = faith.get("final_detected") or faith["detected"]
        out[judge] = {
            "faithfulness": faith,
            "checklist": check,
            "pairwise": pair,
            "pass": {
                "faithfulness": None
                if det is None
                else (det >= DETECT_MIN and (faith["false_alarm"] or 0) <= FALSE_ALARM_MAX),
                "pairwise": None if pair["correct"] is None else pair["correct"] >= DETECT_MIN,
                **{
                    f"checklist_{k}": None if v["detected"] is None else v["detected"] >= DETECT_MIN
                    for k, v in check.items()
                },
            },
        }
    return out


# --- Uyum ---


def _labels(task: str, out) -> dict[str, object]:
    """Uyumda karşılaştırılan etiketler: kontrol listesinde her madde, diğerlerinde tek karar."""
    if out is None:
        return {}
    if task.endswith("checklist"):
        return _checks(out)
    if task.startswith("judge_pairwise"):
        return {"winner": out.winner}
    if task == "judge_tone":
        return {"tone": out.tone}
    if task == "judge_faithfulness":
        return {"n_contradicted": sum(c.label == "contradicted" for c in out.claims)}
    return {}


def agreement(
    root: Path, task: str, left: tuple[str, bool], right: tuple[str, bool], subset: str
) -> dict:
    """İki cevap kümesi arasında Krippendorff α (etiket başına). left/right: (hakem, tekrar mı)."""
    units: dict[str, list[list]] = defaultdict(list)
    for rec in records(root, task):
        if subset not in rec["sets"]:
            continue
        la = _labels(task, load_answer(root, task, left[0], rec, left[1]))
        lb = _labels(task, load_answer(root, task, right[0], rec, right[1]))
        for k in la.keys() & lb.keys():
            units[k].append([la[k], lb[k]])
    level = "interval" if task == "judge_faithfulness" else "nominal"
    return {
        k: {
            "alpha": krippendorff_alpha(u, level),
            "n": len(u),
            "agree": round(sum(a == b for a, b in u) / len(u), 3),
            "report": "agree" if k in AGREE_ONLY.get(task, ()) else "alpha",
        }
        for k, u in sorted(units.items())
    }


def all_scores(root: Path) -> dict:
    from .items import DEFAULT_JUDGE

    scores = {
        "judges": DEFAULT_JUDGE,
        "faithfulness": faithfulness_scores(root),
        "segment_checklist": checklist_scores(
            root, "judge_segment_checklist", DEFAULT_JUDGE["judge_segment_checklist"]
        ),
        "lesson_checklist": checklist_scores(
            root, "judge_lesson_checklist", DEFAULT_JUDGE["judge_lesson_checklist"]
        ),
        "storyboard_checklist": checklist_scores(
            root, "judge_storyboard_checklist", DEFAULT_JUDGE["judge_storyboard_checklist"]
        ),
        "pairwise_agent3": pairwise_scores(
            root, "judge_pairwise_segment", DEFAULT_JUDGE["judge_pairwise_segment"]
        ),
        "pairwise_agent2": pairwise_scores(
            root, "judge_pairwise_storyboard", DEFAULT_JUDGE["judge_pairwise_storyboard"]
        ),
        "tone": tone_scores(root),
        "solver": solver_scores(root),
        "agreement": {},
        "perturb": perturb_scores(root),
    }
    from .human import human_agreement

    scores["human"] = human_agreement(root)
    for task, judge in DEFAULT_JUDGE.items():
        if task in ("solver", "judge_faithfulness_verify"):
            continue
        scores["agreement"][task] = {
            "haiku_vs_sonnet": agreement(root, task, ("haiku", False), ("sonnet", False), "calib"),
            "self": agreement(root, task, (judge, False), (judge, True), "repeat"),
        }
    return scores
