"""Üretimde kullanılan iki sahte öğrenci (KT2'dekilerle aynı) ve ön test cevapları.

- a: lise, futbol, yavaş ve temelden; ön testte her soruda yanlış şık seçer.
- b: üniversite, müzik, hızlı ve özet; ön testte yalnızca son ana kavramı ölçen soruları yanlış
  yapar.
Cevaplar konu paketinden kodla üretilir; aynı konu paketi aynı planı verir."""

from tutor.schemas import Answer, Assessment, ConceptMap, LearnerProfile

PROFILES: dict[str, LearnerProfile] = {
    "a": LearnerProfile(
        learner_id="lr_eval_a",
        nickname="Deniz",
        language="tr",
        age_range="13-17",
        education="high_school",
        hobbies=["futbol"],
        favorite_interests="Futbol oynuyorum, Galatasaray maçlarını kaçırmam.",
        learning_preference="step_by_step",
        tone="friendly_humorous",
        pace="slow_detailed",
        learning_style="from_basics",
    ),
    "b": LearnerProfile(
        learner_id="lr_eval_b",
        nickname="Selin",
        language="tr",
        age_range="18-22",
        education="bachelor",
        field="mühendislik",
        hobbies=["müzik"],
        favorite_interests="Gitar çalıyorum, ses kaydı ve miksaj yapıyorum.",
        learning_preference="big_picture",
        tone="formal",
        pace="fast_summary",
        learning_style="key_points_only",
    ),
}


def answers_for(key: str, pre: Assessment, cmap: ConceptMap) -> list[Answer]:
    last = cmap.main_order()[-1]
    weak = {last, *(c.id for c in cmap.children(last))}  # b'nin bilmediği ana kavram
    answers = []
    for q in pre.questions:
        correct = next(i for i, o in enumerate(q.options) if o.correct)
        wrong = next(i for i, o in enumerate(q.options) if not o.correct)
        right = key == "b" and not set(q.concept_ids) & weak
        answers.append(
            Answer(question_id=q.id, option_index=correct if right else wrong, response_ms=5000)
        )
    return answers
