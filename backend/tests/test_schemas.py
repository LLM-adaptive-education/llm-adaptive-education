import copy
import json

import pytest
from pydantic import ValidationError

from tutor.config import REPO_ROOT
from tutor.schemas import (
    EXPORTED,
    Assessment,
    BuiltLesson,
    ConceptMap,
    LearnerProfile,
    Lesson,
    LessonPlan,
    LessonStoryboard,
    SourceIndex,
    TopicKnowledge,
)

EXAMPLE_MODELS = {
    "source_index": SourceIndex,
    "topic_knowledge": TopicKnowledge,
    "concept_map": ConceptMap,
    "learner_profile": LearnerProfile,
    "assessment_pre": Assessment,
    "assessment_post": Assessment,
    "lesson_plan": LessonPlan,
    "lesson_storyboard": LessonStoryboard,
    "lesson": Lesson,
    "built_lesson": BuiltLesson,
}


@pytest.mark.parametrize("name,model", EXAMPLE_MODELS.items())
def test_examples_are_valid(example, name, model):
    model.model_validate(example(name))


def test_examples_are_consistent(example):
    cmap = ConceptMap.model_validate(example("concept_map"))
    concept_ids = {c.id for c in cmap.concepts}
    plan = LessonPlan.model_validate(example("lesson_plan"))
    lesson = Lesson.model_validate(example("lesson"))
    for name in ("assessment_pre", "assessment_post"):
        a = Assessment.model_validate(example(name))
        for q in a.questions:
            assert set(q.concept_ids) <= concept_ids
    assert [s.concept_id for s in plan.segments] == [s.concept_id for s in lesson.segments]
    assert [s.depth for s in plan.segments] == [s.depth for s in lesson.segments]
    assert {s.concept_id for s in lesson.segments} <= concept_ids
    knowledge = TopicKnowledge.model_validate(example("topic_knowledge"))
    assert [s.concept_id for s in knowledge.sections] == [c.id for c in cmap.concepts]  # P8
    labels = {m.label for s in knowledge.sections for m in s.misconceptions}
    for name in ("assessment_pre", "assessment_post"):
        a = Assessment.model_validate(example(name))
        assert {o.misconception for q in a.questions for o in q.options} - {None} <= labels
    board = LessonStoryboard.model_validate(example("lesson_storyboard"))
    for planned, seg, written in zip(plan.segments, board.segments, lesson.segments, strict=True):
        assert seg.segment_id == planned.segment_id == written.segment_id
        assert [sl.kind for sl in seg.slides] == [sc.kind for sc in written.scenes]  # P20
        assert seg.interest_theme == written.interest_theme_used


def test_example_durations_match_word_count(example):
    """Örnekler süre kuralına uymalı: kelime sayısından hesaplanan süre hedefin ±%20'si içinde."""
    lesson = Lesson.model_validate(example("lesson"))
    for seg in lesson.segments:
        estimated = seg.word_count() / 2.5
        assert abs(estimated - seg.target_duration_sec) <= 0.2 * seg.target_duration_sec


def test_lesson_without_media_is_not_built(example):
    with pytest.raises(ValidationError, match="ses üretilmemiş"):
        BuiltLesson.model_validate(example("lesson"))


def test_question_needs_exactly_one_correct_option(example):
    data = example("assessment_pre")
    data["questions"][0]["options"][1]["correct"] = True
    data["questions"][0]["options"][1]["misconception"] = None
    with pytest.raises(ValidationError, match="tam bir doğru şık"):
        Assessment.model_validate(data)


def test_pre_test_time_limit(example):
    data = example("assessment_pre")
    for q in data["questions"]:
        q["est_seconds"] = 120
    with pytest.raises(ValidationError, match="en fazla 300"):
        Assessment.model_validate(data)
    data["kind"] = "post"
    Assessment.model_validate(data)  # süre sınırı yalnızca ön test için


def test_concept_map_rejects_cycles(example):
    data = example("concept_map")
    data["prerequisites"].append({"prerequisite_id": "c_klorofil", "concept_id": "c_fotosentez"})
    with pytest.raises(ValidationError, match="döngü"):
        ConceptMap.model_validate(data)


def test_topological_order_puts_prerequisites_first(example):
    cmap = ConceptMap.model_validate(example("concept_map"))
    order = cmap.topological_order()
    assert order is not None and order.index("c_fotosentez") < order.index("c_klorofil")


def test_step_target_must_be_defined_earlier(example):
    data = example("lesson")
    steps = data["segments"][1]["scenes"][0]["steps"]
    steps.insert(0, {"action": "highlight", "target": "m1", "say": {"spoken": "Erken vurgu."}})
    with pytest.raises(ValidationError, match="henüz tanımlı değil"):
        Lesson.model_validate(data)


def test_image_only_in_visual_region(example):
    data = example("lesson")
    data["segments"][1]["scenes"][0]["initial"][1]["region"] = "body"
    with pytest.raises(ValidationError):
        Lesson.model_validate(data)


def test_worked_example_needs_work_region(example):
    data = copy.deepcopy(example("lesson"))
    scene = data["segments"][1]["scenes"][1]
    for st in scene["steps"]:
        if st.get("object"):
            st["object"]["region"] = "body"
    with pytest.raises(ValidationError, match="work bölgesini kullanmalı"):
        Lesson.model_validate(data)


def test_unknown_fields_are_rejected(example):
    data = example("learner_profile")
    data["favorite_color"] = "mavi"
    with pytest.raises(ValidationError):
        LearnerProfile.model_validate(data)


@pytest.mark.parametrize("name,model", EXPORTED.items())
def test_exported_json_schema_is_up_to_date(name, model):
    """`make schemas` çalıştırılmadan şema değiştirildiyse bu test kırılır."""
    path = REPO_ROOT / "shared" / "json-schema" / f"{name}.schema.json"
    committed = json.loads(path.read_text(encoding="utf-8"))
    assert committed == model.model_json_schema(mode="serialization"), (
        f"{path.name} güncel değil; `make schemas` çalıştırın"
    )
