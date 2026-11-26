"""Kaynak alma aşaması. Mod A: PDF, Word, PowerPoint, düz metin, HTML ve altyazı dosyaları;
yapıştırılan metin API'de `.txt` dosyasına çevrilir. Mod B: araştırma aşamasının indirdiği web
sayfaları (`pipeline/research`) aynı yoldan geçer; adresleri ve erişim tarihleri kaynağa yazılır."""

import re
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from tutor.errors import UserFacingError
from tutor.schemas import Chunk, Source, SourceIndex
from tutor.schemas.source import SourceMode

from .chunk import split_pages
from .extract import (
    SUPPORTED_SUFFIXES,
    UnreadableFileError,
    UnsupportedFileError,
    extract_pages,
    html_title,
    source_kind,
)
from .retrieval import LexicalRetriever


class EmptySourceError(UserFacingError, ValueError):
    pass


@dataclass
class SourceFile:
    """Bir kaynak dosyası ve dosya adından çıkarılamayan bilgileri (Mod B: web sayfası)."""

    path: Path
    title: str | None = None
    uri: str | None = None
    accessed_at: datetime | None = None
    reason: str | None = None


def ingest_files(
    topic: str,
    files: list[Path | SourceFile],
    *,
    language: str = "tr",
    strict_sources: bool = False,
    mode: SourceMode = "A",
) -> SourceIndex:
    """Dosyalardan `SourceIndex` üretir (Mod A: yüklenenler, Mod B: indirilen web sayfaları)."""
    sources: list[Source] = []
    chunks: list[Chunk] = []
    for n, item in enumerate(files, start=1):
        f = item if isinstance(item, SourceFile) else SourceFile(item)
        pages = extract_pages(f.path)
        if not pages:
            raise EmptySourceError(f"dosyadan metin çıkarılamadı: {f.path.name}")
        source_id = f"src_{n:02d}"
        sources.append(
            Source(
                id=source_id,
                kind=source_kind(f.path),
                title=f.title or _title(f.path),
                uri=f.uri,
                accessed_at=f.accessed_at,
                reason=f.reason,
            )
        )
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
        mode=mode,
        strict_sources=strict_sources,
        sources=sources,
        chunks=chunks,
    )


def _title(path: Path) -> str:
    return re.sub(r"[_\-]+", " ", path.stem).strip() or path.name


__all__ = [
    "SUPPORTED_SUFFIXES",
    "EmptySourceError",
    "html_title",
    "LexicalRetriever",
    "SourceFile",
    "extract_pages",
    "UnreadableFileError",
    "UnsupportedFileError",
    "ingest_files",
]
