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
