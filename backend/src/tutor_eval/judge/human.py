"""Tek kişinin kalibrasyon etiketlemesi (docs/degerlendirme_plani.md, "Hakem kalibrasyonu").

- `build_form`: kalibrasyon kümesinden ~30 ikili karşılaştırma ve ~30 segment kontrol listesini tek
  bir bağımsız HTML sayfasına koyar (`runs/eval_judge/insan/form.html`). Sayfa hakemin cevabını ve
  maddenin modelini içermez; talimatlar hakemin system prompt'unun aynısıdır. Etiketler tarayıcıda
  saklanır; "Dışa aktar" ile `etiket_<ad>.json` indirilir ve `runs/eval_judge/insan/` altına konur.
- `human_agreement`: her etiket dosyası için insan–Haiku ve insan–Sonnet uyumu (Krippendorff α);
  iki ya da daha çok etiketleyen varsa insan–insan uyumu da.
"""

import hashlib
import json
import re
from pathlib import Path

from . import load_eval_prompt
from .aggregate import _checks, krippendorff_alpha
from .store import load_answer, records

FORM = Path(__file__).with_name("form.html")
N_PAIR = 30
N_CHECK = 30
CHECK_LINE = re.compile(r"^- \*\*(k(\d+)_\w+)\*\* — (.+)$", re.M)


def _variables(root: Path, task: str, item_id: str) -> dict:
    return json.loads((root / task / "variables" / f"{item_id}.json").read_text(encoding="utf-8"))


def _calib(root: Path, task: str, n: int) -> list[dict]:
    """Kalibrasyon kümesinin ilk n maddesi (küme modellere dengeli seçildi; ayna maddeleri yok)."""
    return [
        r
        for r in records(root, task)
        if "calib" in r["sets"] and "perturb" not in r["sets"] and "mirror_of" not in r["ctx"]
    ][:n]


def build_form(root: Path, out: Path, n_pair: int = N_PAIR, n_check: int = N_CHECK) -> dict:
    check_prompt = load_eval_prompt("judge_segment_checklist").system
    pair_prompt = load_eval_prompt("judge_pairwise_segment").system
    questions = [
        {"key": key, "code": f"K{num}", "text": text}
        for key, num, text in CHECK_LINE.findall(check_prompt)
    ]
    items = []
    for rec in _calib(root, "judge_segment_checklist", n_check):
        allowed, required = set(rec["ctx"]["na_allowed"]), set(rec["ctx"]["na_required"])
        items.append(
            {
                "id": rec["id"],
                "kind": "checklist",
                "variables": _variables(root, "judge_segment_checklist", rec["id"]),
                "questions": [
                    q | {"na_allowed": q["key"] in allowed, "na_required": q["key"] in required}
                    for q in questions
                ],
            }
        )
    for rec in _calib(root, "judge_pairwise_segment", n_pair):
        items.append(
            {
                "id": rec["id"],
                "kind": "pairwise",
                "variables": _variables(root, "judge_pairwise_segment", rec["id"]),
            }
        )
    form_id = hashlib.sha1("".join(i["id"] for i in items).encode()).hexdigest()[:8]
    data = {
        "form_id": form_id,
        "instructions": {"checklist": check_prompt, "pairwise": pair_prompt},
        "items": items,
    }
    payload = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(FORM.read_text(encoding="utf-8").replace("__DATA__", payload), encoding="utf-8")
    return {"form_id": form_id, "checklist": n_check, "pairwise": n_pair, "items": len(items)}


def _human_files(root: Path) -> dict[str, dict]:
    d = root / "insan"
    return {
        f.stem.removeprefix("etiket_"): json.loads(f.read_text(encoding="utf-8"))["labels"]
        for f in sorted(d.glob("etiket_*.json"))
    }


def _judge_labels(root: Path, task: str, judge: str, rec: dict) -> dict:
    out = load_answer(root, task, judge, rec)
    if out is None:
        return {}
    return _checks(out) if task.endswith("checklist") else {"winner": out.winner}


def _alpha(pairs: list[tuple]) -> dict:
    if not pairs:
        return {"alpha": None, "agree": None, "n": 0}
    a = krippendorff_alpha([list(p) for p in pairs])
    return {
        "alpha": None if a is None else round(a, 3),
        "agree": round(sum(x == y for x, y in pairs) / len(pairs), 3),
        "n": len(pairs),
    }


def human_agreement(root: Path) -> dict:
    """{etiketleyen: {görev: {haiku|sonnet: {hepsi, maddeler}}}}; birden çok etiketleyen varsa
    `_insan_insan`. Kontrol listesinde "hepsi": bütün maddeler (K1–K14) birlikte."""
    humans = _human_files(root)
    out: dict = {}
    tasks = {
        "judge_segment_checklist": {r["id"]: r for r in records(root, "judge_segment_checklist")},
        "judge_pairwise_segment": {r["id"]: r for r in records(root, "judge_pairwise_segment")},
    }
    for name, labels in humans.items():
        out[name] = {}
        for task, recs in tasks.items():
            row = {}
            for judge in ("haiku", "sonnet"):
                pooled: list[tuple] = []
                per_key: dict[str, list[tuple]] = {}
                for item_id, lab in labels.items():
                    if item_id not in recs:
                        continue
                    jl = _judge_labels(root, task, judge, recs[item_id])
                    for k, v in jl.items():
                        if k in lab:
                            pooled.append((lab[k], v))
                            per_key.setdefault(k, []).append((lab[k], v))
                row[judge] = {"hepsi": _alpha(pooled)}
                if task.endswith("checklist"):
                    row[judge]["maddeler"] = {k: _alpha(v) for k, v in sorted(per_key.items())}
            out[name][task] = row
    names = sorted(humans)
    if len(names) >= 2:
        a, b = humans[names[0]], humans[names[1]]
        pairs = [
            (a[i][k], b[i][k])
            for i in a.keys() & b.keys()
            for k in a[i].keys() & b[i].keys()
            if k != "note"
        ]
        out["_insan_insan"] = {"etiketleyenler": names[:2], **_alpha(pairs)}
    return out
