"""Web sayfası indirme (Mod B). Arama sonucundaki adresler (yönlendirme bağlantıları dahil)
izlenir, gerçek adres ve içerik döner. Metin çıkarma burada değil, kaynak alma aşamasındadır.

Mock indirici ağa çıkmaz; anahtarsız çalışma ve testler için sahte HTML sayfaları üretir."""

from abc import ABC, abstractmethod
from dataclasses import dataclass

import httpx

from tutor.config import settings

USER_AGENT = "Mozilla/5.0 (compatible; tutor-research/0.1)"


class FetchError(Exception):
    """Sayfa indirilemedi (ağ hatası, HTTP hatası, boyut sınırı)."""


@dataclass
class FetchedPage:
    url: str  # yönlendirmeler izlendikten sonraki gerçek adres
    content_type: str  # ör. "text/html", "application/pdf"
    data: bytes


class WebFetcher(ABC):
    @abstractmethod
    async def fetch(self, url: str) -> FetchedPage: ...


class HttpWebFetcher(WebFetcher):
    def __init__(self, transport: httpx.AsyncBaseTransport | None = None) -> None:
        self._transport = transport  # testlerde sahte taşıyıcı

    async def fetch(self, url: str) -> FetchedPage:
        limit = settings.research_max_page_bytes
        try:
            async with (
                httpx.AsyncClient(
                    transport=self._transport,
                    follow_redirects=True,
                    timeout=settings.research_fetch_timeout_seconds,
                    headers={"User-Agent": USER_AGENT},
                ) as client,
                client.stream("GET", url) as response,
            ):
                response.raise_for_status()
                chunks: list[bytes] = []
                size = 0
                async for chunk in response.aiter_bytes():
                    size += len(chunk)
                    if size > limit:
                        raise FetchError(f"sayfa {limit} bayttan büyük")
                    chunks.append(chunk)
                content_type = response.headers.get("content-type", "").split(";")[0].strip()
                return FetchedPage(str(response.url), content_type.lower(), b"".join(chunks))
        except httpx.HTTPError as e:
            raise FetchError(f"{type(e).__name__}: {e}") from e


class MockWebFetcher(WebFetcher):
    """Adresten türeyen, birkaç paragraflık sahte bir HTML sayfası döner."""

    async def fetch(self, url: str) -> FetchedPage:
        name = url.rstrip("/").rsplit("/", 1)[-1]
        paragraphs = "".join(
            f"<p>Sahte web kaynağı {name}, bölüm {n}. Bu paragraf anahtarsız çalışmada web "
            f"araştırmasının yerine geçer ve kaynak alma hattını sınamak için yeterince "
            f"uzun tutulmuştur; içerik kalitesi önemsizdir.</p>"
            for n in range(1, 4)
        )
        title = f"Sahte {name.replace('-', ' ')}"  # kavram adları da ayırt edilebilsin
        html = (
            f"<html><head><title>{title}</title></head><body>"
            f"<nav>Menü</nav><article><h1>{title}</h1>{paragraphs}</article></body></html>"
        )
        return FetchedPage(url, "text/html", html.encode("utf-8"))


__all__ = ["FetchError", "FetchedPage", "HttpWebFetcher", "MockWebFetcher", "WebFetcher"]
