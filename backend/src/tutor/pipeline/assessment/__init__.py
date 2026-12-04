"""Test puanlama (kod): sabit test + çıkarım (karar, 12 Kasım; P44, 4 Aralık'ta değişti).

1. Doğrudan ölçüm: her kavram için, onu ölçen soruların doğru oranı.
2. Çıkarım: doğrudan ölçülmeyen kavram için
   - onu gerektiren bir kavram (ön koşulu olduğu kavram ya da ana kavramı) tamamen doğruysa → 1,
   - değilse, gerektirdiği bir kavram (ön koşulu ya da alt kavramı) tamamen yanlışsa → 0,5
     (zayıf olabilir: `standard` anlatılır; çıkarımla 0 verilmez, `detailed` yalnızca doğrudan
     yanlış cevaplanan kavrama),
   - hiçbiri yoksa kavram ölçülmemiş kalır (puanı yok).
3. Ana kavram: alt kavramlarının ve varsa kendi doğrudan ölçümünün ortalaması."""

from collections import defaultdict

from tutor.schemas import Answer, Assessment, AssessmentResult, ConceptMap

INFERRED_WEAK = 0.5  # çıkarımla "bilinmiyor olabilir" (P44)


class AnswerError(ValueError):
    pass


def score(
    assessment: Assessment, learner_id: str, answers: list[Answer], cmap: ConceptMap
) -> AssessmentResult:
    _check(assessment, answers)
    direct = direct_scores(assessment, answers)
    scores, inferred = infer_scores(cmap, direct)
    return AssessmentResult(
        assessment_id=assessment.id,
        learner_id=learner_id,
        answers=answers,
        concept_scores=scores,
        inferred=inferred,
    )


def _check(assessment: Assessment, answers: list[Answer]) -> None:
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


def direct_scores(assessment: Assessment, answers: list[Answer]) -> dict[str, float]:
    """Kavram id → onu ölçen soruların doğru oranı. Cevaplanmayan soru yanlış sayılır."""
    by_question = {a.question_id: a for a in answers}
    correct: dict[str, list[float]] = defaultdict(list)
    for q in assessment.questions:
        a = by_question.get(q.id)
        chosen = q.options[a.option_index] if a and a.option_index is not None else None
        ok = chosen is not None and chosen.correct
        for cid in q.concept_ids:
            correct[cid].append(1.0 if ok else 0.0)
    return {cid: round(sum(v) / len(v), 3) for cid, v in correct.items()}


def infer_scores(cmap: ConceptMap, direct: dict[str, float]) -> tuple[dict[str, float], list[str]]:
    """P44: doğrudan ölçümleri harita üzerinde yayar. (puanlar, çıkarımla bulunanlar) döner."""
    known_ids = {c.id for c in cmap.concepts}
    direct = {cid: v for cid, v in direct.items() if cid in known_ids}
    requires = {c.id: cmap.requires(c.id) for c in cmap.concepts}
    mastered = {cid for cid, v in direct.items() if v >= 1.0}
    failed = {cid for cid, v in direct.items() if v <= 0.0}

    scores: dict[str, float] = {}
    inferred: list[str] = []
    for c in cmap.concepts:
        if c.id in direct:
            scores[c.id] = direct[c.id]
        elif any(c.id in requires[d] for d in mastered):  # onu gerektiren bir kavram biliniyor
            scores[c.id] = 1.0
            inferred.append(c.id)
        elif requires[c.id] & failed:  # gerektirdiği bir kavram bilinmiyor: zayıf olabilir
            scores[c.id] = INFERRED_WEAK
            inferred.append(c.id)

    for main in cmap.main_concepts():  # ana kavram: alt kavramların (ve kendi ölçümünün) ortalaması
        kids = [scores[k.id] for k in cmap.children(main.id) if k.id in scores]
        if not kids:
            continue
        values = kids + ([direct[main.id]] if main.id in direct else [])
        scores[main.id] = round(sum(values) / len(values), 3)
        if main.id in inferred:
            inferred.remove(main.id)
    return scores, inferred


__all__ = ["AnswerError", "direct_scores", "infer_scores", "score"]
