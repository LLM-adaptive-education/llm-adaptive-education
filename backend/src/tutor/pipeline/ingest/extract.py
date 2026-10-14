"""Yüklenen dosyalardan metin çıkarma. Her sayfa (ya da düz metin dosyasının tamamı) bir
`Page` olur; parçalama bundan sonra yapılır."""

from dataclasses import dataclass
from pathlib import Path

from pypdf import PdfReader

TEXT_SUFFIXES = {".txt", ".md", ".vtt", ".srt"}
SUPPORTED_SUFFIXES = TEXT_SUFFIXES | {".pdf"}


class UnsupportedFileError(ValueError):
    pass


@dataclass
class Page:
    text: str
    page: int | None  # PDF sayfa numarası (1'den başlar); düz metinde None


def extract_pages(path: Path) -> list[Page]:
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        reader = PdfReader(path)
        pages = [Page(p.extract_text() or "", i + 1) for i, p in enumerate(reader.pages)]
    elif suffix in TEXT_SUFFIXES:
        pages = [Page(path.read_text(encoding="utf-8", errors="replace"), None)]
    else:
        raise UnsupportedFileError(
            f"desteklenmeyen dosya türü: {path.name} (desteklenen: {sorted(SUPPORTED_SUFFIXES)})"
        )
    return [p for p in pages if p.text.strip()]


def source_kind(path: Path) -> str:
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        return "pdf"
    if suffix in {".vtt", ".srt"}:
        return "transcript"
    return "text"
