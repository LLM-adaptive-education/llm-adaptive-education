"""Agent 2/3 içerik metrikleri: Ateşman okunabilirlik, segment metni, plan uyumu (LLM yok)."""

from tutor_eval.metrics.content import atesman, plan_fit, segment_texts, split_sentences


def test_atesman_formula():
    r = atesman(["Ali eve geldi.", "Kedi"])  # 4 kelime, 8 hece
    assert r["words"] == 4 and r["syllables_per_word"] == 2.0
    assert atesman(["Kitap okuma güzel."]) is not None
    assert atesman(["", "123"]) is None
    r = atesman(["Bu iyi bir gün.", "Ali eve geldi."])
    assert r["score"] == round(198.825 - 40.175 * (11 / 7) - 2.610 * 3.5, 1)


def test_segment_texts_spoken_and_screen():
    seg = {
        "scenes": [
            {
                "initial": [{"type": "text", "text": "Başlık"}, {"type": "latex", "text": "F=ma"}],
                "steps": [
                    {"object": None, "say": {"spoken": "Merhaba Deniz. Bugün kuvvet var!"}},
                    {"object": {"type": "text", "text": "Madde"}, "say": None},
                ],
            }
        ]
    }
    spoken, screen = segment_texts(seg)
    assert spoken == ["Merhaba Deniz", " Bugün kuvvet var"]
    assert screen == ["Başlık", "Madde"]
    assert split_sentences("A. B? C…") == ["A", " B", " C"]


def test_plan_fit_rules():
    plan = {
        "segments": [
            {"segment_id": "seg_00", "depth": "detailed", "target_duration_sec": 100},
            {"segment_id": "seg_01", "depth": "standard", "target_duration_sec": 50},
        ]
    }
    out = {
        "segments": [
            {
                "segment_id": "seg_00",
                "slides": [
                    {"kind": "concept", "est_seconds": 50, "visual_idea": "a"},
                    {"kind": "concept", "est_seconds": 20, "visual_idea": "b"},
                ],
            },
            {"segment_id": "seg_01", "slides": [{"kind": "concept", "est_seconds": 55}]},
        ]
    }
    r = plan_fit(out, plan)
    assert r["p15"] is True
    assert r["p16"] == [False, True]  # 70 sn, hedef 100 ±%20 dışında
    assert r["p17"] == [False] and r["p29"] == [False, True]
    out["segments"].reverse()
    assert plan_fit(out, plan)["p15"] is False
