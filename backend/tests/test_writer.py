import pytest

from tutor.config import settings
from tutor.pipeline import mocks
from tutor.pipeline.planner import plan_lesson
from tutor.pipeline.storyboard import format_constraints, format_profile, to_storyboard
from tutor.pipeline.topic import concept_markdown
from tutor.pipeline.writer import format_brief, format_segment, to_segment, write_segment
from tutor.pipeline.writer.models import ObjOut
from tutor.pipeline.writer.rules import spoken_leaks
from tutor.schemas import AssessmentResult, ConceptMap, LearnerProfile, TopicKnowledge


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
        concept_scores={"c_fotosentez": 1.0, "c_klorofil": 0.0, "c_denklem": 0.5},
        misconceptions={"c_klorofil": ["sogurma-yansitma-karisikligi"]},
    )
    plan = plan_lesson(lesson_id="ls_t", cmap=cmap, result=result, profile=profile)
    user = format_profile(profile) + "\n\n" + format_constraints(plan, knowledge)
    board = to_storyboard(mocks.storyboard("", user), plan)
    return plan, board, knowledge


def segment_for(ctx, concept_id):
    plan, board, knowledge = ctx
    planned = next(s for s in plan.segments if s.concept_id == concept_id)
    board_seg = board.segment(planned.segment_id)
    user = format_segment(planned, board_seg, knowledge) + "\n\n"
    user += concept_markdown(knowledge, concept_id)
    return planned, board_seg, mocks.segment("", user)


def test_prompt_parts_contain_storyboard(ctx):
    plan, board, knowledge = ctx
    planned = next(s for s in plan.segments if s.concept_id == "c_klorofil")
    brief = format_brief(plan, board, knowledge, planned)
    assert "YAZACAĞIN SEGMENT" in brief and "Terim sözlüğü" in brief and "Ece" in brief
    assert "Kloroplast" in brief  # konu bilgisindeki terimler de sözlükte
    seg = format_segment(planned, board.segment(planned.segment_id), knowledge)
    assert "Derinlik: detailed" in seg and "sogurma-yansitma-karisikligi (Yaprağın" in seg
    assert "- Slayt 2 · tür: worked_example" in seg and "Görsel fikri:" in seg
    md = concept_markdown(knowledge, "c_klorofil")
    assert "## c_klorofil — Klorofil" in md and "c_denklem" not in md


def test_mock_output_converts_and_passes_rules(ctx):
    plan, board, knowledge = ctx
    for planned in plan.segments:
        _, board_seg, out = segment_for(ctx, planned.concept_id)
        seg = to_segment(out, planned, board_seg, knowledge)
        assert seg.segment_id == planned.segment_id and seg.depth == planned.depth
        assert all(sc.id.startswith(planned.segment_id) for sc in seg.scenes)
        assert [sc.kind for sc in seg.scenes] == [sl.kind for sl in board_seg.slides]


def test_rule_violations_are_reported(ctx):
    plan, board, knowledge = ctx
    planned, board_seg, out = segment_for(ctx, "c_klorofil")
    out.scenes[0].steps[0].spoken += " ek kelime" * 80
    with pytest.raises(ValueError, match="P28"):
        to_segment(out, planned, board_seg, knowledge)

    planned, board_seg, out = segment_for(ctx, "c_klorofil")
    out.scenes = out.scenes[:1]
    with pytest.raises(ValueError, match="P20(.|\n)*P22"):
        to_segment(out, planned, board_seg, knowledge)

    planned, board_seg, out = segment_for(ctx, "c_klorofil")
    extra = ObjOut(
        id="g2",
        type="image",
        region="visual",
        text=None,
        bullet=None,
        image_prompt="ikinci görsel",
        alt="g2",
    )
    out.scenes[1].initial.append(extra)
    with pytest.raises(ValueError):  # P29; worked_example'da görsel bölgesi de yok
        to_segment(out, planned, board_seg, knowledge)

    planned, board_seg, out = segment_for(ctx, "c_klorofil")
    out.scenes[0].steps[0].spoken = "Formül: x^{2} ve CO₂"
    with pytest.raises(ValueError, match="P40"):
        to_segment(out, planned, board_seg, knowledge)


def test_scene_kinds_must_follow_storyboard(ctx):
    plan, board, knowledge = ctx
    planned, board_seg, out = segment_for(ctx, "c_denklem")
    out.scenes[0].kind = "summary"
    with pytest.raises(ValueError, match="P20"):
        to_segment(out, planned, board_seg, knowledge)


def test_source_checks(ctx):
    plan, board, knowledge = ctx
    planned, board_seg, out = segment_for(ctx, "c_klorofil")
    assert out.chunk_ids == ["ch_02"]  # konu bilgisindeki kaynak etiketi
    out.chunk_ids = ["ch_999"]
    with pytest.raises(ValueError, match="kaynak etiketleri"):
        to_segment(out, planned, board_seg, knowledge)
    planned, board_seg, out = segment_for(ctx, "c_klorofil")
    out.uses_external = True
    to_segment(out, planned, board_seg, knowledge)
    strict = knowledge.model_copy(update={"strict_sources": True})
    with pytest.raises(ValueError, match="P31"):
        to_segment(out, planned, board_seg, strict)


def test_image_in_wrong_region_is_rejected(ctx):
    plan, board, knowledge = ctx
    planned, board_seg, out = segment_for(ctx, "c_klorofil")
    out.scenes[0].initial[1].region = "body"
    with pytest.raises(ValueError):
        to_segment(out, planned, board_seg, knowledge)


def test_spoken_leaks():
    assert spoken_leaks("x kare artı y") == []
    assert set(spoken_leaks(r"\frac{a}{b} → 6CO₂")) >= {"\\frac", "→", "₂"}


async def test_write_segment_without_keys_uses_mock(ctx):
    plan, board, knowledge = ctx
    planned = plan.segments[1]
    seg = await write_segment(plan=plan, board=board, planned=planned, knowledge=knowledge)
    assert seg.concept_id == planned.concept_id
