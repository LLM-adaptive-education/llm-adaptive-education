import pytest

from tutor.config import settings
from tutor.pipeline import mocks
from tutor.pipeline.planner import plan_lesson
from tutor.pipeline.storyboard import (
    build_storyboard,
    format_constraints,
    format_profile,
    to_storyboard,
)
from tutor.pipeline.storyboard.rules import check_storyboard
from tutor.schemas import (
    AssessmentResult,
    ConceptMap,
    LearnerProfile,
    LessonPlan,
    LessonStoryboard,
    TopicKnowledge,
)


@pytest.fixture(autouse=True)
def no_keys(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "runs_dir", tmp_path)
    monkeypatch.setattr(settings, "openai_api_key", "")
    monkeypatch.setattr(settings, "gemini_api_key", "")


@pytest.fixture
def ctx(example):
    cmap = ConceptMap.model_validate(example("concept_map"))
    knowledge = TopicKnowledge.model_validate(example("topic_knowledge"))
    profile = LearnerProfile.model_validate(example("learner_profile"))
    result = AssessmentResult(
        assessment_id="as_pre",
        learner_id="lr_demo",
        answers=[],
        concept_scores={"c_fotosentez": 0.0, "c_klorofil": 0.0, "c_denklem": 0.0},
        misconceptions={"c_klorofil": ["sogurma-yansitma-karisikligi"]},
    )
    plan = plan_lesson(lesson_id="ls_t", cmap=cmap, result=result, profile=profile)
    return plan, knowledge, profile


def mock_out(plan, knowledge, profile):
    user = format_profile(profile) + "\n\n" + format_constraints(plan, knowledge)
    return mocks.storyboard("", user)


def test_prompt_parts(ctx):
    plan, knowledge, profile = ctx
    constraints = format_constraints(plan, knowledge)
    assert "- seg_01 | Klorofil | derinlik: detailed | hedef süre: 90 sn" in constraints
    assert "sogurma-yansitma-karisikligi (Yaprağın yeşil ışığı" in constraints
    assert "İlgi alanları: spor, müzik" in format_profile(profile)


def test_mock_output_follows_constraints(ctx):
    plan, knowledge, profile = ctx
    board = to_storyboard(mock_out(plan, knowledge, profile), plan)
    assert [s.segment_id for s in board.segments] == [s.segment_id for s in plan.segments]
    assert [s.concept_id for s in board.segments] == [s.concept_id for s in plan.segments]
    themes = [s.interest_theme for s in board.segments]
    assert themes == ["spor", "müzik", "spor"]  # P12: art arda aynı tema yok


def test_constraint_violations_are_reported(ctx):
    plan, knowledge, profile = ctx

    out = mock_out(plan, knowledge, profile)
    out.segments = out.segments[::-1]
    with pytest.raises(ValueError, match="P15"):
        to_storyboard(out, plan)

    out = mock_out(plan, knowledge, profile)
    out.segments[0].slides[0].est_seconds = 300
    with pytest.raises(ValueError, match="P16"):
        to_storyboard(out, plan)

    out = mock_out(plan, knowledge, profile)
    for slide in out.segments[0].slides:
        slide.kind = "concept"
    with pytest.raises(ValueError, match="P17"):
        to_storyboard(out, plan)

    out = mock_out(plan, knowledge, profile)
    out.segments[0].slides[1].visual_idea = "ikinci görsel"
    with pytest.raises(ValueError, match="P29"):
        to_storyboard(out, plan)

    out = mock_out(plan, knowledge, profile)
    out.segments[1].interest_theme = " Spor "
    with pytest.raises(ValueError, match="P12"):
        to_storyboard(out, plan)


def test_example_storyboard_matches_example_plan(example):
    plan = LessonPlan.model_validate(example("lesson_plan"))
    board = LessonStoryboard.model_validate(example("lesson_storyboard"))
    assert check_storyboard(board, plan) == []


async def test_build_storyboard_without_keys_uses_mock(ctx):
    plan, knowledge, profile = ctx
    board = await build_storyboard(plan=plan, knowledge=knowledge, profile=profile)
    assert len(board.segments) == len(plan.segments)
