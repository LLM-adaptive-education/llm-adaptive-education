import pytest

from tutor.pipeline.planner import decide_depths, format_missed, plan_lesson, target_seconds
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


def test_depth_follows_pre_test(cmap, profile):
    # fotosentez biliniyor ve bilinmeyenlerin ön koşulu → kısa hatırlatma
    res = result({"c_fotosentez": 1.0, "c_klorofil": 0.0, "c_denklem": 0.5})
    assert depths(cmap, res, profile) == {
        "c_fotosentez": "recap",
        "c_klorofil": "detailed",
        "c_denklem": "standard",
    }


def test_known_concept_not_needed_is_skipped(cmap, profile):
    res = result({"c_fotosentez": 1.0, "c_klorofil": 1.0, "c_denklem": 0.0})
    d = depths(cmap, res, profile)
    assert d["c_klorofil"] is None and d["c_fotosentez"] == "recap"


def test_learning_style_changes_depth(cmap, profile):
    res = result({"c_fotosentez": 1.0, "c_klorofil": 1.0, "c_denklem": 0.0})
    basics = profile.model_copy(update={"learning_style": "from_basics"})
    assert depths(cmap, res, basics)["c_klorofil"] == "recap"
    key_points = profile.model_copy(update={"learning_style": "key_points_only"})
    assert depths(cmap, res, key_points)["c_denklem"] == "standard"


def test_everything_known_gives_recap_lesson(cmap, pre_test, profile):
    answers = [
        Answer(
            question_id=q.id,
            option_index=next(i for i, o in enumerate(q.options) if o.correct),
            response_ms=1000,
        )
        for q in pre_test.questions
    ]
    res = result({c.id: 1.0 for c in cmap.concepts}, answers)
    plan = plan_lesson(lesson_id="ls_x", cmap=cmap, pre_test=pre_test, result=res, profile=profile)
    assert [s.depth for s in plan.segments] == ["recap"] * 3
    assert all(not s.missed_questions for s in plan.segments)


def test_plan_order_and_missed_questions(cmap, pre_test, profile):
    # q_pre_01 (fotosentez) yanlış, q_pre_02 (klorofil) yanlış şık, q_pre_03 (denklem) boş
    answers = [
        Answer(question_id="q_pre_01", option_index=1, response_ms=1000),
        Answer(question_id="q_pre_02", option_index=1, response_ms=1000),
    ]
    res = result({"c_fotosentez": 0.0, "c_klorofil": 0.0, "c_denklem": 0.0}, answers)
    plan = plan_lesson(lesson_id="ls_x", cmap=cmap, pre_test=pre_test, result=res, profile=profile)
    ids = [s.concept_id for s in plan.segments]
    assert ids.index("c_fotosentez") < ids.index("c_klorofil")  # P10
    klorofil = next(s for s in plan.segments if s.concept_id == "c_klorofil")
    (missed,) = klorofil.missed_questions  # P13
    assert missed.stem == "Yapraklar neden yeşil görünür?"
    assert missed.chosen == "Klorofil yeşil ışığı soğurduğu için"
    assert missed.correct == "Klorofil yeşil ışığı yansıttığı için"
    denklem = next(s for s in plan.segments if s.concept_id == "c_denklem")
    assert denklem.missed_questions[0].chosen is None
    assert "boş bıraktı" in format_missed(denklem.missed_questions)[1]
    assert "Klorofil" in klorofil.goal and klorofil.depth == "detailed"
    assert plan.nickname == "Ece" and len(plan.glossary) == 3


def test_pace_scales_duration(profile):
    slow = profile.model_copy(update={"pace": "slow_detailed"})
    fast = profile.model_copy(update={"pace": "fast_summary"})
    assert target_seconds("detailed", slow) > target_seconds("detailed", profile)
    assert target_seconds("detailed", fast) < target_seconds("detailed", profile)
    assert target_seconds("recap", fast) >= 10


def test_two_profiles_get_different_lessons(cmap, pre_test, profile):
    """KT2: aynı konudan farklı profil ve ön test sonucu → farklı ders; aynı kavramın segment
    uzunluğu farklı."""
    slow = profile.model_copy(
        update={"learner_id": "lr_a", "pace": "slow_detailed", "learning_style": "from_basics"}
    )
    fast = profile.model_copy(
        update={"learner_id": "lr_b", "pace": "fast_summary", "learning_style": "key_points_only"}
    )
    weak = result({"c_fotosentez": 0.0, "c_klorofil": 0.0, "c_denklem": 0.0})
    strong = result({"c_fotosentez": 1.0, "c_klorofil": 1.0, "c_denklem": 0.5})
    a = plan_lesson(lesson_id="ls_a", cmap=cmap, pre_test=pre_test, result=weak, profile=slow)
    b = plan_lesson(lesson_id="ls_b", cmap=cmap, pre_test=pre_test, result=strong, profile=fast)
    seconds_a = {s.concept_id: s.target_duration_sec for s in a.segments}
    seconds_b = {s.concept_id: s.target_duration_sec for s in b.segments}
    assert seconds_a != seconds_b
    assert seconds_a["c_denklem"] > seconds_b["c_denklem"]
    assert len(a.segments) > len(b.segments)  # bilinen ve gerekmeyen kavram atlanır
