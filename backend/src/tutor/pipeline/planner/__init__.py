"""Planlayıcı (tamamen kod, LLM yok): ön test + sonucu + kavram haritası + profil → `LessonPlan`.

Dersin kısıtlarını üretir; anlatım tasarımı (slaytlar, örnekler, ilgi alanı temaları) ders
mimarının (Agent 2) işidir (Mimari kararlar 4). Uyguladığı kurallar (docs/pedagoji_kurallari.md):
- P10: segment sırası ön koşul sırasına uyar.
- P11: derinlik ön test sonucuna göre seçilir.
- P13: ön testte yanlış cevaplanan sorular ilgili kavramın segmentine yazılır.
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
    PlannedSegment,
)

KNOWN = 1.0
"""Bu orandan (ve üstünden) doğru cevaplanan kavram "biliniyor" sayılır."""

BASE_SECONDS = {"recap": 20, "standard": 45, "detailed": 90}
PACE_FACTOR = {"slow_detailed": 1.3, "medium": 1.0, "fast_summary": 0.7}


@dataclass(frozen=True)
class Decision:
    concept_id: str
    depth: str | None  # None: plana girmez


def decide_depths(
    cmap: ConceptMap, result: AssessmentResult, profile: LearnerProfile
) -> list[Decision]:
    """P11: her kavram için derinlik. Sıra kavram haritasının topolojik sırasıdır (P10)."""
    order = cmap.topological_order() or [c.id for c in cmap.concepts]
    score = {cid: result.concept_scores.get(cid, 0.0) for cid in order}
    known = {cid for cid in order if score[cid] >= KNOWN}
    # Bilinmeyen bir kavramın ön koşuluysa bilinen kavram da kısaca hatırlatılır.
    needed_as_prereq = {
        e.prerequisite_id
        for e in cmap.prerequisites
        if e.concept_id not in known and e.prerequisite_id in known
    }
    decisions = []
    for cid in order:
        if cid in known:
            keep = cid in needed_as_prereq or profile.learning_style == "from_basics"
            depth = "recap" if keep else None
        elif score[cid] > 0:
            depth = "standard"
        else:
            depth = "standard" if profile.learning_style == "key_points_only" else "detailed"
        decisions.append(Decision(cid, depth))
    if not any(d.depth for d in decisions):  # her şey biliniyor: kısa bir tekrar dersi
        decisions = [Decision(d.concept_id, "recap") for d in decisions]
    return decisions


def target_seconds(depth: str, profile: LearnerProfile) -> int:
    seconds = BASE_SECONDS[depth] * PACE_FACTOR[profile.pace]
    return int(min(600, max(10, round(seconds / 5) * 5)))


def missed_questions(
    pre_test: Assessment, result: AssessmentResult
) -> dict[str, list[MissedQuestion]]:
    """P13: kavram id → o kavramı ölçen ve yanlış cevaplanan (ya da boş bırakılan) sorular."""
    answers = {a.question_id: a.option_index for a in result.answers}
    missed: dict[str, list[MissedQuestion]] = {}
    for q in pre_test.questions:
        index = answers.get(q.id)
        chosen = q.options[index] if index is not None else None
        if chosen is not None and chosen.correct:
            continue
        correct = next((o.text for o in q.options if o.correct), "")
        item = MissedQuestion(stem=q.stem, chosen=chosen.text if chosen else None, correct=correct)
        for cid in q.concept_ids:
            missed.setdefault(cid, []).append(item)
    return missed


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
    avatar_id: str = "av_default",
) -> LessonPlan:
    texts = json.loads((PROMPTS_DIR / profile.language / "planner.json").read_text("utf-8"))
    concepts = {c.id: c for c in cmap.concepts}
    missed = missed_questions(pre_test, result)
    segments: list[PlannedSegment] = []
    for d in decide_depths(cmap, result, profile):
        if d.depth is None:
            continue
        c = concepts[d.concept_id]
        segments.append(
            PlannedSegment(
                segment_id=f"seg_{len(segments):02d}",
                concept_id=c.id,
                concept_name=c.name,
                order=len(segments),
                depth=d.depth,
                target_duration_sec=target_seconds(d.depth, profile),
                goal=texts["goal"][d.depth].format(name=c.name, definition=c.definition),
                missed_questions=missed.get(c.id, []),  # P13
            )
        )
    return LessonPlan(
        lesson_id=lesson_id,
        learner_id=profile.learner_id,
        topic=cmap.topic,
        language=profile.language,
        avatar_id=avatar_id,
        nickname=profile.nickname,
        tone=profile.tone,
        pace=profile.pace,
        glossary=[GlossaryTerm(term=c.name, definition=c.definition) for c in cmap.concepts],
        segments=segments,
    )


__all__ = ["decide_depths", "format_missed", "missed_questions", "plan_lesson", "target_seconds"]
