"""Metni paragraf sınırlarına saygı göstererek parçalara ayırır."""

import re

from .extract import Page

TARGET_CHARS = 1000
MAX_CHARS = 1600


def split_pages(pages: list[Page]) -> list[tuple[str, int | None]]:
    """(parça metni, sayfa) listesi döndürür. Parçalar sayfa sınırını aşmaz."""
    chunks: list[tuple[str, int | None]] = []
    for page in pages:
        buf = ""
        for para in _paragraphs(page.text):
            if buf and len(buf) + len(para) + 1 > TARGET_CHARS:
                chunks.append((buf, page.page))
                buf = ""
            if len(para) > MAX_CHARS:
                chunks.extend((piece, page.page) for piece in _split_long(para))
                continue
            buf = f"{buf}\n{para}" if buf else para
        if buf:
            chunks.append((buf, page.page))
    return chunks


def _paragraphs(text: str) -> list[str]:
    text = text.replace("\r\n", "\n")
    parts = re.split(r"\n\s*\n", text)
    return [re.sub(r"[ \t]+", " ", p).strip() for p in parts if p.strip()]


def _split_long(text: str) -> list[str]:
    """Çok uzun paragrafı cümle sınırlarından böler."""
    sentences = re.split(r"(?<=[.!?…])\s+", text)
    out, buf = [], ""
    for s in sentences:
        if buf and len(buf) + len(s) + 1 > TARGET_CHARS:
            out.append(buf)
            buf = ""
        buf = f"{buf} {s}" if buf else s
        while len(buf) > MAX_CHARS:  # cümle sınırı olmayan çok uzun metin
            out.append(buf[:MAX_CHARS])
            buf = buf[MAX_CHARS:]
    if buf:
        out.append(buf)
    return out
