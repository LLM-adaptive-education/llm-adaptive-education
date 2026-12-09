"""Planlayıcı (tamamen kod, LLM yok): ön test + sonucu + kavram haritası + profil → `LessonPlan`.

Dersin kısıtlarını üretir; anlatım tasarımı (slaytlar, örnekler, ilgi alanı temaları) ders
mimarının (Agent 2) işidir (Mimari kararlar 4). Segment birimi ana kavramdır; derinlik alt kavram
düzeyinde seçilir (karar, 12 Kasım). Uyguladığı kurallar (docs/pedagoji_kurallari.md):
- P10: ana kavramlar ve segment içindeki alt kavramlar ön koşul sırasına uyar.
- P11: derinlik, puanlama ve çıkarımın sonucuna (P44) göre alt kavram düzeyinde seçilir.
- P13: ön testte yanlış cevaplanan sorular, ölçtükleri kavramların ana kavramının
  segmentine yazılır.
"""

import json
from dataclasses import dataclass

from tutor.prompts import PROMPTS_DIR
from tutor.schemas import (
    Assessment,
    AssessmentResult,
    ConceptMap,
    GlossaryTerm,
    LearnerProfile,
    LessonPlan,
    MissedQuestion,
    PlannedLink,
    PlannedSegment,
    PlannedSubconcept,
)
from tutor.schemas.profile import Tone

KNOWN = 1.0
"""Bu puandan (ve üstünden) kavram "biliniyor" sayılır."""

BASE_SECONDS = {"recap": 10, "standard": 25, "detailed": 45}
"""Alt kavram başına taban süre; segmentin süresi anlatılan alt kavramların toplamıdır."""
PACE_FACTOR = {"slow_detailed": 1.3, "medium": 1.0, "fast_summary": 0.7}
DEPTH_RANK = {"recap": 0, "standard": 1, "detailed": 2}


@dataclass(frozen=True)
class Decision:
    """Bir anlatım biriminin (alt kavram; alt kavramı olmayan ana kavramda kendisi) derinliği."""

    concept_id: str
    main_id: str
    depth: str | None  # None: plana girmez


def units(cmap: ConceptMap) -> list[tuple[str, str]]:
    """(ana kavram, anlatım birimi) çiftleri, ders sırasıyla (P10)."""
    pairs = []
    for main in cmap.main_order():
        kids = cmap.children_order(main)
        pairs += [(main, k) for k in kids] if kids else [(main, main)]
    return pairs


def _units_of(cmap: ConceptMap, concept_id: str) -> list[str]:
    kids = [c.id for c in cmap.children(concept_id)]
    return kids or [concept_id]


def decide_depths(
    cmap: ConceptMap, result: AssessmentResult, profile: LearnerProfile
) -> list[Decision]:
    """P11: her anlatım birimi için derinlik, ders sırasıyla."""
    pairs = units(cmap)
    score = {u: result.concept_scores.get(u) for _, u in pairs}
    known = {u for u, s in score.items() if s is not None and s >= KNOWN}
    taught = [u for _, u in pairs if u not in known]
    # Anlatılacak bir birimin (ya da ana kavramının) ön koşulu biliniyorsa kısaca hatırlatılır.
    needed_as_prereq: set[str] = set()
    for u in taught:
        for p in cmap.prerequisites_of(u) + cmap.prerequisites_of(cmap.main_of(u)):
            needed_as_prereq |= {x for x in _units_of(cmap, p) if x in known}
    decisions = []
    for main, u in pairs:
        s = score[u]
        if u in known:
            keep = u in needed_as_prereq or profile.learning_style == "from_basics"
            depth = "recap" if keep else None
        elif s is None or s > 0:  # ölçülmemiş ya da kısmen bilinen
            depth = "standard"
        else:
            depth = "standard" if profile.learning_style == "key_points_only" else "detailed"
        decisions.append(Decision(u, main, depth))
    if not any(d.depth for d in decisions):  # her şey biliniyor: kısa bir tekrar dersi
        decisions = [Decision(d.concept_id, d.main_id, "recap") for d in decisions]
    return decisions


def target_seconds(depths: list[str], profile: LearnerProfile) -> int:
    """Segment süresi: alt kavramların taban sürelerinin toplamı × hız çarpanı."""
    seconds = sum(BASE_SECONDS[d] for d in depths) * PACE_FACTOR[profile.pace]
    return int(min(600, max(10, round(seconds / 5) * 5)))


def missed_questions(
    pre_test: Assessment, result: AssessmentResult, cmap: ConceptMap
) -> dict[str, list[MissedQuestion]]:
    """P13: ana kavram id → onu ya da alt kavramlarını ölçen ve yanlış cevaplanan (ya da boş
    bırakılan) sorular."""
    answers = {a.question_id: a.option_index for a in result.answers}
    known_ids = {c.id for c in cmap.concepts}
    missed: dict[str, list[MissedQuestion]] = {}
    for q in pre_test.questions:
        index = answers.get(q.id)
        chosen = q.options[index] if index is not None else None
        if chosen is not None and chosen.correct:
            continue
        correct = next((o.text for o in q.options if o.correct), "")
        item = MissedQuestion(stem=q.stem, chosen=chosen.text if chosen else None, correct=correct)
        mains = dict.fromkeys(cmap.main_of(c) for c in q.concept_ids if c in known_ids)
        for main in mains:
            missed.setdefault(main, []).append(item)
    return missed


def format_subconcepts(segment: PlannedSegment, indent: str = "") -> list[str]:
    """Agent 2 ve Agent 3'e giden metin: segmentte anlatılacak alt kavramlar (P11)."""
    if not segment.subconcepts:
        return []
    lines = [f"{indent}Anlatılacak alt kavramlar (sırayla):"]
    lines += [f"{indent}  - {s.name} [{s.depth}]: {s.definition}" for s in segment.subconcepts]
    return lines


def format_missed(questions: list[MissedQuestion], indent: str = "") -> list[str]:
    """Agent 2 ve Agent 3'e giden metin: yanlış cevaplanan sorular (P25)."""
    if not questions:
        return []
    lines = [f"{indent}Öğrencinin ön testte yanlış yaptığı sorular:"]
    for m in questions:
        chosen = m.chosen or "boş bıraktı"
        lines.append(f"{indent}  - Soru: {m.stem} | Seçtiği: {chosen} | Doğru: {m.correct}")
    return lines


def plan_lesson(
    *,
    lesson_id: str,
    cmap: ConceptMap,
    pre_test: Assessment,
    result: AssessmentResult,
    profile: LearnerProfile,
    avatar_id: str | None = None,
    tone: Tone | None = None,
) -> LessonPlan:
    """`avatar_id` verilmezse öğrencinin seçtiği avatar (`profile.avatar`) kullanılır.
    `tone` verilirse profildeki tonun yerine kullanılır (değerlendirmede ve pilotta aynı
    öğrenciye farklı tonda ders vermek için); kullanıcının seçimini değiştirmez."""
    texts = json.loads((PROMPTS_DIR / profile.language / "planner.json").read_text("utf-8"))
    missed = missed_questions(pre_test, result, cmap)
    by_main: dict[str, list[Decision]] = {}
    for d in decide_depths(cmap, result, profile):
        if d.depth is not None:
            by_main.setdefault(d.main_id, []).append(d)
    segments: list[PlannedSegment] = []
    for main_id, decisions in by_main.items():  # sözlük sırası = ders sırası
        main = cmap.concept(main_id)
        depths = [d.depth for d in decisions if d.depth]
        depth = max(depths, key=DEPTH_RANK.__getitem__)
        subconcepts = []
        for d in decisions:
            if d.concept_id == main_id:  # alt kavramı olmayan ana kavram
                continue
            c = cmap.concept(d.concept_id)
            subconcepts.append(
                PlannedSubconcept(
                    concept_id=c.id, name=c.name, definition=c.definition, depth=d.depth
                )
            )
        segments.append(
            PlannedSegment(
                segment_id=f"seg_{len(segments):02d}",
                concept_id=main.id,
                concept_name=main.name,
                order=len(segments),
                depth=depth,
                subconcepts=subconcepts,
                target_duration_sec=target_seconds(depths, profile),
                goal=texts["goal"][depth].format(name=main.name, definition=main.definition),
                missed_questions=missed.get(main.id, []),  # P13
            )
        )
    planned = {s.concept_id for s in segments}
    links = [
        PlannedLink(
            source=cmap.concept(link.source_id).name,
            target=cmap.concept(link.target_id).name,
            kind=link.kind,
            description=link.description,
        )
        for link in cmap.links
        if cmap.main_of(link.source_id) in planned and cmap.main_of(link.target_id) in planned
    ]
    return LessonPlan(
        lesson_id=lesson_id,
        learner_id=profile.learner_id,
        topic=cmap.topic,
        language=profile.language,
        avatar_id=avatar_id or profile.avatar,
        nickname=profile.nickname,
        tone=tone or profile.tone,
        pace=profile.pace,
        glossary=[GlossaryTerm(term=c.name, definition=c.definition) for c in cmap.concepts],
        links=links,
        segments=segments,
    )


__all__ = [
    "decide_depths",
    "format_missed",
    "format_subconcepts",
    "missed_questions",
    "plan_lesson",
    "target_seconds",
    "units",
]
