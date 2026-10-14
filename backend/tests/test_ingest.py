import pytest

from tutor.pipeline.ingest import (
    EmptySourceError,
    LexicalRetriever,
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
    bad = tmp_path / "x.docx"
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
