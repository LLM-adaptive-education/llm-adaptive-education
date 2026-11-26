import pytest

from tutor.config import REPO_ROOT, settings
from tutor.schemas import Assessment, ConceptMap
from tutor.schemas.assessment import Option, Question
from tutor_eval.generate import Config, run_step
from tutor_eval.metrics.agent1 import (
    assessment_metrics,
    collect,
    concept_map_metrics,
    markdown,
    question_metrics,
    summarize,
)


def q(stem: str, options: list[tuple[str, bool]], concepts=("c_x",)) -> Question:
    return Question(
        id="q_1",
        stem=stem,
        options=[Option(text=t, correct=c) for t, c in options],
        concept_ids=list(concepts),
    )


def test_longest_and_stem_overlap_flags():
    m = question_metrics(
        q(
            "Klorofil hangi ışığı soğurur?",
            [("Kırmızı ve mavi ışığı klorofil soğurur", True), ("Yeşil", False), ("Sarı", False)],
        )
    )
    assert m["longest_is_correct"] and m["stem_overlap_is_correct"] and m["one_correct"]
    assert m["correct_length_ratio"] > 1


def test_rule_flags():
    options = [("Oksijen", False), ("Hepsi", True), ("Hepsi", False)]
    m = question_metrics(q("Hangisi fotosentez ürünü değildir?", options))
    assert m["negative_stem"] and m["all_none_option"] and m["duplicate_options"]
    assert not question_metrics(q("x", [("a", True), ("b", True)]))["one_correct"]


def test_map_and_coverage_on_example(example):
    cmap = ConceptMap.model_validate(example("concept_map"))
    pre = Assessment.model_validate(example("assessment_pre"))
    mm = concept_map_metrics(cmap)
    assert mm["main_concepts"] == len(cmap.main_concepts()) and not mm["cycle"]
    t = assessment_metrics(pre, cmap)
    assert t["questions"] == len(pre.questions) and t["unmeasured_mains"] == []  # P2 örnekte tamam


@pytest.fixture
def cfg():
    return Config(
        base_model="gemini:gemini-2.5-flash",
        topics_dir=REPO_ROOT / "eval" / "concept_maps" / "topics",
        topics=["fotosentez"],
        profiles=["a"],
        tone_profile="a",
        tones=["formal"],
        repeats={"agent1": 2, "agent2": 1, "agent3": 1, "ton": 1, "modb": 1},
        modb_models=[],
        models=["gemini:gemini-2.5-flash"],
    )


async def test_metrics_over_generated_runs(cfg, tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "runs_dir", tmp_path / "runs")
    monkeypatch.setattr(settings, "mock_llm_delay_seconds", 0)
    out = tmp_path / "eval"
    await run_step(cfg, out, "agent1")
    rows = collect(out)
    assert len(rows) == 2 and all(r["status"] == "ok" and "pre" in r for r in rows)
    (s,) = summarize(rows)
    assert s["ok"] == 2 and s["questions"] > 0
    assert "gemini:gemini-2.5-flash" in markdown([s])


def test_inference_simulation_on_example(example):
    from tutor_eval.metrics.inference import Map, auroc, simulate

    cmap = ConceptMap.model_validate(example("concept_map"))
    pre = Assessment.model_validate(example("assessment_pre"))
    m = Map(cmap)
    # Kapanış: bir ana kavramın bütün birimleri biliniyorsa onun gerektirdikleri de bilinir.
    main = cmap.main_concepts()[-1]
    closed = m.close(set(m.main_units[main.id]))
    assert set(m.main_units[main.id]) <= closed
    assert m.expand(cmap.requires(main.id)) <= closed

    a = simulate(cmap, pre, learners=30, seed="t")
    assert a == simulate(cmap, pre, learners=30, seed="t")  # deterministik
    assert set(a) == {"hiç", "temel", "kısmi", "ileri"}
    assert a["hiç"]["known_share"] < a["ileri"]["known_share"]
    for v in a.values():
        assert 0 <= v["accuracy"] <= 1
    assert auroc([1, 0], [True, False]) == 1.0 and auroc([1], [True]) is None


def test_system_tables(tmp_path):
    import json

    from tutor_eval.metrics.system import call_table, read_calls, stage_table, warning_table

    runs = tmp_path / "runs"
    (runs / "eval" / "agent1" / "x").mkdir(parents=True)
    (runs / "llm_warnings").mkdir()
    (runs / "lesson_1").mkdir()
    rec = {
        "provider": "gemini",
        "model": "gemini-2.5-flash",
        "prompt_id": "storyboard@1",
        "latency_ms": 2000,
        "error": None,
        "usage": {"input_tokens": 1000, "output_tokens": 2000, "thinking_tokens": 500},
    }
    lines = [
        rec,
        {**rec, "latency_ms": 4000},
        {**rec, "error": "x", "usage": None},
        {**rec, "provider": "nosearch"},
    ]
    (runs / "llm_calls.jsonl").write_text("\n".join(json.dumps(r) for r in lines))
    (runs / "eval" / "agent1" / "x" / "llm_calls.jsonl").write_text(json.dumps(rec))
    (runs / "lesson_1" / "timings.json").write_text(
        json.dumps({"storyboard": 30, "segment_00": 10, "segment_01": 25})
    )
    (runs / "llm_warnings" / "a.json").write_text(
        json.dumps({"prompt_id": "segment_writer@1", "warnings": ["P28: kısa", "başka"]})
    )
    rows = {r["source"]: r for r in call_table(read_calls(runs))}
    app = rows["uygulama"]
    assert app["calls"] == 3 and app["error_rate"] == 0.333 and app["median_s"] == 3.0
    assert app["cost_per_call"] == round((1000 * 0.30 + 2000 * 2.50) / 1e6, 4)
    assert rows["eval"]["calls"] == 1
    stages = {s["stage"]: s for s in stage_table(runs)}
    assert stages["segments (hepsi)"]["median_s"] == 25
    assert {(w["rule"], w["count"]) for w in warning_table(runs)} == {("P28", 1), ("diğer", 1)}


async def test_judge_prompts_render_and_schemas_work(example):
    from tutor.providers.llm import MockLLMClient
    from tutor.schemas import BuiltLesson, LearnerProfile, LessonPlan
    from tutor_eval.judge import (
        TASKS,
        load_eval_prompt,
        missed_text,
        plan_text,
        profile_text,
        segment_text,
        spoken_text,
    )

    lesson = BuiltLesson.model_validate(example("built_lesson"))
    plan = LessonPlan.model_validate(example("lesson_plan"))
    profile = LearnerProfile.model_validate(example("learner_profile"))
    seg, planned = lesson.segments[0], plan.segments[0]
    text = segment_text(seg)
    assert "Ses:" in text and "Ekran:" in text
    assert profile.nickname not in profile_text(profile, hide_name=True)
    variables = {
        "judge_faithfulness": {"knowledge": "k", "segment_title": "s", "segment_text": text},
        "judge_rubric": {
            "profile": profile_text(profile),
            "plan": plan_text(plan, planned),
            "missed": missed_text(planned),
            "segment_text": text,
        },
        "judge_tone": {"spoken": spoken_text(seg)},
        "judge_profile_match": {
            "profile_1": "a",
            "profile_2": "b",
            "lesson_a": "x",
            "lesson_b": "y",
        },
        "solver": {"context": "", "stem": "s", "options": "0) a\n1) b"},
    }
    client = MockLLMClient()
    for name, output_type in TASKS.items():
        prompt = load_eval_prompt(name)
        user = prompt.render_user(**variables[name])  # eksik değişken KeyError verir
        result = await client.generate(
            prompt_id=prompt.id, system=prompt.system, user=user, output_type=output_type, model="m"
        )
        assert isinstance(result.output, output_type)
