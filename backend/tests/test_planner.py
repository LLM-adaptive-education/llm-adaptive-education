import pytest

from tutor.pipeline.assessment import score
from tutor.pipeline.planner import (
    decide_depths,
    format_missed,
    format_subconcepts,
    plan_lesson,
    target_seconds,
    units,
)
from tutor.schemas import Answer, Assessment, AssessmentResult, ConceptMap, LearnerProfile


@pytest.fixture
def cmap(example):
    return ConceptMap.model_validate(example("concept_map"))


@pytest.fixture
def profile(example):
    return LearnerProfile.model_validate(example("learner_profile"))


@pytest.fixture
def pre_test(example):
    return Assessment.model_validate(example("assessment_pre"))


def result(scores: dict, answers: list[Answer] | None = None) -> AssessmentResult:
    return AssessmentResult(
        assessment_id="as_pre",
        learner_id="lr_demo",
        answers=answers or [],
        concept_scores=scores,
    )


def depths(cmap, res, profile):
    return {d.concept_id: d.depth for d in decide_depths(cmap, res, profile)}


SUBS = [
    "c_girdiler",
    "c_urunler",
    "c_isik_sogurma",
    "c_yesil_gorunme",
    "c_denklem_taraflar",
    "c_katsayilar",
]


def test_units_follow_main_and_sub_order(cmap):
    # P10: ana kavramlar ve segment içindeki alt kavramlar ön koşul sırasında
    assert [u for _, u in units(cmap)] == SUBS
    assert [m for m, _ in units(cmap)][::2] == ["c_fotosentez", "c_klorofil", "c_denklem"]


def test_depth_follows_subconcept_scores(cmap, profile):
    # bilinen girdiler/ürünler, anlatılacak kavramların ön koşulu → kısa hatırlatma;
    # ölçülmemiş katsayılar → standart
    res = result(
        {
            "c_girdiler": 1.0,
            "c_urunler": 1.0,
            "c_isik_sogurma": 0.0,
            "c_yesil_gorunme": 0.0,
            "c_denklem_taraflar": 0.5,
        }
    )
    assert depths(cmap, res, profile) == {
        "c_girdiler": "recap",
        "c_urunler": "recap",
        "c_isik_sogurma": "detailed",
        "c_yesil_gorunme": "detailed",
        "c_denklem_taraflar": "standard",
        "c_katsayilar": "standard",
    }


def known_except_katsayilar():
    return result({**dict.fromkeys(SUBS, 1.0), "c_katsayilar": 0.0})


def test_known_main_concept_not_needed_is_skipped(cmap, pre_test, profile):
    d = depths(cmap, known_except_katsayilar(), profile)
    assert d["c_denklem_taraflar"] == "recap" and d["c_katsayilar"] == "detailed"
    assert d["c_girdiler"] is None and d["c_yesil_gorunme"] is None
    plan = plan_lesson(
        lesson_id="ls_x",
        cmap=cmap,
        pre_test=pre_test,
        result=known_except_katsayilar(),
        profile=profile,
    )
    (seg,) = plan.segments  # bilinen ana kavramlar plana girmez
    assert seg.concept_id == "c_denklem" and seg.depth == "detailed"
    assert [(s.concept_id, s.depth) for s in seg.subconcepts] == [
        ("c_denklem_taraflar", "recap"),
        ("c_katsayilar", "detailed"),
    ]
    assert seg.target_duration_sec == target_seconds(["recap", "detailed"], profile) == 55


def test_learning_style_changes_depth(cmap, profile):
    basics = profile.model_copy(update={"learning_style": "from_basics"})
    assert depths(cmap, known_except_katsayilar(), basics)["c_yesil_gorunme"] == "recap"
    key_points = profile.model_copy(update={"learning_style": "key_points_only"})
    assert depths(cmap, known_except_katsayilar(), key_points)["c_katsayilar"] == "standard"


def correct_answers(pre_test):
    return [
        Answer(
            question_id=q.id,
            option_index=next(i for i, o in enumerate(q.options) if o.correct),
            response_ms=1000,
        )
        for q in pre_test.questions
    ]


def test_everything_known_gives_recap_lesson(cmap, pre_test, profile):
    res = score(pre_test, "lr_demo", correct_answers(pre_test), cmap)
    plan = plan_lesson(lesson_id="ls_x", cmap=cmap, pre_test=pre_test, result=res, profile=profile)
    assert [s.depth for s in plan.segments] == ["recap"] * 3
    assert all(not s.missed_questions for s in plan.segments)


def test_plan_order_and_missed_questions(cmap, pre_test, profile):
    # q_pre_01 (girdiler) yanlış, q_pre_02 (yeşil görünme) yanlış şık, q_pre_03 ve 04 boş
    answers = [
        Answer(question_id="q_pre_01", option_index=1, response_ms=1000),
        Answer(question_id="q_pre_02", option_index=1, response_ms=1000),
    ]
    res = score(pre_test, "lr_demo", answers, cmap)
    plan = plan_lesson(lesson_id="ls_x", cmap=cmap, pre_test=pre_test, result=res, profile=profile)
    assert [s.concept_id for s in plan.segments] == ["c_fotosentez", "c_klorofil", "c_denklem"]
    klorofil = plan.segments[1]
    (missed,) = klorofil.missed_questions  # P13: alt kavramın sorusu ana kavramın segmentinde
    assert missed.stem == "Yapraklar neden yeşil görünür?"
    assert missed.chosen == "Klorofil yeşil ışığı soğurduğu için"
    assert missed.correct == "Klorofil yeşil ışığı yansıttığı için"
    # soğurma ölçülmedi ama ön koşulu (girdiler) yanlış → zayıf olabilir (P44, 0,5) → standart;
    # detaylı yalnızca doğrudan yanlış cevaplanan alt kavram
    assert [(s.name, s.depth) for s in klorofil.subconcepts] == [
        ("Işığın soğurulması", "standard"),
        ("Yaprakların yeşil görünmesi", "detailed"),
    ]
    assert len(plan.segments[0].missed_questions) == 2  # girdiler + ürünler
    denklem = plan.segments[2]
    assert denklem.missed_questions[0].chosen is None
    assert "boş bıraktı" in format_missed(denklem.missed_questions)[1]
    assert "Klorofil" in klorofil.goal and klorofil.depth == "detailed"
    assert plan.nickname == "Ece" and len(plan.glossary) == len(cmap.concepts)
    assert {k.kind for k in plan.links} == {"confused_with", "related"}
    assert "Anlatılacak alt kavramlar" in format_subconcepts(klorofil)[0]


def test_pace_scales_duration(profile):
    slow = profile.model_copy(update={"pace": "slow_detailed"})
    fast = profile.model_copy(update={"pace": "fast_summary"})
    two = ["detailed", "standard"]
    assert target_seconds(two, slow) > target_seconds(two, profile) > target_seconds(two, fast)
    assert target_seconds(["recap"], fast) >= 10


def test_two_profiles_get_different_lessons(cmap, pre_test, profile):
    """KT2: aynı konudan farklı profil ve ön test sonucu → farklı ders; aynı kavramın segment
    uzunluğu farklı."""
    slow = profile.model_copy(
        update={"learner_id": "lr_a", "pace": "slow_detailed", "learning_style": "from_basics"}
    )
    fast = profile.model_copy(
        update={"learner_id": "lr_b", "pace": "fast_summary", "learning_style": "key_points_only"}
    )
    weak = result(dict.fromkeys(SUBS, 0.0))
    strong = result({**dict.fromkeys(SUBS, 1.0), "c_katsayilar": 0.5})
    a = plan_lesson(lesson_id="ls_a", cmap=cmap, pre_test=pre_test, result=weak, profile=slow)
    b = plan_lesson(lesson_id="ls_b", cmap=cmap, pre_test=pre_test, result=strong, profile=fast)
    seconds_a = {s.concept_id: s.target_duration_sec for s in a.segments}
    seconds_b = {s.concept_id: s.target_duration_sec for s in b.segments}
    assert seconds_a != seconds_b
    assert seconds_a["c_denklem"] > seconds_b["c_denklem"]
    assert len(a.segments) > len(b.segments)  # bilinen ve gerekmeyen kavram atlanır


def test_tone_override_keeps_profile(cmap, pre_test, profile):
    res = score(pre_test, "lr_demo", correct_answers(pre_test), cmap)
    other = "formal" if profile.tone != "formal" else "friendly_humorous"
    plan = plan_lesson(
        lesson_id="ls_x", cmap=cmap, pre_test=pre_test, result=res, profile=profile, tone=other
    )
    assert plan.tone == other
    default = plan_lesson(
        lesson_id="ls_y", cmap=cmap, pre_test=pre_test, result=res, profile=profile
    )
    assert default.tone == profile.tone
