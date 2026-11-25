import pytest

from tutor.config import settings
from tutor.pipeline import mocks
from tutor.pipeline.llm_step import collect_warnings
from tutor.pipeline.planner import plan_lesson
from tutor.pipeline.storyboard import format_constraints, format_profile, to_storyboard
from tutor.pipeline.topic import render_markdown
from tutor.pipeline.writer import format_brief, format_segment, to_segment, write_segment
from tutor.pipeline.writer.models import ObjOut
from tutor.pipeline.writer.rules import spoken_leaks
from tutor.schemas import (
    Answer,
    Assessment,
    AssessmentResult,
    ConceptMap,
    LearnerProfile,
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
        concept_scores={  # fotosentez biliniyor, klorofil bilinmiyor, denklem yarım
            "c_girdiler": 1.0,
            "c_urunler": 1.0,
            "c_isik_sogurma": 0.0,
            "c_yesil_gorunme": 0.0,
            "c_denklem_taraflar": 0.5,
            "c_katsayilar": 0.5,
        },
    )
    plan = plan_lesson(
        lesson_id="ls_t", cmap=cmap, pre_test=pre_test, result=result, profile=profile
    )
    user = format_profile(profile) + "\n\n" + format_constraints(plan)
    board = to_storyboard(mocks.storyboard("", user), plan)
    return plan, board, knowledge, cmap


def refs(ctx, concept_id):
    cmap = ctx[3]
    return next(c for c in cmap.concepts if c.id == concept_id).source_refs


def segment_for(ctx, concept_id):
    plan, board, knowledge, _ = ctx
    planned = next(s for s in plan.segments if s.concept_id == concept_id)
    board_seg = board.segment(planned.segment_id)
    user = format_segment(planned, board_seg) + "\n\n" + render_markdown(knowledge)
    return planned, board_seg, mocks.segment("", user)


def test_prompt_parts_contain_storyboard(ctx):
    plan, board, knowledge, _ = ctx
    planned = next(s for s in plan.segments if s.concept_id == "c_klorofil")
    brief = format_brief(plan, board, planned)
    assert "YAZACAĞIN SEGMENT" in brief and "Terim sözlüğü" in brief and "Ece" in brief
    assert f"Dersteki yeri: {planned.order + 1}/" in brief and "selamlama yapma" in brief
    assert "selamlayarak aç" in format_brief(plan, board, plan.segments[0])
    seg = format_segment(planned, board.segment(planned.segment_id))
    missed = "Soru: Yapraklar neden yeşil görünür? | Seçtiği: Klorofil yeşil ışığı soğurduğu için"
    assert "Derinlik: detailed" in seg and missed in seg
    assert "Ana kavram: Klorofil" in seg and "Klorofil: " in brief
    assert "Yaprakların yeşil görünmesi [detailed]" in seg  # alt kavramlar
    assert "- Slayt 2 · tür: worked_example" in seg and "Görsel fikri:" in seg


def test_mock_output_converts_and_passes_rules(ctx):
    plan, board, knowledge, _ = ctx
    for planned in plan.segments:
        _, board_seg, out = segment_for(ctx, planned.concept_id)
        seg = to_segment(out, planned, board_seg, refs(ctx, planned.concept_id))
        assert seg.segment_id == planned.segment_id and seg.depth == planned.depth
        assert all(sc.id.startswith(planned.segment_id) for sc in seg.scenes)
        assert [sc.kind for sc in seg.scenes] == [sl.kind for sl in board_seg.slides]


def convert(ctx, planned, board_seg, out):
    with collect_warnings() as found:
        seg = to_segment(out, planned, board_seg, refs(ctx, planned.concept_id))
    return seg, " ".join(found)


def test_rule_violations_are_warnings(ctx):
    planned, board_seg, out = segment_for(ctx, "c_klorofil")
    out.scenes[0].steps[0].spoken += " ek kelime" * 80
    assert "P28" in convert(ctx, planned, board_seg, out)[1]

    planned, board_seg, out = segment_for(ctx, "c_klorofil")
    out.scenes = out.scenes[:1]
    warnings = convert(ctx, planned, board_seg, out)[1]
    assert "P20" in warnings and "P22" in warnings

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
    assert "P29" in convert(ctx, planned, board_seg, out)[1]

    planned, board_seg, out = segment_for(ctx, "c_klorofil")
    out.scenes[0].steps[0].spoken = "Formül: x^{2} ve CO₂"
    assert "P40" in convert(ctx, planned, board_seg, out)[1]

    planned, board_seg, out = segment_for(ctx, "c_denklem")
    out.scenes[0].kind = "summary"
    assert "P20" in convert(ctx, planned, board_seg, out)[1]


def test_structural_errors_are_repaired(ctx):
    planned, board_seg, out = segment_for(ctx, "c_klorofil")
    first = out.scenes[0]
    first.initial[1].region = "body"  # görsel yanlış bölgede
    first.initial.append(first.initial[0].model_copy())  # tekrar eden id
    first.initial.append(first.initial[0].model_copy(update={"text": "x" * 300}))  # uzun yazı
    first.steps[0].action, first.steps[0].target = "highlight", "yok"  # tanımsız hedef
    seg, warnings = convert(ctx, planned, board_seg, out)
    scene = seg.scenes[0]
    assert scene.initial[1].region == "visual"
    assert len({o.id for o in scene.initial}) == len(scene.initial)
    assert len(scene.initial[-1].text) <= 200 and "P21" in warnings
    assert scene.steps[0].action == "wait" and "tanımsız" in warnings


def test_source_refs_are_copied_from_concept(ctx):
    planned, board_seg, out = segment_for(ctx, "c_klorofil")
    seg = to_segment(out, planned, board_seg, refs(ctx, "c_klorofil"))  # P30: LLM yazmaz
    assert [r.chunk_id for r in seg.source_refs] == ["ch_02"]


def test_spoken_leaks():
    assert spoken_leaks("x kare artı y") == []
    assert set(spoken_leaks(r"\frac{a}{b} → 6CO₂")) >= {"\\frac", "→", "₂"}


async def test_write_segment_without_keys_uses_mock(ctx):
    plan, board, knowledge, _ = ctx
    planned = plan.segments[1]
    seg = await write_segment(
        plan=plan, board=board, planned=planned, knowledge=knowledge, cmap=ctx[3]
    )
    assert seg.concept_id == planned.concept_id
