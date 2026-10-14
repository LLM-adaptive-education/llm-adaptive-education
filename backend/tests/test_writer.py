import pytest

from tutor.config import settings
from tutor.pipeline import mocks
from tutor.pipeline.planner import plan_lesson
from tutor.pipeline.writer import (
    format_brief,
    format_segment,
    relevant_chunks,
    to_segment,
    write_segment,
)
from tutor.pipeline.writer.models import ObjOut
from tutor.pipeline.writer.rules import spoken_leaks
from tutor.schemas import AssessmentResult, ConceptMap, LearnerProfile, SourceIndex


@pytest.fixture(autouse=True)
def no_keys(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "runs_dir", tmp_path)
    monkeypatch.setattr(settings, "openai_api_key", "")
    monkeypatch.setattr(settings, "gemini_api_key", "")


@pytest.fixture
def ctx(example):
    cmap = ConceptMap.model_validate(example("concept_map"))
    index = SourceIndex.model_validate(example("source_index"))
    profile = LearnerProfile.model_validate(example("learner_profile"))
    result = AssessmentResult(
        assessment_id="as_pre",
        learner_id="lr_demo",
        answers=[],
        concept_scores={"c_fotosentez": 1.0, "c_klorofil": 0.0, "c_denklem": 0.5},
        misconceptions={"c_klorofil": ["sogurma-yansitma-karisikligi"]},
    )
    plan = plan_lesson(lesson_id="ls_t", cmap=cmap, result=result, profile=profile)
    return cmap, index, plan


def segment_for(ctx, concept_id):
    cmap, index, plan = ctx
    planned = next(s for s in plan.segments if s.concept_id == concept_id)
    user = (
        format_segment(planned, cmap)
        + "\n\n"
        + "\n\n".join(f"[{c.id}]\n{c.text}" for c in relevant_chunks(planned, cmap, index))
    )
    return planned, mocks.segment("", user)


def test_prompt_parts_contain_plan(ctx):
    cmap, index, plan = ctx
    planned = next(s for s in plan.segments if s.concept_id == "c_klorofil")
    brief = format_brief(plan, cmap, planned)
    assert "YAZACAĞIN SEGMENT" in brief and "Terim sözlüğü" in brief and "Ece" in brief
    seg = format_segment(planned, cmap)
    assert "Derinlik: detailed" in seg and "sogurma-yansitma-karisikligi" in seg
    assert relevant_chunks(planned, cmap, index)[0].id == "ch_02"  # kavramın kendi parçası önce


def test_mock_output_converts_and_passes_rules(ctx):
    cmap, index, plan = ctx
    for planned in plan.segments:
        _, out = segment_for(ctx, planned.concept_id)
        seg = to_segment(out, planned, index)
        assert seg.segment_id == planned.segment_id and seg.depth == planned.depth
        assert all(sc.id.startswith(planned.segment_id) for sc in seg.scenes)


def test_rule_violations_are_reported(ctx):
    cmap, index, plan = ctx
    planned, out = segment_for(ctx, "c_klorofil")
    out.scenes[0].steps[0].spoken += " ek kelime" * 80
    with pytest.raises(ValueError, match="P28"):
        to_segment(out, planned, index)

    planned, out = segment_for(ctx, "c_klorofil")
    out.scenes = out.scenes[:1]
    with pytest.raises(ValueError, match="P22"):
        to_segment(out, planned, index)

    planned, out = segment_for(ctx, "c_klorofil")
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
    with pytest.raises(ValueError, match="P29"):
        to_segment(out, planned, index)

    planned, out = segment_for(ctx, "c_klorofil")
    out.scenes[0].steps[0].spoken = "Formül: x^{2} ve CO₂"
    with pytest.raises(ValueError, match="P40"):
        to_segment(out, planned, index)


def test_source_checks(ctx):
    cmap, index, plan = ctx
    planned, out = segment_for(ctx, "c_klorofil")
    out.chunk_ids = ["ch_999"]
    with pytest.raises(ValueError, match="bilinmeyen parça"):
        to_segment(out, planned, index)
    planned, out = segment_for(ctx, "c_klorofil")
    out.uses_external = True
    to_segment(out, planned, index)
    with pytest.raises(ValueError, match="P31"):
        to_segment(out, planned, index.model_copy(update={"strict_sources": True}))


def test_image_in_wrong_region_is_rejected(ctx):
    cmap, index, plan = ctx
    planned, out = segment_for(ctx, "c_klorofil")
    out.scenes[0].initial[1].region = "body"
    with pytest.raises(ValueError):
        to_segment(out, planned, index)


def test_spoken_leaks():
    assert spoken_leaks("x kare artı y") == []
    assert set(spoken_leaks(r"\frac{a}{b} → 6CO₂")) >= {"\\frac", "→", "₂"}


async def test_write_segment_without_keys_uses_mock(ctx):
    cmap, index, plan = ctx
    planned = plan.segments[1]
    seg = await write_segment(plan=plan, planned=planned, cmap=cmap, index=index)
    assert seg.concept_id == planned.concept_id
