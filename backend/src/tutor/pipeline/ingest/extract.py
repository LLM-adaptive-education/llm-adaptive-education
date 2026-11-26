"""Yüklenen dosyalardan metin çıkarma. Her sayfa (PDF sayfası, slayt ya da düz metin dosyasının
tamamı) bir `Page` olur; parçalama bundan sonra yapılır. Paragraflar boş satırla ayrılır."""

import re
from dataclasses import dataclass
from pathlib import Path

from pypdf import PdfReader

from tutor.errors import UserFacingError

PLAIN_SUFFIXES = {".txt", ".md"}
TRANSCRIPT_SUFFIXES = {".vtt", ".srt"}
HTML_SUFFIXES = {".html", ".htm"}
SUPPORTED_SUFFIXES = (
    PLAIN_SUFFIXES | TRANSCRIPT_SUFFIXES | HTML_SUFFIXES | {".pdf", ".docx", ".pptx"}
)

TRANSCRIPT_PARAGRAPH_CHARS = 800
"""Altyazı satırları bu uzunlukta paragraflarda toplanır (altyazılarda paragraf yoktur)."""


class UnsupportedFileError(UserFacingError, ValueError):
    pass


class UnreadableFileError(UserFacingError, ValueError):
    """Dosya türü destekleniyor ama içeriği açılamadı (bozuk ya da uzantısı yanlış)."""


@dataclass
class Page:
    text: str
    page: int | None  # PDF sayfa ya da slayt numarası (1'den başlar); diğerlerinde None


def extract_pages(path: Path) -> list[Page]:
    if path.suffix.lower() not in SUPPORTED_SUFFIXES:
        raise UnsupportedFileError(
            f"desteklenmeyen dosya türü: {path.name} (desteklenen: {sorted(SUPPORTED_SUFFIXES)})"
        )
    try:
        pages = _extract(path)
    except Exception as e:
        raise UnreadableFileError(f"dosya okunamadı: {path.name}") from e
    return [p for p in pages if p.text.strip()]


def _extract(path: Path) -> list[Page]:
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        reader = PdfReader(path)
        pages = [Page(p.extract_text() or "", i + 1) for i, p in enumerate(reader.pages)]
    elif suffix == ".pptx":
        pages = _pptx_pages(path)
    elif suffix == ".docx":
        pages = [Page(_docx_text(path), None)]
    elif suffix in HTML_SUFFIXES:
        pages = [Page(_html_text(path.read_bytes()), None)]
    elif suffix in TRANSCRIPT_SUFFIXES:
        pages = [Page(transcript_text(_read_text(path)), None)]
    else:
        pages = [Page(_read_text(path), None)]
    return pages


def source_kind(path: Path) -> str:
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        return "pdf"
    if suffix == ".pptx":
        return "slides"
    if suffix in TRANSCRIPT_SUFFIXES:
        return "transcript"
    if suffix in HTML_SUFFIXES:
        return "web"
    return "text"


def _read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8-sig", errors="replace")


# --- Altyazı (.vtt, .srt) ---------------------------------------------------------------

_TIMING = re.compile(r"-->")
_TAG = re.compile(r"<[^>]+>")


def transcript_text(raw: str) -> str:
    """Zaman damgalarını, sıra numaralarını, başlıkları ve biçim etiketlerini atar; art arda
    tekrarlanan satırları (otomatik altyazılarda sık) bir kez tutar. Satırlar paragraflarda
    toplanır."""
    lines: list[str] = []
    skipping_block = False
    for line in raw.replace("\r\n", "\n").split("\n"):
        line = line.strip()
        if not line:
            skipping_block = False
            continue
        if skipping_block:
            continue
        if line.startswith(("WEBVTT", "NOTE", "STYLE", "REGION")):
            skipping_block = True  # başlık ve not blokları boş satıra kadar sürer
            continue
        if _TIMING.search(line) or line.isdigit():
            continue
        text = re.sub(r"\s+", " ", _TAG.sub("", line)).strip()
        if text and (not lines or lines[-1] != text):
            lines.append(text)
    paragraphs: list[str] = []
    buf = ""
    for text in lines:
        buf = f"{buf} {text}" if buf else text
        if len(buf) >= TRANSCRIPT_PARAGRAPH_CHARS:
            paragraphs.append(buf)
            buf = ""
    if buf:
        paragraphs.append(buf)
    return "\n\n".join(paragraphs)


# --- Word (.docx) -----------------------------------------------------------------------


def _docx_text(path: Path) -> str:
    """Paragraflar ve tablolar belgedeki sırasıyla; tablo satırında hücreler " | " ile ayrılır."""
    from docx import Document
    from docx.table import Table

    parts: list[str] = []
    for block in Document(str(path)).iter_inner_content():
        if isinstance(block, Table):
            rows = [" | ".join(c.text.strip() for c in row.cells) for row in block.rows]
            parts.append("\n".join(r for r in rows if r.strip(" |")))
        else:
            parts.append(block.text.strip())
    return "\n\n".join(p for p in parts if p)


# --- PowerPoint (.pptx) -----------------------------------------------------------------


def _pptx_pages(path: Path) -> list[Page]:
    """Her slayt bir sayfa: başlık, metin kutuları, tablolar ve konuşmacı notları."""
    from pptx import Presentation

    pages = []
    for n, slide in enumerate(Presentation(str(path)).slides, start=1):
        parts = [t for shape in slide.shapes for t in _shape_texts(shape)]
        if slide.has_notes_slide:
            notes = slide.notes_slide.notes_text_frame
            if notes is not None and notes.text.strip():
                parts.append(notes.text.strip())
        pages.append(Page("\n\n".join(parts), n))
    return pages


def _shape_texts(shape) -> list[str]:
    from pptx.enum.shapes import MSO_SHAPE_TYPE

    if shape.shape_type == MSO_SHAPE_TYPE.GROUP:
        return [t for s in shape.shapes for t in _shape_texts(s)]
    if getattr(shape, "has_table", False) and shape.has_table:
        rows = [" | ".join(c.text.strip() for c in row.cells) for row in shape.table.rows]
        text = "\n".join(r for r in rows if r.strip(" |"))
        return [text] if text else []
    if getattr(shape, "has_text_frame", False) and shape.has_text_frame:
        text = shape.text_frame.text.strip()
        return [text] if text else []
    return []


# --- HTML -------------------------------------------------------------------------------


def html_title(data: bytes) -> str | None:
    """Sayfanın başlığı (Mod B'de kaynak adı olarak); bulunamazsa None."""
    import trafilatura

    meta = trafilatura.extract_metadata(data)
    title = (meta.title or "").strip() if meta else ""
    return title or None


def _html_text(data: bytes) -> str:
    """Sayfanın ana metni (menü, reklam ve alt bilgi atılır). Web bağlantıları da bunu kullanır."""
    import trafilatura

    text = trafilatura.extract(data, include_tables=True, include_comments=False) or ""
    return "\n\n".join(line.strip() for line in text.split("\n") if line.strip())
