import json

from tutor_eval.metrics.modb import _reason, research_metrics


def test_reason_short_forms():
    assert _reason("metin çok kısa (229 karakter)") == "metin çok kısa"
    err = "indirilemedi: HTTPStatusError: Client error '403 Forbidden' for url 'https://x'"
    assert _reason(err) == "indirilemedi: 403"
    assert _reason("indirilemedi: sayfa 5242880 bayttan büyük") == "indirilemedi: sayfa çok büyük"
    assert _reason(None) == "bilinmiyor"


def test_research_metrics(tmp_path):
    pages = [
        {"status": "used", "note": None},
        {"status": "used", "note": None},
        {"status": "skipped", "note": "metin çok kısa (288 karakter)"},
        {"status": "skipped", "note": "kaynak sınırına ulaşıldı"},
    ]
    (tmp_path / "00_research.json").write_text(json.dumps({"pages": pages}), "utf-8")
    index = {
        "sources": [
            {"id": "s1", "uri": "https://www.a.com/x"},
            {"id": "s2", "uri": "https://b.org/y"},
        ],
        "chunks": [{"source_id": "s1"}] * 3 + [{"source_id": "s2"}],
    }
    (tmp_path / "01_sources.json").write_text(json.dumps(index), "utf-8")
    m = research_metrics(tmp_path)
    assert m["found"] == 4 and m["tried"] == 3 and m["used"] == 2
    assert m["usable_rate"] == 0.667 and m["top_source_share"] == 0.75
    assert m["domains"] == ["a.com", "b.org"]
