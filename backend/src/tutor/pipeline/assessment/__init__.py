"""Test puanlama (kod). Kavram bazında doğru oranı ve seçilen yanılgılar."""

from collections import defaultdict

from tutor.schemas import Answer, Assessment, AssessmentResult


class AnswerError(ValueError):
    pass


def score(assessment: Assessment, learner_id: str, answers: list[Answer]) -> AssessmentResult:
    questions = {q.id: q for q in assessment.questions}
    seen = set()
    for a in answers:
        if a.question_id not in questions:
            raise AnswerError(f"bilinmeyen soru: {a.question_id}")
        if a.question_id in seen:
            raise AnswerError(f"aynı soru iki kez cevaplanmış: {a.question_id}")
        seen.add(a.question_id)
        q = questions[a.question_id]
        if a.option_index is not None and a.option_index >= len(q.options):
            raise AnswerError(f"soru {q.id}: geçersiz şık {a.option_index}")

    by_question = {a.question_id: a for a in answers}
    correct: dict[str, list[float]] = defaultdict(list)
    misconceptions: dict[str, list[str]] = defaultdict(list)
    for q in assessment.questions:  # cevaplanmayan soru yanlış sayılır
        a = by_question.get(q.id)
        chosen = q.options[a.option_index] if a and a.option_index is not None else None
        ok = chosen is not None and chosen.correct
        for cid in q.concept_ids:
            correct[cid].append(1.0 if ok else 0.0)
            if (
                chosen is not None
                and chosen.misconception
                and chosen.misconception not in misconceptions[cid]
            ):
                misconceptions[cid].append(chosen.misconception)
    return AssessmentResult(
        assessment_id=assessment.id,
        learner_id=learner_id,
        answers=answers,
        concept_scores={cid: round(sum(v) / len(v), 3) for cid, v in correct.items()},
        misconceptions=dict(misconceptions),
    )
