"""Hakem cevaplarının yeri, doğrulanması ve durum (docs/degerlendirme_plani.md, "Hakem çalıştırma
yöntemi").

Düzen (`runs/eval_judge/<görev>/`):
- `items/<id>.md` subagent'ın okuduğu madde · `items.jsonl` eşleme (model, bağlam; subagent okumaz)
  · `variables/<id>.json` maddenin girdileri (aşama 2 ve kalibrasyon için)
- `answers/<hakem>/<id>.json` ham cevap (subagent yazar; silinmez, değiştirilmez)
- `answers/<hakem>_r2/<id>.json` tekrar kümesinin ikinci cevabı
- `fixed/<hakem>/<id>.json` + `<id>.note.md` biçim düzeltmesi (hakemin kararı değişmez)
- `batches.jsonl` orkestratörün kaydı: hakem, model kimliği, Claude Code sürümü, maddeler
- `status_<hakem>.json` son doğrulamanın sonucu

Cevap durumu: `ok` (ham cevap geçerli), `fixed` (düzeltilmiş hâli geçerli), `invalid` (geçersiz,
düzeltme bekliyor), `missing` (cevap yok)."""

import hashlib
import json
import re
import subprocess
from datetime import UTC, datetime
from pathlib import Path

from pydantic import BaseModel, ValidationError

from tutor.config import REPO_ROOT

from . import TASKS
from .checks import problems

ROOT = REPO_ROOT / "runs" / "eval_judge"
JUDGES = ("haiku", "sonnet")
MODEL_IDS = {"haiku": "claude-haiku-5-5", "sonnet": "claude-sonnet-5-5"}
# Kapsam daraltma (karar, 6 Aralık; kota): maddelerin bir kısmı puanlatılmaz.
# - Segment düzeyindeki görevler (kontrol listesi, sadakat, ikili karşılaştırma): her dersin
#   segmentlerinin yarısı (yukarı yuvarlanır). Seçim (konu, profil, segment) üzerinden yapılır;
#   bütün modeller aynı plana göre aynı segmentleri ürettiğinden üç görevde de aynı segmentler
#   seçilir. Kalibrasyon ve hata ekleme maddeleri her zaman kalır; tekrar kümesi örneklemle küçülür.
# - Senaryo karşılaştırmasında tekrar kümesinin yarısı; segment kontrol listesinde (Sonnet)
#   tekrar kümesi yok (Sonnet'in kendi kendisiyle uyumu yalnızca segment karşılaştırmasında).
# - Ayna maddeleri (aynı çift, ters sıra; konum yanlılığı) örneklemden sonra en fazla MIRROR_KEEP.
# Seçim madde kimliğinin özetiyle yapılır; aynı girdiyle hep aynı sonuç. items.jsonl değişmez:
# kapsam `records` okunurken kümelere yansıtılır (`unsampled`, `repeat_dropped`).
SAMPLE_HALF = {"judge_segment_checklist", "judge_faithfulness", "judge_pairwise_segment"}
REPEAT_HALF = {"judge_pairwise_storyboard"}
NO_REPEAT = {"judge_segment_checklist"}
MIRROR_KEEP = {"judge_pairwise_segment": 20, "judge_pairwise_storyboard": 10}
FENCE = re.compile(r"^\s*```(?:json)?\s*\n(.*)\n\s*```\s*$", re.S)


def _rank(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _sampled_segments(recs: list[dict]) -> set[tuple]:
    """Her dersten (konu, profil) segmentlerin yarısı, yukarı yuvarlanarak."""
    by_lesson: dict[tuple, set[str]] = {}
    for r in recs:
        k = r["key"]
        by_lesson.setdefault((k.get("topic"), k.get("profile")), set()).add(k.get("segment"))
    keep = set()
    for (topic, profile), segs in by_lesson.items():
        order = sorted(segs, key=lambda s: _rank(f"{topic}|{profile}|{s}"))  # noqa: B023
        keep |= {(topic, profile, s) for s in order[: (len(order) + 1) // 2]}
    return keep


def apply_scope(task: str, recs: list[dict]) -> list[dict]:
    """Kapsam daraltmasını kümelere yansıtır (bkz. yukarıdaki kapsam tabloları)."""
    if task in SAMPLE_HALF:
        keep = _sampled_segments([r for r in recs if "perturb" not in r["sets"]])
        for r in recs:
            k = r["key"]
            if "perturb" in r["sets"] or "calib" in r["sets"]:
                continue
            if (k.get("topic"), k.get("profile"), k.get("segment")) not in keep:
                r["sets"] = [s for s in r["sets"] if s != "repeat"] + ["unsampled"]
    if task in NO_REPEAT:
        for r in recs:
            if "repeat" in r["sets"]:
                r["sets"] = [s for s in r["sets"] if s != "repeat"] + ["repeat_dropped"]
    if task in REPEAT_HALF:
        reps = sorted((r for r in recs if "repeat" in r["sets"]), key=lambda r: _rank(r["id"]))
        for r in reps[(len(reps) + 1) // 2 :]:
            r["sets"] = [s for s in r["sets"] if s != "repeat"] + ["repeat_dropped"]
    if task in MIRROR_KEEP:
        mirrors = sorted(
            (r for r in recs if "mirror_of" in r["ctx"] and "unsampled" not in r["sets"]),
            key=lambda r: _rank(r["id"]),
        )
        for r in mirrors[MIRROR_KEEP[task] :]:
            r["sets"] = [s for s in r["sets"] if s != "repeat"] + ["unsampled"]
    return recs


def records(root: Path, task: str) -> list[dict]:
    index = root / task / "items.jsonl"
    if not index.exists():
        return []
    recs = [json.loads(line) for line in index.read_text(encoding="utf-8").splitlines() if line]
    return apply_scope(task, recs)


def answer_dir(root: Path, task: str, judge: str, repeat: bool = False) -> Path:
    return root / task / "answers" / (f"{judge}_r2" if repeat else judge)


def fixed_path(root: Path, task: str, judge: str, item_id: str) -> Path:
    return root / task / "fixed" / judge / f"{item_id}.json"


def parse(task: str, text: str, ctx: dict) -> tuple[BaseModel | None, list[str]]:
    try:
        data = json.loads(text)
    except json.JSONDecodeError as e:
        return None, [f"JSON çözümlenemedi: {e}"]
    try:
        out = TASKS[task].model_validate(data)
    except ValidationError as e:
        return None, [f"şema: {err['loc']}: {err['msg']}" for err in e.errors()]
    return out, problems(out, ctx)


def auto_fix(text: str) -> tuple[str, str] | None:
    """Yalnızca kararı etkilemeyen biçim hatası: cevabın kod çiti içine yazılması."""
    m = FENCE.match(text)
    if m:
        return m.group(1), "otomatik: kod çiti (```) kaldırıldı"
    return None


def validate(root: Path, task: str, judge: str, repeat: bool = False) -> dict:
    """Bütün cevapları doğrular; geçersiz cevap için otomatik biçim düzeltmesini dener (ham cevap
    kalır, düzeltilmiş hâl `fixed/`'e not ile yazılır). Durumu yazar ve döndürür."""
    adir = answer_dir(root, task, judge, repeat)
    jname = f"{judge}_r2" if repeat else judge
    status: dict[str, dict] = {}
    for rec in records(root, task):
        if repeat and "repeat" not in rec["sets"]:
            continue
        raw = adir / f"{rec['id']}.json"
        if not raw.exists():
            status[rec["id"]] = {"state": "missing"}
            continue
        out, errs = parse(task, raw.read_text(encoding="utf-8"), rec["ctx"])
        if out is not None and not errs:
            status[rec["id"]] = {"state": "ok"}
            continue
        fixed = fixed_path(root, task, jname, rec["id"])
        if not fixed.exists():
            fix = auto_fix(raw.read_text(encoding="utf-8"))
            if fix:
                fixed.parent.mkdir(parents=True, exist_ok=True)
                fixed.write_text(fix[0], encoding="utf-8")
                fixed.with_suffix(".note.md").write_text(fix[1] + "\n", encoding="utf-8")
        if fixed.exists():
            fout, ferrs = parse(task, fixed.read_text(encoding="utf-8"), rec["ctx"])
            if fout is not None and not ferrs:
                status[rec["id"]] = {"state": "fixed"}
                continue
            errs = ferrs
        status[rec["id"]] = {"state": "invalid", "errors": errs}
    (root / task / f"status_{jname}.json").write_text(
        json.dumps(status, ensure_ascii=False, indent=1), encoding="utf-8"
    )
    return status


def load_answer(root: Path, task: str, judge: str, rec: dict, repeat: bool = False):
    """Geçerli cevap (önce düzeltilmiş hâl), yoksa None."""
    jname = f"{judge}_r2" if repeat else judge
    for p in (
        fixed_path(root, task, jname, rec["id"]),
        answer_dir(root, task, judge, repeat) / f"{rec['id']}.json",
    ):
        if p.exists():
            out, errs = parse(task, p.read_text(encoding="utf-8"), rec["ctx"])
            if out is not None and not errs:
                return out
    return None


def pending(root: Path, task: str, judge: str, subset: str, n: int) -> list[dict]:
    """Sıradaki n madde: cevabı olmayanlar. Geçersiz cevabı olan madde, ham cevap elle düzeltilene
    ya da `retire_invalid` ile kenara alınana kadar verilmez (ham cevabın üstüne yazılmasın)."""
    repeat = subset == "repeat"
    adir = answer_dir(root, task, judge, repeat)
    todo = []
    for rec in records(root, task):
        if subset != "all" and subset not in rec["sets"]:
            continue
        if subset == "all" and "perturb" in rec["sets"]:  # hata ekleme yalnızca kendi kümesinde
            continue
        if "unsampled" in rec["sets"]:  # kapsam dışı (SAMPLE_HALF)
            continue
        if (adir / f"{rec['id']}.json").exists():
            continue
        todo.append(
            {
                "item": str(root / task / "items" / f"{rec['id']}.md"),
                "answer": str(adir / f"{rec['id']}.json"),
            }
        )
        if len(todo) >= n:
            break
    return todo


def retire_invalid(root: Path, task: str, judge: str, repeat: bool = False) -> int:
    """Geçersiz ve düzeltilemeyen ham cevapları yeniden puanlatmadan önce kenara alır
    (`<id>.invalid_<n>.json`); silinmez. Döner: kenara alınan sayı."""
    adir = answer_dir(root, task, judge, repeat)
    moved = 0
    for rec in records(root, task):
        raw = adir / f"{rec['id']}.json"
        if raw.exists() and load_answer(root, task, judge, rec, repeat) is None:
            k = 1
            while (adir / f"{rec['id']}.invalid_{k}.json").exists():
                k += 1
            raw.rename(adir / f"{rec['id']}.invalid_{k}.json")
            moved += 1
    return moved


def claude_version() -> str:
    try:
        return subprocess.run(
            ["claude", "--version"], capture_output=True, text=True, timeout=20
        ).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return "bilinmiyor"


def log_batch(root: Path, task: str, judge: str, item_ids: list[str], note: str = "") -> dict:
    entry = {
        "at": datetime.now(UTC).isoformat(timespec="seconds"),
        "task": task,
        "judge": judge,
        "model": MODEL_IDS[judge.removesuffix("_r2")],
        "claude_code": claude_version(),
        "items": item_ids,
        "note": note,
    }
    with (root / task / "batches.jsonl").open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    return entry


def summary(root: Path) -> dict[str, dict]:
    """Görev × hakem başına madde ve cevap sayıları (son doğrulamaya göre değil, diskten)."""
    out = {}
    for task in TASKS:
        recs = [r for r in records(root, task) if "unsampled" not in r["sets"]]
        if not recs:
            continue
        row = {"items": len(recs)}
        for judge in JUDGES:
            for repeat in (False, True):
                name = f"{judge}_r2" if repeat else judge
                pool = [r for r in recs if not repeat or "repeat" in r["sets"]]
                done = sum(load_answer(root, task, judge, r, repeat) is not None for r in pool)
                raw = answer_dir(root, task, judge, repeat)
                n_raw = (
                    len(
                        [
                            p
                            for p in raw.glob("*.json")
                            if ".invalid_" not in p.name and ".wrong_model" not in p.name
                        ]
                    )
                    if raw.exists()
                    else 0
                )
                if n_raw:
                    row[name] = f"{done}/{len(pool)} geçerli ({n_raw} dosya)"
        out[task] = row
    return out
