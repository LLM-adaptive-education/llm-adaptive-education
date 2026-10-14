"""Kaynak alma aşaması (Mod A). Mod B (web araştırması) Faz 2'de eklenecek."""

import re
from pathlib import Path

from tutor.schemas import Chunk, Source, SourceIndex

from .chunk import split_pages
from .extract import SUPPORTED_SUFFIXES, UnsupportedFileError, extract_pages, source_kind
from .retrieval import LexicalRetriever


class EmptySourceError(ValueError):
    pass


def ingest_files(
    topic: str, files: list[Path], *, language: str = "tr", strict_sources: bool = False
) -> SourceIndex:
    """Mod A: yüklenen dosyalardan `SourceIndex` üretir."""
    sources: list[Source] = []
    chunks: list[Chunk] = []
    for n, path in enumerate(files, start=1):
        pages = extract_pages(path)
        if not pages:
            raise EmptySourceError(f"dosyadan metin çıkarılamadı: {path.name}")
        source_id = f"src_{n:02d}"
        sources.append(Source(id=source_id, kind=source_kind(path), title=_title(path)))
        for text, page in split_pages(pages):
            chunks.append(
                Chunk(
                    id=f"ch_{len(chunks) + 1:03d}",
                    source_id=source_id,
                    order=len(chunks),
                    text=text,
                    page=page,
                )
            )
    if not chunks:
        raise EmptySourceError("kaynaklarda metin bulunamadı")
    return SourceIndex(
        topic=topic,
        language=language,
        mode="A",
        strict_sources=strict_sources,
        sources=sources,
        chunks=chunks,
    )


def _title(path: Path) -> str:
    return re.sub(r"[_\-]+", " ", path.stem).strip() or path.name


__all__ = [
    "SUPPORTED_SUFFIXES",
    "EmptySourceError",
    "LexicalRetriever",
    "UnsupportedFileError",
    "ingest_files",
]
