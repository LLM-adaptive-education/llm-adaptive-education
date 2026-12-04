"""Hakem araçları: madde hazırlama, doğrulama, düzeltme ve puanlar (LLM yok)."""

import json
import random
from collections import Counter

from tutor_eval.judge.aggregate import (
    bradley_terry,
    checklist_scores,
    faithfulness_scores,
    krippendorff_alpha,
    pairwise_scores,
    tone_scores,
)
from tutor_eval.judge.checks import evidence_in_source
from tutor_eval.judge.items import Item, pair_schedule, verify_items, write_items
from tutor_eval.judge.models import Claim, FaithfulnessOut
from tutor_eval.judge.store import (
    answer_dir,
    load_answer,
    pending,
    records,
    retire_invalid,
    validate,
)

PV = {"profile": "p", "plan": "pl", "missed": "(yok)"}
TONE = {"tone": "formal", "confidence": "high", "reason": "resmi dil"}


def tone_item(n: int, sets=()) -> Item:
    return Item(
        "judge_tone",
        {"model": f"m{n % 2}", "segment": f"s{n}"},
        {"spoken": f"metin {n}"},
        ctx={"truth": "formal"},
        sets=list(sets),
    )


def write_answer(root, task, judge, item_id, text, repeat=False):
    d = answer_dir(root, task, judge, repeat)
    d.mkdir(parents=True, exist_ok=True)
    (d / f"{item_id}.json").write_text(text, encoding="utf-8")


def test_pair_schedule_is_balanced():
    models = [f"m{i}" for i in range(9)]
    slots = pair_schedule(models, 60, 6, random.Random(1))
    assert all(len(s) == len(set(s)) == 6 for s in slots)
    per_model = Counter(m for s in slots for p in s for m in p)
    assert set(per_model.values()) == {80}


def test_items_are_blind_and_idempotent(tmp_path):
    items = [tone_item(i) for i in range(4)]
    assert write_items(tmp_path, "judge_tone", items) == 4
    assert write_items(tmp_path, "judge_tone", items) == 0
    assert len(records(tmp_path, "judge_tone")) == 4
    md = (tmp_path / "judge_tone" / "items" / f"{items[0].id}.md").read_text(encoding="utf-8")
    assert "metin 0" in md and "Cevap biçimi" in md
    assert "m0" not in md and "m0" not in items[0].id


def test_validate_fix_retire_flow(tmp_path):
    items = [tone_item(i) for i in range(4)]
    write_items(tmp_path, "judge_tone", items)
    a, b, c, _ = (it.id for it in items)
    write_answer(tmp_path, "judge_tone", "haiku", a, json.dumps(TONE))
    write_answer(tmp_path, "judge_tone", "haiku", b, "```json\n" + json.dumps(TONE) + "\n```")
    write_answer(tmp_path, "judge_tone", "haiku", c, json.dumps({**TONE, "tone": "funny"}))
    status = validate(tmp_path, "judge_tone", "haiku")
    assert [status[i]["state"] for i in (a, b, c)] == ["ok", "fixed", "invalid"]
    assert (tmp_path / "judge_tone" / "fixed" / "haiku" / f"{b}.note.md").exists()
    # geçersiz cevabı olan madde, kenara alınana kadar yeniden verilmez
    todo = [t["item"] for t in pending(tmp_path, "judge_tone", "haiku", "all", 10)]
    assert len(todo) == 1 and c not in todo[0]
    assert retire_invalid(tmp_path, "judge_tone", "haiku") == 1
    adir = answer_dir(tmp_path, "judge_tone", "haiku")
    assert (adir / f"{c}.invalid_1.json").exists() and not (adir / f"{c}.json").exists()
    assert len(pending(tmp_path, "judge_tone", "haiku", "all", 10)) == 2
    rec = next(r for r in records(tmp_path, "judge_tone") if r["id"] == b)
    assert load_answer(tmp_path, "judge_tone", "haiku", rec).tone == "formal"


def test_repeat_answers_are_separate(tmp_path):
    items = [tone_item(0, sets=["repeat"]), tone_item(1)]
    write_items(tmp_path, "judge_tone", items)
    todo = pending(tmp_path, "judge_tone", "haiku", "repeat", 10)
    assert len(todo) == 1 and "haiku_r2" in todo[0]["answer"]


def test_scores(tmp_path):
    items = [tone_item(i) for i in range(4)]
    write_items(tmp_path, "judge_tone", items)
    for i, it in enumerate(items):
        tone = "formal" if i < 3 else "friendly_serious"
        write_answer(tmp_path, "judge_tone", "haiku", it.id, json.dumps({**TONE, "tone": tone}))
    scores = tone_scores(tmp_path)
    assert scores["_hepsi"]["accuracy"] == 0.75 and scores["_hepsi"]["n"] == 4


def test_checklist_scores_skip_na(tmp_path):
    item = Item("judge_lesson_checklist", {"model": "m"}, {"tone": "formal", "lesson_text": "x"})
    write_items(tmp_path, "judge_lesson_checklist", [item])
    yes, no, na = ({"answer": a, "reason": "r"} for a in ("yes", "no", "na"))
    answer = {
        "d1_transitions": yes,
        "d2_greeting_once": no,
        "d3_tone_consistent": yes,
        "d4_tone_matches": yes,
    }
    write_answer(tmp_path, "judge_lesson_checklist", "haiku", item.id, json.dumps(answer))
    s = checklist_scores(tmp_path, "judge_lesson_checklist", "haiku")["m"]
    assert s["items"]["d2_greeting_once"] == 0 and s["mean"] == 0.75
    del na


def test_pairwise_scores_and_mirror(tmp_path):
    task = "judge_pairwise_segment"
    base = Item(
        task,
        {"slot": 1, "a": "x", "b": "y"},
        {**PV, "text_a": "uzun metin", "text_b": "kısa"},
        ctx={"a": "x", "b": "y"},
    )
    mirror = Item(
        task,
        {"slot": 1, "a": "y", "b": "x", "mirror_of": base.id},
        {**PV, "text_a": "kısa", "text_b": "uzun metin"},
        ctx={"a": "y", "b": "x", "mirror_of": base.id},
    )
    other = Item(
        task,
        {"slot": 2, "a": "x", "b": "y"},
        {**PV, "text_a": "a", "text_b": "bb"},
        ctx={"a": "x", "b": "y"},
    )
    write_items(tmp_path, task, [base, mirror, other])
    out = {"confidence": "high", "deciding_aspect": "clarity", "reason": "r"}
    write_answer(tmp_path, task, "sonnet", base.id, json.dumps({**out, "winner": "A"}))  # x kazanır
    write_answer(
        tmp_path, task, "sonnet", mirror.id, json.dumps({**out, "winner": "A"})
    )  # y kazanır: tutarsız
    write_answer(
        tmp_path, task, "sonnet", other.id, json.dumps({**out, "winner": "A"})
    )  # x kazanır
    s = pairwise_scores(tmp_path, task)
    assert s["games"] == 3 and s["ties"] == 2 and s["mirror_consistency"] == 0
    assert s["models"]["x"]["bt"] > s["models"]["y"]["bt"]


def test_bradley_terry_orders_models():
    games = (
        [("a", "b", 1.0)] * 8
        + [("a", "b", 0.0)] * 2
        + [("b", "c", 1.0)] * 7
        + [("b", "c", 0.0)] * 3
    )
    bt = bradley_terry(games)
    assert bt["a"] > bt["b"] > bt["c"]


def test_krippendorff_alpha():
    assert krippendorff_alpha([["y", "y"], ["n", "n"], ["y", "y"]]) == 1.0
    assert krippendorff_alpha([["y", "n"], ["n", "y"]]) < 0
    assert krippendorff_alpha([[1, 2], [3, 3], [5, 4]], "interval") > 0.7
    assert krippendorff_alpha([["y"]]) is None


def test_verify_items_only_contradicted():
    out = FaithfulnessOut(
        claims=[
            Claim(claim="a", label="supported", evidence="k"),
            Claim(claim="b", label="contradicted", evidence="k"),
        ]
    )
    clean = FaithfulnessOut(claims=[Claim(claim="a", label="supported", evidence="k")])
    rec = {"id": "fait_1", "key": {"model": "m"}}
    items = verify_items(
        [
            (rec, {"knowledge": "k", "segment_title": "t", "segment_text": "s"}, out),
            ({"id": "fait_2", "key": {}}, {}, clean),
        ]
    )
    assert len(items) == 1 and items[0].ctx["claim_indices"] == [1]
    assert "1) b" in items[0].variables["claims"]


def test_evidence_in_source():
    src = "Etki-tepki: $F_{etki} = –F_{tepki}$.\nBu kuvvetler   her zaman çiftler hâlinde oluşur."
    assert evidence_in_source("F_{etki} = -F_{tepki}", src)
    assert evidence_in_source('"Bu kuvvetler her zaman" ... hâlinde oluşur.', src)
    assert not evidence_in_source("kuvvetler daima çift olur", src)
    assert not evidence_in_source("", src)


def test_faithfulness_counts_non_verbatim_evidence(tmp_path):
    task = "judge_faithfulness"
    item = Item(
        task,
        {"model": "m"},
        {"knowledge": "Su 100 derecede kaynar.", "segment_title": "t", "segment_text": "s"},
    )
    write_items(tmp_path, task, [item])
    claims = [
        {"claim": "a", "label": "supported", "evidence": "100 derecede kaynar"},
        {"claim": "b", "label": "supported", "evidence": "su sıcakta kaynar"},
        {"claim": "c", "label": "not_in_source", "evidence": ""},
    ]
    write_answer(tmp_path, task, "haiku", item.id, json.dumps({"claims": claims}))
    row = faithfulness_scores(tmp_path)["m"]
    assert row["claims"] == 3 and row["evidence_not_verbatim"] == 1
