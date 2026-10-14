import pytest

from tutor.pipeline.planner import decide_depths, plan_lesson, target_seconds
from tutor.schemas import AssessmentResult, ConceptMap, LearnerProfile


@pytest.fixture
def cmap(example):
    return ConceptMap.model_validate(example("concept_map"))


@pytest.fixture
def profile(example):
    return LearnerProfile.model_validate(example("learner_profile"))


def result(scores: dict, misconceptions: dict | None = None) -> AssessmentResult:
    return AssessmentResult(
        assessment_id="as_pre",
        learner_id="lr_demo",
        answers=[],
        concept_scores=scores,
        misconceptions=misconceptions or {},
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


def test_everything_known_gives_recap_lesson(cmap, profile):
    res = result({c.id: 1.0 for c in cmap.concepts})
    plan = plan_lesson(lesson_id="ls_x", cmap=cmap, result=res, profile=profile)
    assert [s.depth for s in plan.segments] == ["recap"] * 3


def test_plan_order_themes_and_misconceptions(cmap, profile):
    res = result(
        {"c_fotosentez": 0.0, "c_klorofil": 0.0, "c_denklem": 0.0},
        {"c_klorofil": ["sogurma-yansitma-karisikligi"]},
    )
    plan = plan_lesson(lesson_id="ls_x", cmap=cmap, result=res, profile=profile)
    ids = [s.concept_id for s in plan.segments]
    assert ids.index("c_fotosentez") < ids.index("c_klorofil")  # P10
    themes = [s.interest_theme for s in plan.segments]
    assert themes == ["spor", "müzik", "spor"]  # P12: art arda aynı tema yok
    klorofil = next(s for s in plan.segments if s.concept_id == "c_klorofil")
    assert klorofil.target_misconceptions == ["sogurma-yansitma-karisikligi"]  # P13
    assert "Klorofil" in klorofil.goal and klorofil.depth == "detailed"
    assert plan.nickname == "Ece" and len(plan.glossary) == 3


def test_pace_scales_duration(profile):
    slow = profile.model_copy(update={"pace": "slow_detailed"})
    fast = profile.model_copy(update={"pace": "fast_summary"})
    assert target_seconds("detailed", slow) > target_seconds("detailed", profile)
    assert target_seconds("detailed", fast) < target_seconds("detailed", profile)
    assert target_seconds("recap", fast) >= 10
