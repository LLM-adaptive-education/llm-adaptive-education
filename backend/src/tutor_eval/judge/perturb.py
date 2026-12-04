"""Bilinen hata ekleme (docs/degerlendirme_plani.md, "Hakem kalibrasyonu"). LLM gerekmez.

Var olan maddelerin değişkenlerinden (model adı içermez) kodla bozulmuş kopyalar üretilir. Doğru
cevap bilindiği için insan etiketi gerekmez; hakemler (Haiku ve Sonnet) bozuk maddeleri hangisinin
bozuk olduğunu bilmeden, `perturb` kümesinde puanlar. Bozuk maddeler model puanlarına girmez.

- Sadakat: seslendirmede geçen ve konu bilgisinde de bulunan bir sayı segmentin her yerinde
  değiştirilir. Beklenen: yeni sayıyı içeren bir ifade "çelişiyor".
- Segment kontrol listesi (kaynak: kalibrasyon kümesi):
    - K5: `detailed` segmentten çözümlü örnek sahneleri çıkarılır → "hayır".
    - K12: aynı dersin önceki bir segmentinden bir konu sahnesi başa eklenir → "hayır".
    - K13: her ekran yazısı, ardından gelen seslendirme cümlesinin aynısı yapılır → "hayır".
- İkili karşılaştırma (kaynak: kalibrasyon kümesi): segmentin asıl hâli ile bozuk hâli. Bozuk
  hâlde en uzun konu sahnesi çıkarılır ve kalan sahnelerin sırası karıştırılır; yarısında bozuk hâl
  bir sahnenin tekrarıyla asıl hâlden uzun yapılır (uzunluk yanlılığı). Beklenen: asıl hâl kazanır.
"""

import json
import random
import re
from pathlib import Path

from .items import Item
from .store import records

SEED = 20261204
N_FAITH = 30
N_CHECK = 10  # her bozma türü için
N_PAIR = 20
NUM = re.compile(r"(?<![\d.,])\d{2,4}(?![\d.,])")
SCENE = re.compile(r"^### Sahne \d+ \((\w+)\)$")


def _variables(root: Path, task: str, item_id: str) -> dict:
    return json.loads((root / task / "variables" / f"{item_id}.json").read_text(encoding="utf-8"))


def scenes(text: str) -> list[tuple[str, list[str]]]:
    """segment_text → [(tür, satırlar)]."""
    out: list[tuple[str, list[str]]] = []
    for line in text.splitlines():
        m = SCENE.match(line)
        if m:
            out.append((m.group(1), []))
        elif out:
            out[-1][1].append(line)
    return out


def join(parts: list[tuple[str, list[str]]]) -> str:
    lines = []
    for n, (kind, body) in enumerate(parts, 1):
        lines.append(f"### Sahne {n} ({kind})")
        lines += body
    return "\n".join(lines)


def _words(body: list[str]) -> int:
    return sum(len(line.split()) for line in body if line.startswith("Ses:"))


def _balanced(recs: list[dict], n: int, rng: random.Random) -> list[dict]:
    """Konu ve modele dengeli seçim: (konu, model) gruplarından sırayla."""
    groups: dict[tuple, list[dict]] = {}
    for r in recs:
        groups.setdefault((r["key"].get("topic"), r["key"].get("model")), []).append(r)
    for g in groups.values():
        rng.shuffle(g)
    keys = sorted(groups, key=str)
    rng.shuffle(keys)
    out: list[dict] = []
    while len(out) < n and any(groups.values()):
        for k in keys:
            if groups[k] and len(out) < n:
                out.append(groups[k].pop())
    return out


def _new_number(token: str, forbidden: set[str]) -> str:
    """+10: son rakam (dolayısıyla Türkçe ekin ses uyumu) değişmez, bozma ekten belli olmaz."""
    n = int(token)
    step = 10
    new = n + step
    while str(new) in forbidden:
        new += step
    return str(new)


def faithfulness_items(root: Path, rng: random.Random) -> list[Item]:
    task = "judge_faithfulness"
    candidates = []
    for rec in records(root, task):
        if "perturb" in rec["sets"]:
            continue
        v = _variables(root, task, rec["id"])
        spoken = "\n".join(x for x in v["segment_text"].splitlines() if x.startswith("Ses:"))
        known = set(NUM.findall(v["knowledge"]))
        shared = sorted(set(NUM.findall(spoken)) & known)
        if shared:
            candidates.append((rec, v, shared, known))
    by_id = {c[0]["id"]: c for c in candidates}
    chosen = _balanced([c[0] for c in candidates], N_FAITH, rng)
    items = []
    for rec in chosen:
        _, v, shared, known = by_id[rec["id"]]
        old = rng.choice(shared)
        new = _new_number(old, known | set(NUM.findall(v["segment_text"])))
        text = re.sub(rf"(?<![\d.,]){old}(?![\d.,])", new, v["segment_text"])
        items.append(
            Item(
                task,
                {"perturb": "number", "source": rec["id"]},
                {**v, "segment_text": text},
                ctx={"perturb": "number", "source": rec["id"], "old": old, "new": new},
                sets=["perturb"],
            )
        )
    return items


def _lesson_key(rec: dict) -> tuple:
    k = rec["key"]
    return (k["model"], k["topic"], k["profile"])


def checklist_items(root: Path, rng: random.Random) -> list[Item]:
    task = "judge_segment_checklist"
    recs = [r for r in records(root, task) if "perturb" not in r["sets"]]
    calib = [r for r in recs if "calib" in r["sets"]]
    by_lesson: dict[tuple, list[dict]] = {}
    for r in recs:
        by_lesson.setdefault(_lesson_key(r), []).append(r)
    for segs in by_lesson.values():
        segs.sort(key=lambda r: r["key"]["segment"])
    items = []
    used: set[str] = set()

    def add(kind: str, rec: dict, text: str, v: dict) -> None:
        used.add(rec["id"])
        items.append(
            Item(
                task,
                {"perturb": kind, "source": rec["id"]},
                {**v, "segment_text": text},
                ctx={**rec["ctx"], "perturb": kind, "source": rec["id"]},
                sets=["perturb"],
            )
        )

    # K5: çözümlü örnek sahneleri çıkar (yalnızca K5'in uygulanabildiği, yani detailed segmentler)
    k5 = []
    for r in calib:
        if "k5_worked_example" in r["ctx"]["na_required"]:
            continue
        parts = scenes(_variables(root, task, r["id"])["segment_text"])
        if any(k == "worked_example" for k, _ in parts) and any(k == "concept" for k, _ in parts):
            k5.append(r)
    for r in _balanced(k5, N_CHECK, rng):
        v = _variables(root, task, r["id"])
        parts = [p for p in scenes(v["segment_text"]) if p[0] != "worked_example"]
        add("k5", r, join(parts), v)

    # K12: önceki bir segmentin en uzun konu sahnesini başa (başlık sahnesinden sonra) ekle
    k12 = []
    for r in calib:
        segs = by_lesson[_lesson_key(r)]
        if r["id"] not in used and segs.index(r) > 0:
            k12.append(r)
    for r in _balanced(k12, N_CHECK, rng):
        segs = by_lesson[_lesson_key(r)]
        prev = rng.choice(segs[: segs.index(r)])
        prev_parts = [p for p in scenes(_variables(root, task, prev["id"])["segment_text"])]
        concept = [p for p in prev_parts if p[0] == "concept"] or prev_parts
        borrowed = max(concept, key=lambda p: _words(p[1]))
        v = _variables(root, task, r["id"])
        parts = scenes(v["segment_text"])
        at = 1 if parts and parts[0][0] == "title" else 0
        add("k12", r, join(parts[:at] + [borrowed] + parts[at:]), v)

    # K13: her ekran yazısını, sahnede ondan sonra gelen seslendirme cümlesiyle aynı yap
    k13 = []
    for r in calib:
        if r["id"] in used:
            continue
        text = _variables(root, task, r["id"])["segment_text"]
        if sum(x.startswith("Ekran:") for x in text.splitlines()) >= 2:
            k13.append(r)
    for r in _balanced(k13, N_CHECK, rng):
        v = _variables(root, task, r["id"])
        parts = []
        for kind, body in scenes(v["segment_text"]):
            spoken = [x.removeprefix("Ses: ") for x in body if x.startswith("Ses:")]
            new_body = []
            for i, line in enumerate(body):
                if line.startswith("Ekran:") and spoken:
                    later = [x.removeprefix("Ses: ") for x in body[i:] if x.startswith("Ses:")]
                    line = "Ekran: " + (later[0] if later else spoken[-1])
                new_body.append(line)
            parts.append((kind, new_body))
        add("k13", r, join(parts), v)
    return items


def degrade(text: str, rng: random.Random, longer: bool) -> str | None:
    parts = scenes(text)
    concept = [i for i, p in enumerate(parts) if p[0] == "concept"]
    if len(parts) < 3 or not concept:
        return None
    drop = max(concept, key=lambda i: _words(parts[i][1]))
    rest = [p for i, p in enumerate(parts) if i != drop]
    head = rest[:1] if rest[0][0] == "title" else []
    body = rest[len(head) :]
    for _ in range(10):
        shuffled = body[:]
        rng.shuffle(shuffled)
        if shuffled != body or len(body) < 2:
            break
    out = head + shuffled
    if longer:
        filler = max(body, key=lambda p: _words(p[1]))
        while len(join(out)) <= len(text):
            out.insert(rng.randrange(len(head), len(out) + 1), filler)
    return join(out)


def pairwise_items(root: Path, rng: random.Random) -> list[Item]:
    src = "judge_segment_checklist"
    calib = [r for r in records(root, src) if "calib" in r["sets"] and "perturb" not in r["sets"]]
    usable = [
        r
        for r in calib
        if len([p for p in scenes(_variables(root, src, r["id"])["segment_text"])]) >= 3
    ]
    items = []
    for n, r in enumerate(_balanced(usable, N_PAIR, rng)):
        v = _variables(root, src, r["id"])
        longer = n % 2 == 1
        bad = degrade(v["segment_text"], rng, longer)
        if bad is None:
            continue
        original_first = (n // 2) % 2 == 0  # asıl hâlin yeri ve bozuğun uzunluğu çapraz dengeli
        a, b = (v["segment_text"], bad) if original_first else (bad, v["segment_text"])
        items.append(
            Item(
                "judge_pairwise_segment",
                {"perturb": "degrade", "source": r["id"]},
                {
                    "profile": v["profile"],
                    "plan": v["plan"],
                    "missed": v["missed"],
                    "text_a": a,
                    "text_b": b,
                },
                ctx={
                    "perturb": "degrade",
                    "source": r["id"],
                    "expected": "A" if original_first else "B",
                    "longer_degraded": longer,
                },
                sets=["perturb"],
            )
        )
    return items


def build(root: Path) -> dict[str, list[Item]]:
    rng = random.Random(SEED)
    return {
        "judge_faithfulness": faithfulness_items(root, rng),
        "judge_segment_checklist": checklist_items(root, rng),
        "judge_pairwise_segment": pairwise_items(root, rng),
    }
