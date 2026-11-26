"""Araştırma aşaması (Mod B): konu → web araması → sayfa indirme → kaynak dosyaları.

Prompt A (araştırma) ile sağlayıcının yerleşik arama aracı çağrılır. Kaynaklar sağlayıcının
kaynak listesinden alınır; modelin yazdığı metin kullanılmaz (Mimari kararlar 8, web araması
istisnası). Sayfalar indirilir, metni çıkmayan ya da çok kısa olanlar atlanır; kalanlar
`ingest_files(..., mode="B")` ile Mod A ile aynı hattan geçer. İlk sürümde tek arama çağrısı
yapılır; çok adımlı "kaynak yeterli mi" döngüsü sonraya bırakıldı.

Anahtarsız çalışmada (mock LLM) sayfalar da ağa çıkmadan `MockWebFetcher` ile üretilir."""

import asyncio
import re
from datetime import UTC, datetime
from pathlib import Path
from typing import Literal

from pydantic import BaseModel

from tutor.config import settings
from tutor.errors import UserFacingError
from tutor.prompts import load_prompt
from tutor.providers.llm import FoundSource, LLMClient, LLMError, MockLLMClient, get_llm_client
from tutor.providers.web import FetchedPage, FetchError, HttpWebFetcher, MockWebFetcher, WebFetcher

from ..ingest import SourceFile, extract_pages, html_title

HTML_TYPES = {"text/html", "application/xhtml+xml"}


class ResearchError(UserFacingError):
    """Araştırma kullanılabilir kaynak bulamadı ya da arama yapılamadı."""

    def __init__(self, message: str, log: "ResearchLog | None" = None) -> None:
        super().__init__(message)
        self.log = log


class PageRecord(BaseModel):
    url: str  # aramanın verdiği adres (yönlendirme olabilir)
    final_url: str | None = None
    title: str | None = None
    status: Literal["used", "skipped"]
    note: str | None = None  # atlandıysa nedeni
    file: str | None = None  # run_dir'e göre kayıtlı dosya


class ResearchLog(BaseModel):
    """`runs/<id>/00_research.json`: neyin arandığı, neyin bulunup neden kullanıldığı."""

    topic: str
    provider: str
    model: str
    prompt_id: str
    found: int
    pages: list[PageRecord]


async def research(
    topic: str,
    language: str,
    run_dir: Path,
    *,
    client: LLMClient | None = None,
    fetcher: WebFetcher | None = None,
) -> tuple[list[SourceFile], ResearchLog]:
    provider, _, model = settings.llm_research.partition(":")
    if client is not None:
        return await _research(topic, language, run_dir, client, fetcher, model)
    client = get_llm_client(provider)
    try:
        return await _research(topic, language, run_dir, client, fetcher, model)
    finally:
        await client.aclose()


async def _research(
    topic: str,
    language: str,
    run_dir: Path,
    client: LLMClient,
    fetcher: WebFetcher | None,
    model: str,
) -> tuple[list[SourceFile], ResearchLog]:
    if fetcher is None:
        fetcher = MockWebFetcher() if isinstance(client, MockLLMClient) else HttpWebFetcher()
    prompt = load_prompt("research", language)
    try:
        found = await client.search(
            prompt_id=prompt.id,
            system=prompt.system,
            user=prompt.render_user(topic=topic),
            model=model,
        )
    except LLMError as e:
        raise ResearchError("web araması yapılamadı; biraz sonra yeniden dene") from e

    pages = await asyncio.gather(*(_fetch(fetcher, f) for f in found))
    files: list[SourceFile] = []
    records: list[PageRecord] = []
    seen: set[str] = set()
    accessed_at = datetime.now(UTC)
    for f, page in zip(found, pages, strict=True):
        record = PageRecord(url=f.url, title=f.title, status="skipped")
        records.append(record)
        if isinstance(page, str):
            record.note = page
            continue
        record.final_url = page.url
        if page.url in seen:
            record.note = "aynı sayfa daha önce alındı"
            continue
        if len(files) >= settings.research_max_sources:
            record.note = "kaynak sınırına ulaşıldı"
            continue
        suffix = _suffix(page)
        if suffix is None:
            record.note = f"desteklenmeyen içerik türü: {page.content_type or 'bilinmiyor'}"
            continue
        path = run_dir / "web" / f"{len(files) + 1:02d}" / f"{_slug(page.url)}{suffix}"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(page.data)
        try:
            chars = sum(len(p.text) for p in extract_pages(path))
        except ValueError:
            chars = 0
        if chars < settings.research_min_chars:
            record.note = f"metin çok kısa ({chars} karakter)"
            path.unlink()
            path.parent.rmdir()
            continue
        title = (html_title(page.data) if suffix == ".html" else None) or f.title
        seen.add(page.url)
        record.status, record.title = "used", title
        record.file = str(path.relative_to(run_dir))
        files.append(
            SourceFile(path, title=title, uri=page.url, accessed_at=accessed_at, reason=f.reason)
        )

    log = ResearchLog(
        topic=topic,
        provider=client.provider,
        model=model,
        prompt_id=prompt.id,
        found=len(found),
        pages=records,
    )
    if not files:
        raise ResearchError("web'de bu konu için kullanılabilir kaynak bulunamadı", log)
    return files, log


async def _fetch(fetcher: WebFetcher, found: FoundSource) -> FetchedPage | str:
    """İndirilen sayfa ya da hata notu."""
    try:
        return await fetcher.fetch(found.url)
    except FetchError as e:
        return f"indirilemedi: {e}"


def _suffix(page: FetchedPage) -> str | None:
    if page.content_type in HTML_TYPES or (
        not page.content_type and page.data.lstrip()[:1] == b"<"
    ):
        return ".html"
    if page.content_type == "application/pdf" or page.data[:5] == b"%PDF-":
        return ".pdf"
    return None


def _slug(url: str) -> str:
    host_and_path = re.sub(r"^https?://", "", url).split("?")[0].strip("/")
    return re.sub(r"[^A-Za-z0-9]+", "_", host_and_path)[:60].strip("_") or "sayfa"


__all__ = ["PageRecord", "ResearchError", "ResearchLog", "research"]
