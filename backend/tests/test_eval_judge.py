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


def test_segment_checklist_mean_skips_unreported(tmp_path):
    """K1, K3, K12, K13 oranları yazılır ama ortalamaya girmez (kalibrasyon, 4 Aralık)."""
    from tutor_eval.judge.aggregate import NOT_REPORTED

    task = "judge_segment_checklist"
    item = Item(
        task,
        {"model": "m", "topic": "t", "profile": "p", "segment": "seg_00"},
        {**PV, "previous": "", "segment_text": "x"},
        sets=["calib"],
    )
    write_items(tmp_path, task, [item])
    skip = NOT_REPORTED[task]
    from tutor_eval.judge.models import SegmentChecklistOut

    answer = {
        k: {"answer": "no" if k in skip else "yes", "reason": "r"}
        for k in SegmentChecklistOut.model_fields
    }
    write_answer(tmp_path, task, "haiku", item.id, json.dumps(answer))
    s = checklist_scores(tmp_path, task, "haiku")["m"]
    assert s["mean"] == 1.0 and s["items"]["k1_terms_explained"] == 0
    assert s["not_reported"] == sorted(skip)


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


SEG = "\n".join(
    [
        "### Sahne 1 (title)",
        "Ekran: Başlık",
        "Ses: Merhaba.",
        "### Sahne 2 (concept)",
        "Ekran: Kural",
        "Ses: Uzun bir açıklama cümlesi burada yer alıyor ve devam ediyor.",
        "### Sahne 3 (concept)",
        "Ekran: İkinci",
        "Ses: Kısa açıklama.",
        "### Sahne 4 (worked_example)",
        "Ekran: Örnek",
        "Ses: Adım adım çözelim.",
    ]
)


def test_perturb_helpers():
    import random as _r

    from tutor_eval.judge.perturb import _new_number, degrade, join, scenes

    assert join(scenes(SEG)) == SEG
    longer = degrade(SEG, _r.Random(1), longer=True)
    shorter = degrade(SEG, _r.Random(1), longer=False)
    assert len(longer) > len(SEG) > len(shorter)
    assert "Uzun bir açıklama" not in shorter  # en uzun konu sahnesi çıkarıldı
    assert _new_number("1348", {"1358"}) == "1368"


def test_perturb_items_and_scores(tmp_path):
    from tutor_eval.judge.aggregate import perturb_scores
    from tutor_eval.judge.perturb import checklist_items

    task = "judge_segment_checklist"
    base = {"model": "m", "topic": "t", "profile": "p"}
    ctx = {"na_allowed": ["k5_worked_example"], "na_required": ["k5_worked_example"]}
    srcs = [
        Item(
            task,
            {**base, "segment": f"seg_0{i}"},
            {**PV, "previous": "", "segment_text": SEG},
            ctx=ctx,
            sets=["calib"],
        )
        for i in range(2)
    ]
    write_items(tmp_path, task, srcs)
    rng = random.Random(0)
    items = checklist_items(tmp_path, rng)
    kinds = Counter(it.ctx["perturb"] for it in items)
    assert kinds["k12"] == 1 and kinds["k5"] == 0  # K5 uygulanamaz (detailed değil)
    k13 = next(it for it in items if it.ctx["perturb"] == "k13")
    assert "Ekran: Merhaba." in k13.variables["segment_text"]
    write_items(tmp_path, task, items)
    # tam çalıştırma bozuk maddeleri vermez
    assert len(pending(tmp_path, task, "haiku", "all", 10)) == 2
    assert len(pending(tmp_path, task, "haiku", "perturb", 10)) == len(items)
    yes = {"answer": "yes", "reason": "r"}
    no = {"answer": "no", "reason": "r"}
    keys = [
        "k1_terms_explained",
        "k2_sentences_clear",
        "k3_intuition_first",
        "k4_concrete_example",
        "k6_interest_fit",
        "k7_language_level",
        "k8_depth_fit",
        "k9_missed_addressed",
        "k10_misconception_explained",
        "k11_plan_scope",
        "k12_no_repetition",
        "k13_screen_not_verbatim",
        "k14_screen_relevant",
    ]
    na = {"answer": "na", "reason": ""}
    full = {k: yes for k in keys} | {"k5_worked_example": na}
    for it in srcs:
        write_answer(tmp_path, task, "haiku", it.id, json.dumps(full))
    for it in items:
        target = {"k12": "k12_no_repetition", "k13": "k13_screen_not_verbatim"}[it.ctx["perturb"]]
        write_answer(tmp_path, task, "haiku", it.id, json.dumps(full | {target: no}))
    s = perturb_scores(tmp_path)["haiku"]["checklist"]
    assert s["k13"]["detected"] == 1.0 and s["k13"]["source_yes"] == 1.0
    assert s["k13"]["others_changed"] == 0.0
    # bozuk maddeler model puanlarına girmez
    assert checklist_scores(tmp_path, task, "haiku")["m"]["n"] == 2


def test_verify_items_keep_sets():
    out = FaithfulnessOut(claims=[Claim(claim="b", label="contradicted", evidence="k")])
    rec = {"id": "fait_1", "key": {"model": "m"}, "sets": ["calib", "repeat"]}
    (item,) = verify_items([(rec, {"knowledge": "k"}, out)])
    assert item.sets == ["calib"]


def test_human_form_and_agreement(tmp_path):
    from tutor_eval.judge.human import build_form, human_agreement

    task = "judge_pairwise_segment"
    items = [
        Item(
            task,
            {"slot": i, "a": "x", "b": "y"},
            {**PV, "text_a": "a", "text_b": "b"},
            ctx={"a": "x", "b": "y"},
            sets=["calib"],
        )
        for i in range(4)
    ]
    write_items(tmp_path, task, items)
    info = build_form(tmp_path, tmp_path / "insan" / "form.html", n_pair=4, n_check=0)
    html = (tmp_path / "insan" / "form.html").read_text(encoding="utf-8")
    assert info["items"] == 4 and '"x"' not in html  # model adı (ctx) sayfada yok
    out = {"confidence": "high", "deciding_aspect": "clarity", "reason": "r"}
    human = {}
    for it, w in zip(items, "AABB", strict=True):
        write_answer(tmp_path, task, "sonnet", it.id, json.dumps({**out, "winner": w}))
        human[it.id] = {"winner": w}
    (tmp_path / "insan" / "etiket_ben.json").write_text(json.dumps({"labels": human}))
    row = human_agreement(tmp_path)["ben"][task]
    assert row["sonnet"]["hepsi"]["agree"] == 1.0 and row["sonnet"]["hepsi"]["n"] == 4
    assert row["haiku"]["hepsi"]["n"] == 0


FAKE_CLAUDE = """
import json, os, re, sys
argv = sys.argv[1:]
paths = re.findall(r"→ cevap: `([^`]+)`", argv[argv.index("-p") + 1])
LIMIT_MSG = "You've hit your session limit · resets 9:50pm (Europe/Istanbul)"
if os.environ.get("FAKE_MODE") == "limit":
    print(json.dumps({"is_error": True, "result": LIMIT_MSG}))
    sys.exit(1)
if os.environ.get("FAKE_MODE") == "limit_hang":  # ilki kota mesajı verir, diğerleri asılı kalır
    try:
        os.close(os.open(os.environ["FAKE_MARKER"], os.O_CREAT | os.O_EXCL))
        print(json.dumps({"is_error": True, "result": LIMIT_MSG}))
        sys.exit(1)
    except FileExistsError:
        import time
        time.sleep(60)
for p in paths[: len(paths) - (os.environ.get("FAKE_MODE") == "skip_last")]:
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w").write(os.environ["FAKE_ANSWER"])
model = os.environ.get("FAKE_MODEL") or argv[argv.index("--model") + 1]
print(json.dumps({"is_error": False, "total_cost_usd": 0.01, "num_turns": 2, "usage": {},
                  "modelUsage": {model: {}}}))
"""


def test_runner_with_fake_claude(tmp_path, monkeypatch):
    import sys

    from tutor_eval.judge.runner import run

    root = tmp_path / "root"
    write_items(root, "judge_tone", [tone_item(i) for i in range(7)])
    fake = tmp_path / "fake_claude.py"
    fake.write_text(FAKE_CLAUDE, encoding="utf-8")
    monkeypatch.setenv("FAKE_ANSWER", json.dumps(TONE))
    cmd = [sys.executable, str(fake)]
    quiet = lambda _: None  # noqa: E731

    out = run(root, "judge_tone", "haiku", n=2, max_groups=2, claude=cmd, say=quiet)
    assert out["answers_written"] == 4 and out["validate"]["ok"] == 4 and out["left"] == 3
    batches = (root / "judge_tone" / "batches.jsonl").read_text().splitlines()
    assert len(batches) == 2 and "cli;" in json.loads(batches[0])["note"]

    monkeypatch.setenv("FAKE_MODE", "skip_last")
    out = run(root, "judge_tone", "haiku", n=2, max_groups=1, claude=cmd, say=quiet)
    assert out["answers_written"] == 1 and out["error_groups"] == 1 and out["left"] == 2

    monkeypatch.setenv("FAKE_MODE", "limit")
    out = run(root, "judge_tone", "haiku", n=1, parallel=1, claude=cmd, say=quiet)
    assert out["stopped"].startswith("kota") and out["groups_run"] == 1 and out["left"] == 2

    # kota mesajı gelince asılı kalan diğer süreçler sonlandırılır, beklenmez
    import time

    monkeypatch.setenv("FAKE_MODE", "limit_hang")
    monkeypatch.setenv("FAKE_MARKER", str(tmp_path / "marker"))
    t0 = time.monotonic()
    out = run(root, "judge_tone", "haiku", n=1, parallel=2, claude=cmd, say=quiet)
    assert time.monotonic() - t0 < 20
    assert out["stopped"].startswith("kota") and out["answers_written"] == 0 and out["left"] == 2

    # yanlış model: cevap kullanılmaz, kenara alınır, çalıştırma durur
    monkeypatch.delenv("FAKE_MODE")
    monkeypatch.setenv("FAKE_MODEL", "claude-haiku-4-5")
    out = run(root, "judge_tone", "haiku", n=1, parallel=1, claude=cmd, say=quiet)
    assert out["stopped"].startswith("model uyuşmuyor") and out["answers_written"] == 0
    assert out["left"] == 2 and list(
        (root / "judge_tone" / "answers" / "haiku").glob("*.wrong_model.json")
    )


def test_scope_samples_segments_and_halves_repeats():
    from tutor_eval.judge.store import apply_scope

    recs = []
    for model in ("m1", "m2"):
        for seg in ("seg_00", "seg_01", "seg_02", "seg_03", "seg_04"):
            key = {"model": model, "topic": "t", "profile": "a", "segment": seg}
            recs.append({"id": f"segm_{model}_{seg}", "key": key, "ctx": {}, "sets": ["repeat"]})
    recs[0]["sets"] = ["calib"]
    out = apply_scope("judge_segment_checklist", [dict(r) for r in recs])
    kept = {r["key"]["segment"] for r in out if "unsampled" not in r["sets"]}
    by_model = {
        m: {
            r["key"]["segment"]
            for r in out
            if r["key"]["model"] == m and "unsampled" not in r["sets"]
        }
        for m in ("m1", "m2")
    }
    assert len(by_model["m2"]) == 3  # 5 segmentin yarısı, yukarı yuvarlanır
    assert by_model["m2"] <= by_model["m1"]  # bütün modellerde aynı segmentler (+ kalibrasyon)
    assert "seg_00" in kept and "calib" in out[0]["sets"]  # kalibrasyon maddesi hep kalır
    assert all("repeat" not in r["sets"] for r in out)  # Sonnet kontrol listesinde tekrar yok

    pairs = [{"id": f"pst_{i:03d}", "key": {}, "ctx": {}, "sets": ["repeat"]} for i in range(200)]
    out = apply_scope("judge_pairwise_storyboard", pairs)
    n = sum("repeat" in r["sets"] for r in out)
    assert n == 100 and n + sum("repeat_dropped" in r["sets"] for r in out) == 200

    mirrors = [
        {"id": f"pst_m{i:03d}", "key": {}, "ctx": {"mirror_of": f"pst_{i:03d}"}, "sets": []}
        for i in range(30)
    ]
    out = apply_scope("judge_pairwise_storyboard", mirrors)
    assert sum("unsampled" not in r["sets"] for r in out) == 10

    # sadakat ve ikili karşılaştırma, kontrol listesiyle aynı segmentleri seçer
    def kept(task, prefix):
        rs = [
            {"id": f"{prefix}{r['id']}", "key": dict(r["key"]), "ctx": {}, "sets": []} for r in recs
        ]
        return {r["key"]["segment"] for r in apply_scope(task, rs) if "unsampled" not in r["sets"]}

    assert kept("judge_faithfulness", "f") == kept("judge_segment_checklist", "s")
    assert kept("judge_pairwise_segment", "p") == kept("judge_segment_checklist", "s")
    same = apply_scope("judge_tone", [{"id": "x", "key": {}, "ctx": {}, "sets": ["repeat"]}])
    assert same[0]["sets"] == ["repeat"]


def test_runner_effort_flag():
    from pathlib import Path

    from tutor_eval.judge.runner import EFFORT, command

    cmd = command(["claude"], "sonnet", "p", Path("/x"), EFFORT.get("sonnet"))
    assert cmd[-2:] == ["--effort", "low"]
    assert "--effort" not in command(["claude"], "haiku", "p", Path("/x"), EFFORT.get("haiku"))
