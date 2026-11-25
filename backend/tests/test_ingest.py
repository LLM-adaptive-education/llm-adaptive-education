import pytest

from tutor.pipeline.ingest import (
    EmptySourceError,
    LexicalRetriever,
    UnreadableFileError,
    UnsupportedFileError,
    ingest_files,
)
from tutor.pipeline.ingest.chunk import MAX_CHARS, split_pages
from tutor.pipeline.ingest.extract import Page


def make_pdf(path, pages: list[str]) -> None:
    """Metin içeren en basit PDF'i elle yazar (yalnızca ASCII metin)."""
    objs = ["<< /Type /Catalog /Pages 2 0 R >>", None]
    kids = []
    font_id = 3 + 2 * len(pages)
    for i, text in enumerate(pages):
        page_id, content_id = 3 + 2 * i, 4 + 2 * i
        kids.append(f"{page_id} 0 R")
        stream = f"BT /F1 12 Tf 72 720 Td ({text}) Tj ET"
        objs.append(
            f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
            f"/Resources << /Font << /F1 {font_id} 0 R >> >> /Contents {content_id} 0 R >>"
        )
        objs.append(f"<< /Length {len(stream)} >>\nstream\n{stream}\nendstream")
    objs[1] = f"<< /Type /Pages /Kids [{' '.join(kids)}] /Count {len(pages)} >>"
    objs.append("<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>")
    out, offsets = "%PDF-1.4\n", []
    for n, body in enumerate(objs, start=1):
        offsets.append(len(out))
        out += f"{n} 0 obj\n{body}\nendobj\n"
    xref = len(out)
    out += f"xref\n0 {len(objs) + 1}\n0000000000 65535 f \n"
    out += "".join(f"{o:010d} 00000 n \n" for o in offsets)
    out += f"trailer\n<< /Size {len(objs) + 1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n"
    path.write_bytes(out.encode("latin-1"))


def test_ingest_text_and_pdf(tmp_path):
    txt = tmp_path / "fotosentez_notlari.txt"
    txt.write_text("Fotosentez ışıkla olur.\n\nKlorofil yeşil pigmenttir.", encoding="utf-8")
    pdf = tmp_path / "kitap.pdf"
    make_pdf(pdf, ["Photosynthesis uses light.", "Chlorophyll is green."])
    index = ingest_files("Fotosentez", [txt, pdf], strict_sources=True)
    assert [s.kind for s in index.sources] == ["text", "pdf"]
    assert index.sources[0].title == "fotosentez notlari"
    assert index.strict_sources and index.mode == "A"
    assert [c.page for c in index.chunks if c.source_id == "src_02"] == [1, 2]
    assert [c.order for c in index.chunks] == list(range(len(index.chunks)))


def test_unsupported_and_empty_files(tmp_path):
    bad = tmp_path / "x.xyz"
    bad.write_bytes(b"x")
    with pytest.raises(UnsupportedFileError):
        ingest_files("t", [bad])
    empty = tmp_path / "bos.txt"
    empty.write_text("   \n", encoding="utf-8")
    with pytest.raises(EmptySourceError):
        ingest_files("t", [empty])


def test_chunking_respects_limits():
    para = "Bu bir cümle. " * 300  # tek, çok uzun paragraf
    chunks = split_pages([Page("Kısa giriş.\n\n" + para, 3)])
    assert all(len(text) <= MAX_CHARS for text, _ in chunks)
    assert all(page == 3 for _, page in chunks)
    assert chunks[0][0].startswith("Kısa giriş.")


def test_lexical_retriever_ranks_relevant_chunk_first(tmp_path):
    txt = tmp_path / "n.txt"
    txt.write_text(
        "Fotosentez bitkilerde olur.\n\n"
        + "x " * 600
        + "\n\nKlorofil ışığı soğurur ve yeşil ışığı yansıtır.",
        encoding="utf-8",
    )
    index = ingest_files("Fotosentez", [txt])
    hits = LexicalRetriever(index.chunks).search("KLOROFİL ışık", k=1)
    assert hits and "Klorofil" in hits[0].text


def test_ingest_docx_keeps_paragraph_and_table_order(tmp_path):
    from docx import Document

    doc = Document()
    doc.add_heading("Fotosentez", level=1)
    doc.add_paragraph("Klorofil ışığı soğurur.")
    table = doc.add_table(rows=2, cols=2)
    for r, row in enumerate([("Girdi", "Ürün"), ("Su", "Oksijen")]):
        for c, value in enumerate(row):
            table.cell(r, c).text = value
    doc.add_paragraph("Glikoz üretilir.")
    path = tmp_path / "notlar.docx"
    doc.save(path)
    index = ingest_files("Fotosentez", [path])
    assert index.sources[0].kind == "text"
    text = "\n\n".join(c.text for c in index.chunks)
    assert text.index("Klorofil") < text.index("Su | Oksijen") < text.index("Glikoz")


def test_ingest_pptx_one_page_per_slide_with_notes(tmp_path):
    from pptx import Presentation
    from pptx.util import Inches

    prs = Presentation()
    for title, body, notes in [
        ("Işık tepkimeleri", "Tilakoitte gerçekleşir.", "Su burada parçalanır."),
        ("Calvin döngüsü", "Stromada gerçekleşir.", ""),
    ]:
        slide = prs.slides.add_slide(prs.slide_layouts[1])
        slide.shapes.title.text = title
        slide.placeholders[1].text = body
        if notes:
            slide.notes_slide.notes_text_frame.text = notes
    box = prs.slides[1].shapes.add_textbox(Inches(1), Inches(5), Inches(4), Inches(1))
    box.text_frame.text = "ATP ve NADPH kullanılır."
    path = tmp_path / "sunum.pptx"
    prs.save(path)
    index = ingest_files("Fotosentez", [path])
    assert index.sources[0].kind == "slides"
    assert [c.page for c in index.chunks] == [1, 2]
    assert "Su burada parçalanır." in index.chunks[0].text
    assert "ATP ve NADPH" in index.chunks[1].text


def test_ingest_html_keeps_main_text(tmp_path):
    body = " ".join(["Klorofil kırmızı ve mavi ışığı soğurur, yeşil ışığı yansıtır."] * 4)
    html = (
        "<html><head><title>Fotosentez</title></head><body>"
        "<nav><a href='/'>Ana sayfa</a> | <a href='/x'>Menü bağlantısı</a></nav>"
        f"<article><h1>Fotosentez</h1><p>{body}</p>"
        f"<p>Fotosentezde karbondioksit ve su kullanılır, oksijen açığa çıkar. {body}</p>"
        "</article><footer>Tüm hakları saklıdır</footer></body></html>"
    )
    path = tmp_path / "sayfa.html"
    path.write_text(html, encoding="utf-8")
    index = ingest_files("Fotosentez", [path])
    text = "\n".join(c.text for c in index.chunks)
    assert index.sources[0].kind == "web"
    assert "karbondioksit" in text
    assert "Menü bağlantısı" not in text


def test_transcripts_drop_timings_and_repeats(tmp_path):
    vtt = tmp_path / "ders.vtt"
    vtt.write_text(
        "WEBVTT\nKind: captions\nLanguage: tr\n\n"
        "NOTE bu bir not\nikinci satır\n\n"
        "1\n00:00:01.000 --> 00:00:03.000 align:start\n<v Hoca>Fotosentez <c>ışıkla</c> olur.\n\n"
        "2\n00:00:03.000 --> 00:00:05.000\n<v Hoca>Fotosentez <c>ışıkla</c> olur.\n"
        "Klorofil yeşildir.\n",
        encoding="utf-8",
    )
    srt = tmp_path / "ders.srt"
    srt.write_text(
        "1\r\n00:00:01,000 --> 00:00:03,000\r\nSu kullanılır.\r\n\r\n"
        "2\r\n00:00:03,000 --> 00:00:05,000\r\nOksijen çıkar.\r\n",
        encoding="utf-8",
    )
    index = ingest_files("Fotosentez", [vtt, srt])
    texts = [c.text for c in index.chunks]
    assert texts == ["Fotosentez ışıkla olur. Klorofil yeşildir.", "Su kullanılır. Oksijen çıkar."]
    assert {s.kind for s in index.sources} == {"transcript"}


def test_long_transcript_is_split_into_paragraphs():
    from tutor.pipeline.ingest.extract import TRANSCRIPT_PARAGRAPH_CHARS, transcript_text

    cues = "\n\n".join(
        f"{n}\n00:00:{n:02d},000 --> 00:00:{n:02d},500\nnoktalama olmadan konuşma {n}"
        for n in range(1, 60)
    )
    paragraphs = transcript_text(cues).split("\n\n")
    assert len(paragraphs) > 1
    assert all(len(p) < TRANSCRIPT_PARAGRAPH_CHARS + 100 for p in paragraphs)


def test_corrupt_file_gives_short_error(tmp_path):
    bad = tmp_path / "bozuk.docx"
    bad.write_bytes(b"bu bir word dosyasi degil")
    with pytest.raises(UnreadableFileError, match="dosya okunamadı: bozuk.docx"):
        ingest_files("t", [bad])
