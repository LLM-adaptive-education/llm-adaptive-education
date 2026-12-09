"""Hakem iş maddelerinin hazırlanması (docs/degerlendirme_plani.md, "Hakem çalıştırma yöntemi").

`runs/eval/` çıktılarından her görev için madde üretir. Bir madde, subagent'ın okuyacağı tek bir
Markdown dosyasıdır (`items/<id>.md`): prompt, girdiler ve cevap biçimi. Maddede model adı ve
çıktının yolu yoktur; kimlik modeli belli etmez. Maddenin hangi modele ait olduğu ve doğrulama
bağlamı ayrı bir eşleme dosyasındadır (`items.jsonl`); subagent onu okumaz.

Kümeler (`sets`):
- `calib`: kalibrasyon alt kümesi; iki hakemle de puanlanır, insanlar da etiketler.
- `pilot`: kalibrasyon kümesinin ilk maddeleri; pilot çalıştırma.
- `repeat`: aynı hakeme ikinci kez puanlatılan ~%10 (kendi kendisiyle uyum).
"""

import hashlib
import itertools
import json
import random
from dataclasses import dataclass, field
from pathlib import Path

from pydantic import BaseModel

from tutor.schemas import Assessment, LessonPlan, LessonStoryboard, Segment
from tutor_eval.generate.profiles import PROFILES

from . import (
    TASKS,
    lesson_text,
    load_eval_prompt,
    missed_text,
    plan_overview_text,
    plan_text,
    previous_text,
    profile_text,
    segment_text,
    spoken_text,
    storyboard_text,
)

SEED = 20261203
# Görev → varsayılan hakem (degerlendirme_plani.md, Değerlendirme modelleri)
# Raporlanan hakem (kalibrasyon sonucu, 4 Aralık; senaryo karşılaştırması 6 Aralık'ta Haiku'ya
# geçti: kota; Haiku–Sonnet α 0,69)
DEFAULT_JUDGE = {
    "judge_faithfulness": "haiku",
    "judge_faithfulness_verify": "sonnet",
    "judge_segment_checklist": "sonnet",
    "judge_lesson_checklist": "haiku",
    "judge_storyboard_checklist": "haiku",
    "judge_pairwise_segment": "sonnet",
    "judge_pairwise_storyboard": "haiku",
    "judge_tone": "haiku",
    "solver": "haiku",
}
# Kalibrasyon kümesinin büyüklüğü (madde); 0: insan etiketi gerekmez
CALIB_SIZE = {
    "judge_faithfulness": 15,  # ~15 segment ≈ 50+ ifade
    "judge_segment_checklist": 50,
    "judge_lesson_checklist": 20,
    "judge_storyboard_checklist": 20,
    "judge_pairwise_segment": 50,
    "judge_pairwise_storyboard": 20,
    "judge_tone": 30,  # doğru cevap bilinir; yalnızca Haiku–Sonnet karşılaştırması için
}
PILOT_SIZE = {"judge_faithfulness": 10, "judge_segment_checklist": 10, "judge_pairwise_segment": 20}
REPEAT_SHARE = 0.10
MIRROR_SHARE = 0.20  # ikili karşılaştırmada ters sırayla yeniden sorulan pay
PAIRS_PER_SLOT = {"judge_pairwise_segment": 6, "judge_pairwise_storyboard": 12}
TONE_PER_CELL = 6  # ton tahmini: model × ton başına segment
MODEL_ALIASES = {"alibaba:deepseek-v4.1-flash-1017": "alibaba:deepseek-v4.1-flash"}

ANSWER_NOTE = (
    "Cevabını yalnızca aşağıdaki JSON şemasına uyan tek bir JSON nesnesi olarak yaz: "
    "açıklama, kod çiti (```) ya da başka metin ekleme. Bütün alanlar zorunludur."
)


@dataclass
class Item:
    task: str
    key: dict  # maddenin kaynağı (model, konu, profil, segment …); subagent görmez
    variables: dict
    ctx: dict = field(default_factory=dict)  # doğrulama bağlamı (checks.problems)
    sets: list[str] = field(default_factory=list)

    @property
    def id(self) -> str:
        raw = json.dumps({"task": self.task, **self.key}, sort_keys=True, ensure_ascii=False)
        return (
            self.task.removeprefix("judge_")[:4] + "_" + hashlib.sha1(raw.encode()).hexdigest()[:10]
        )


def model_name(manifest: dict) -> str:
    return MODEL_ALIASES.get(manifest["model"], manifest["model"])


def _json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _ok_runs(out: Path, step: str, pattern: str = "*") -> list[tuple[Path, dict]]:
    runs = []
    for m in sorted(out.glob(f"{step}/*/*/{pattern}/manifest.json")):
        manifest = _json(m)
        if manifest.get("status") == "ok":
            runs.append((m.parent, manifest))
    return runs


# --- Agent 3 ---


@dataclass
class Lesson:
    model: str
    topic: str
    profile: str
    plan: LessonPlan
    segments: list[Segment]
    knowledge: str


def agent3_lessons(out: Path) -> list[Lesson]:
    lessons = []
    for d, m in _ok_runs(out, "agent3", "*_r1"):
        plan = LessonPlan.model_validate_json((d / "05_plan.json").read_text(encoding="utf-8"))
        segs = [
            Segment.model_validate_json(p.read_text(encoding="utf-8"))
            for p in sorted(d.glob("segment_*.json"))
        ]
        knowledge = (out / m["base"]["agent1"] / "konu_bilgisi.md").read_text(encoding="utf-8")
        lessons.append(Lesson(model_name(m), m["topic"], m["profile"], plan, segs, knowledge))
    return lessons


def _planned(lesson: Lesson, seg: Segment):
    return next(p for p in lesson.plan.segments if p.segment_id == seg.segment_id)


def segment_items(lessons: list[Lesson]) -> dict[str, list[Item]]:
    faith, checklist, lesson_items = [], [], []
    for les in lessons:
        profile = profile_text(PROFILES[les.profile])
        base = {"model": les.model, "topic": les.topic, "profile": les.profile}
        for seg in les.segments:
            planned = _planned(les, seg)
            key = {**base, "segment": seg.segment_id}
            text = segment_text(seg)
            faith.append(
                Item(
                    "judge_faithfulness",
                    key,
                    {
                        "knowledge": les.knowledge,
                        "segment_title": planned.concept_name,
                        "segment_text": text,
                    },
                )
            )
            na_required = []
            if planned.depth != "detailed":
                na_required.append("k5_worked_example")
            if not planned.missed_questions:
                na_required += ["k9_missed_addressed", "k10_misconception_explained"]
            checklist.append(
                Item(
                    "judge_segment_checklist",
                    key,
                    {
                        "profile": profile,
                        "plan": plan_text(les.plan, planned),
                        "previous": previous_text(les.plan, planned),
                        "missed": missed_text(planned),
                        "segment_text": text,
                    },
                    ctx={
                        "na_allowed": [*na_required, "k6_interest_fit"],
                        "na_required": na_required,
                    },
                )
            )
        lesson_items.append(
            Item(
                "judge_lesson_checklist",
                base,
                {"tone": les.plan.tone, "lesson_text": lesson_text(les.segments)},
            )
        )
    return {
        "judge_faithfulness": faith,
        "judge_segment_checklist": checklist,
        "judge_lesson_checklist": lesson_items,
    }


def tone_items(lessons: list[Lesson], rng: random.Random) -> list[Item]:
    """Her model × ton için TONE_PER_CELL segment (örneklem)."""
    cells: dict[tuple[str, str], list[tuple[Lesson, Segment]]] = {}
    for les in lessons:
        for seg in les.segments:
            cells.setdefault((les.model, les.plan.tone), []).append((les, seg))
    items = []
    for (model, tone), pool in sorted(cells.items()):
        for les, seg in rng.sample(pool, min(TONE_PER_CELL, len(pool))):
            key = {"model": model, "topic": les.topic, "profile": les.profile}
            items.append(
                Item(
                    "judge_tone",
                    {**key, "segment": seg.segment_id},
                    {"spoken": spoken_text(seg)},
                    ctx={"truth": tone},
                )
            )
    return items


def pair_schedule(models: list[str], n_slots: int, per_slot: int, rng: random.Random):
    """Her yuvaya per_slot çift: bütün çiftler karıştırılıp sırayla dağıtılır; böylece her çift
    ve her model yaklaşık eşit sayıda karşılaştırılır."""
    pairs = list(itertools.combinations(sorted(models), 2))
    pool: list[tuple[str, str]] = []
    out = []
    for _ in range(n_slots):
        slot = []
        while len(slot) < per_slot:
            if not pool:
                pool = pairs[:]
                rng.shuffle(pool)
            p = pool.pop()
            if p not in slot:
                slot.append(p)
        out.append(slot)
    return out


def _pair_items(task, slots, texts, variables_for, rng) -> list[Item]:
    """slots: [(slot_key, {model: payload})]; texts(payload) → metin."""
    models = sorted({m for _, by_model in slots for m in by_model})
    schedule = pair_schedule(models, len(slots), PAIRS_PER_SLOT[task], rng)
    items = []
    for (slot_key, by_model), pairs in zip(slots, schedule, strict=True):
        for m1, m2 in pairs:
            if m1 not in by_model or m2 not in by_model:
                continue
            a, b = (m1, m2) if rng.random() < 0.5 else (m2, m1)
            key = {**slot_key, "a": a, "b": b}
            variables = {
                **variables_for(by_model[a]),
                "text_a": texts(by_model[a]),
                "text_b": texts(by_model[b]),
            }
            item = Item(task, key, variables, ctx={"a": a, "b": b})
            items.append(item)
            if rng.random() < MIRROR_SHARE:
                mirror_vars = {
                    **variables,
                    "text_a": variables["text_b"],
                    "text_b": variables["text_a"],
                }
                items.append(
                    Item(
                        task,
                        {**slot_key, "a": b, "b": a, "mirror_of": item.id},
                        mirror_vars,
                        ctx={"a": b, "b": a, "mirror_of": item.id},
                    )
                )
    return items


def pairwise_segment_items(lessons: list[Lesson], rng: random.Random) -> list[Item]:
    slots: dict[tuple, dict] = {}
    for les in lessons:
        for seg in les.segments:
            slots.setdefault((les.topic, les.profile, seg.segment_id), {})[les.model] = (les, seg)
    ordered = [
        ({"topic": t, "profile": p, "segment": s}, by_model)
        for (t, p, s), by_model in sorted(slots.items())
    ]

    def variables_for(payload):
        les, seg = payload
        planned = _planned(les, seg)
        return {
            "profile": profile_text(PROFILES[les.profile]),
            "plan": plan_text(les.plan, planned),
            "missed": missed_text(planned),
        }

    return _pair_items(
        "judge_pairwise_segment", ordered, lambda p: segment_text(p[1]), variables_for, rng
    )


# --- Agent 2 ---


@dataclass
class Board:
    model: str
    topic: str
    profile: str
    plan: LessonPlan
    board: LessonStoryboard


def agent2_boards(out: Path) -> list[Board]:
    boards = []
    for d, m in _ok_runs(out, "agent2", "*_r1"):
        plan = LessonPlan.model_validate_json((d / "05_plan.json").read_text(encoding="utf-8"))
        board = LessonStoryboard.model_validate_json(
            (d / "06_storyboard.json").read_text(encoding="utf-8")
        )
        boards.append(Board(model_name(m), m["topic"], m["profile"], plan, board))
    return boards


def _board_vars(b: Board) -> dict:
    return {
        "profile": profile_text(PROFILES[b.profile]),
        "plan": plan_overview_text(b.plan),
        "missed": missed_text(b.plan.segments),
    }


def storyboard_items(boards: list[Board], rng: random.Random) -> dict[str, list[Item]]:
    checklist = []
    for b in boards:
        na_required = (
            [] if any(s.missed_questions for s in b.plan.segments) else ["s2_missed_targeted"]
        )
        checklist.append(
            Item(
                "judge_storyboard_checklist",
                {"model": b.model, "topic": b.topic, "profile": b.profile},
                {**_board_vars(b), "storyboard": storyboard_text(b.board)},
                ctx={"na_allowed": [*na_required, "s6_interest_fit"], "na_required": na_required},
            )
        )
    slots: dict[tuple, dict] = {}
    for b in boards:
        slots.setdefault((b.topic, b.profile), {})[b.model] = b
    ordered = [({"topic": t, "profile": p}, bm) for (t, p), bm in sorted(slots.items())]
    pairs = _pair_items(
        "judge_pairwise_storyboard",
        ordered,
        lambda b: storyboard_text(b.board),
        _board_vars,
        rng,
    )
    return {"judge_storyboard_checklist": checklist, "judge_pairwise_storyboard": pairs}


# --- Çözücü (Agent 1 testleri) ---


def solver_items(out: Path) -> list[Item]:
    """Her konu × model için ilk başarılı Agent 1 tekrarının ön ve son testi; kaynakla ve
    kaynaksız. Kaynak, aynı çalıştırmanın konu bilgisidir (testler ondan üretildi)."""
    first: dict[tuple[str, str], tuple[Path, dict]] = {}
    for d, m in _ok_runs(out, "agent1"):
        k = (m["topic"], model_name(m))
        if k not in first or d.name < first[k][0].name:
            first[k] = (d, m)
    items = []
    for (topic, model), (d, _) in sorted(first.items()):
        knowledge = (d / "konu_bilgisi.md").read_text(encoding="utf-8")
        for kind in ("pre", "post"):
            test = Assessment.model_validate_json(
                (d / f"03_{kind}_test.json").read_text(encoding="utf-8")
            )
            # Doğru şıkkı tek olmayan soru çözücüye verilmez (anahtar belirsiz); sayısı kaydedilir.
            valid = [q for q in test.questions if sum(o.correct for o in q.options) == 1]
            questions = "\n\n".join(
                f"### {q.id}\n{q.stem}\n"
                + "\n".join(f"{i}) {o.text}" for i, o in enumerate(q.options))
                for q in valid
            )
            ctx = {
                "n_options": {q.id: len(q.options) for q in valid},
                "correct": {
                    q.id: next(i for i, o in enumerate(q.options) if o.correct) for q in valid
                },
                "excluded": [q.id for q in test.questions if q not in valid],
            }
            for condition in ("source", "no_source"):
                context = (
                    f"## Konu metni\n\n{knowledge}"
                    if condition == "source"
                    else "(Konu metni yok.)"
                )
                items.append(
                    Item(
                        "solver",
                        {
                            "model": model,
                            "topic": topic,
                            "test": kind,
                            "condition": condition,
                            "run": d.name,
                        },
                        {"context": context, "questions": questions},
                        ctx=ctx,
                    )
                )
    return items


# --- Sadakat aşama 2 ---


def verify_items(stage1: list[tuple[dict, dict, BaseModel]]) -> list[Item]:
    """stage1: [(madde kaydı, değişkenler, FaithfulnessOut)]. "contradicted" ifade içeren her
    segment için bir madde."""
    items = []
    for record, variables, out in stage1:
        idx = [i for i, c in enumerate(out.claims) if c.label == "contradicted"]
        if not idx:
            continue
        claims = "\n".join(
            f"{i}) {out.claims[i].claim} (önceki kanıt: {out.claims[i].evidence or '—'})"
            for i in idx
        )
        items.append(
            Item(
                "judge_faithfulness_verify",
                {**record["key"], "stage1": record["id"]},
                {**variables, "claims": claims},
                ctx={"claim_indices": idx, "stage1": record["id"]},
                sets=[s for s in record.get("sets", []) if s != "repeat"],
            )
        )
    return items


# --- Kümeler ve yazma ---


def assign_sets(task: str, items: list[Item], rng: random.Random) -> None:
    """Kalibrasyon kümesi modellere dengeli seçilir (her modelden sırayla); pilot onun ilk
    maddeleridir. Ayna maddeleri (ters sıra) kümelere ayrıca girmez."""
    base = [it for it in items if "mirror_of" not in it.ctx]
    by_model: dict[str, list[Item]] = {}
    for it in base:
        by_model.setdefault(it.key.get("model") or it.key.get("a", ""), []).append(it)
    for pool in by_model.values():
        rng.shuffle(pool)
    calib: list[Item] = []
    n = CALIB_SIZE.get(task, 0)
    while len(calib) < n and any(by_model.values()):
        for m in sorted(by_model):
            if by_model[m] and len(calib) < n:
                calib.append(by_model[m].pop())
    for i, it in enumerate(calib):
        it.sets.append("calib")
        if i < PILOT_SIZE.get(task, 0):
            it.sets.append("pilot")
    for it in base:
        if rng.random() < REPEAT_SHARE:
            it.sets.append("repeat")


def render(item: Item) -> str:
    prompt = load_eval_prompt(item.task)
    schema = json.dumps(
        TASKS[item.task].model_json_schema(), ensure_ascii=False, separators=(",", ":")
    )
    return (
        f"# Değerlendirme maddesi {item.id}\n\n"
        f"## Talimat\n\n{prompt.system}\n\n"
        f"## Girdi\n\n{prompt.render_user(**item.variables)}\n\n"
        f"## Cevap biçimi\n\n{ANSWER_NOTE}\n\n```json\n{schema}\n```\n"
    )


def write_items(root: Path, task: str, items: list[Item]) -> int:
    """Maddeleri yazar. Var olan madde dosyası değişmez (cevaplar ona dayanır); yalnızca yeni
    maddeler eklenir. Döner: yeni madde sayısı."""
    d = root / task
    (d / "items").mkdir(parents=True, exist_ok=True)
    index = d / "items.jsonl"
    known = set()
    if index.exists():
        known = {json.loads(line)["id"] for line in index.read_text(encoding="utf-8").splitlines()}
    new = 0
    with index.open("a", encoding="utf-8") as f:
        for it in items:
            if it.id in known:
                continue
            (d / "items" / f"{it.id}.md").write_text(render(it), encoding="utf-8")
            record = {"id": it.id, "key": it.key, "ctx": it.ctx, "sets": it.sets}
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
            (d / "variables").mkdir(exist_ok=True)
            (d / "variables" / f"{it.id}.json").write_text(
                json.dumps(it.variables, ensure_ascii=False), encoding="utf-8"
            )
            known.add(it.id)
            new += 1
    return new


def build_all(out: Path) -> dict[str, list[Item]]:
    """Sadakat aşama 2 dışındaki bütün görevlerin maddeleri (aşama 2, aşama 1'in cevaplarından)."""
    rng = random.Random(SEED)
    lessons = agent3_lessons(out)
    tasks = segment_items(lessons)
    tasks["judge_tone"] = tone_items(lessons, rng)
    tasks["judge_pairwise_segment"] = pairwise_segment_items(lessons, rng)
    tasks.update(storyboard_items(agent2_boards(out), rng))
    tasks["solver"] = solver_items(out)
    for task, items in tasks.items():
        assign_sets(task, items, rng)
    return tasks
