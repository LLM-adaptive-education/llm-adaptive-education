import pytest

from tutor.config import settings
from tutor.pipeline import mocks
from tutor.pipeline.llm_step import collect_warnings
from tutor.pipeline.planner import plan_lesson
from tutor.pipeline.storyboard import (
    build_storyboard,
    format_constraints,
    format_profile,
    to_storyboard,
)
from tutor.pipeline.storyboard.rules import check_storyboard
from tutor.schemas import (
    Answer,
    Assessment,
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
    pre_test = Assessment.model_validate(example("assessment_pre"))
    result = AssessmentResult(
        assessment_id="as_pre",
        learner_id="lr_demo",
        answers=[Answer(question_id="q_pre_02", option_index=1, response_ms=1000)],
        concept_scores={"c_fotosentez": 0.0, "c_klorofil": 0.0, "c_denklem": 0.0},
    )
    plan = plan_lesson(
        lesson_id="ls_t", cmap=cmap, pre_test=pre_test, result=result, profile=profile
    )
    return plan, knowledge, profile


def mock_out(plan, knowledge, profile):
    user = format_profile(profile) + "\n\n" + format_constraints(plan)
    return mocks.storyboard("", user)


def test_prompt_parts(ctx):
    plan, knowledge, profile = ctx
    constraints = format_constraints(plan)
    assert "- seg_01 | Klorofil | derinlik: detailed | hedef süre: 90 sn" in constraints
    missed = "Soru: Yapraklar neden yeşil görünür? | Seçtiği: Klorofil yeşil ışığı soğurduğu için"
    assert missed in constraints  # P13
    assert "İlgi alanları: spor, müzik" in format_profile(profile)


def test_mock_output_follows_constraints(ctx):
    plan, knowledge, profile = ctx
    board = to_storyboard(mock_out(plan, knowledge, profile), plan)
    assert [s.segment_id for s in board.segments] == [s.segment_id for s in plan.segments]
    assert [s.concept_id for s in board.segments] == [s.concept_id for s in plan.segments]
    themes = [s.interest_theme for s in board.segments]
    assert themes == ["spor", "müzik", "spor"]  # P12: art arda aynı tema yok


def test_constraint_violations_are_warnings(ctx):
    plan, knowledge, profile = ctx

    def warnings_for(change):
        out = mock_out(plan, knowledge, profile)
        change(out)
        with collect_warnings() as found:
            board = to_storyboard(out, plan)
        assert [s.segment_id for s in board.segments] == [s.segment_id for s in plan.segments]
        return " ".join(found)

    assert "P15" in warnings_for(lambda o: o.segments.reverse())
    assert "P16" in warnings_for(lambda o: setattr(o.segments[0].slides[0], "est_seconds", 300))

    def no_worked_example(o):
        for slide in o.segments[0].slides:
            slide.kind = "concept"

    assert "P17" in warnings_for(no_worked_example)
    assert "P29" in warnings_for(lambda o: setattr(o.segments[0].slides[1], "visual_idea", "x"))
    assert "P12" in warnings_for(lambda o: setattr(o.segments[1], "interest_theme", " Spor "))


def test_missing_segment_gets_fallback(ctx):
    plan, knowledge, profile = ctx
    out = mock_out(plan, knowledge, profile)
    out.segments = out.segments[:-1]
    with collect_warnings() as found:
        board = to_storyboard(out, plan)
    last = board.segments[-1]
    assert last.segment_id == plan.segments[-1].segment_id and len(last.slides) == 1
    assert any("basit senaryo" in w for w in found)


def test_example_storyboard_matches_example_plan(example):
    plan = LessonPlan.model_validate(example("lesson_plan"))
    board = LessonStoryboard.model_validate(example("lesson_storyboard"))
    assert check_storyboard(board, plan) == []


async def test_build_storyboard_without_keys_uses_mock(ctx):
    plan, knowledge, profile = ctx
    board = await build_storyboard(plan=plan, knowledge=knowledge, profile=profile)
    assert len(board.segments) == len(plan.segments)
