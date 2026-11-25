"""Mod B: web araştırması (arama → sayfa indirme → kaynak dosyaları). Ağa çıkılmaz."""

import httpx
import pytest
from google.genai import types

from tutor.config import settings
from tutor.pipeline.ingest import ingest_files
from tutor.pipeline.research import ResearchError, research
from tutor.providers.llm import FoundSource, LLMError, MockLLMClient
from tutor.providers.llm.base import LLMUsage
from tutor.providers.llm.gemini_client import GeminiClient
from tutor.providers.web import FetchedPage, FetchError, HttpWebFetcher, WebFetcher

LONG = "Fotosentez bitkilerin ışık enerjisiyle glikoz üretmesidir. " * 20


def html(title: str, body: str = LONG) -> bytes:
    return (
        f"<html><head><title>{title}</title></head><body><article><h1>{title}</h1>"
        f"<p>{body}</p><p>{body}</p></article></body></html>"
    ).encode()


class FakeSearch(MockLLMClient):
    def __init__(self, found: list[FoundSource] | Exception) -> None:
        super().__init__()
        self.found = found

    async def _search(self, *, system, user, model):
        if isinstance(self.found, Exception):
            raise self.found
        return self.found, LLMUsage()


class FakeFetcher(WebFetcher):
    def __init__(self, pages: dict[str, FetchedPage | Exception]) -> None:
        self.pages = pages

    async def fetch(self, url: str) -> FetchedPage:
        page = self.pages[url]
        if isinstance(page, Exception):
            raise page
        return page


async def test_mock_research_runs_without_network(tmp_path):
    files, log = await research("Fotosentez", "tr", tmp_path)
    assert len(files) == 3 and log.provider == "mock" and log.found == 3
    assert all(f.uri and f.uri.startswith("https://mock.invalid/") for f in files)
    assert all(p.status == "used" for p in log.pages)
    index = ingest_files("Fotosentez", files, mode="B")
    assert index.mode == "B" and {s.kind for s in index.sources} == {"web"}
    assert index.sources[0].title == "Sahte kaynak 1"  # sayfanın <title>'ı
    assert index.sources[0].accessed_at is not None


async def test_pages_are_filtered_and_reasons_recorded(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "research_max_sources", 2)
    found = [FoundSource(f"https://g.example/r{n}", f"site{n}.example") for n in range(1, 8)]
    fetcher = FakeFetcher(
        {
            "https://g.example/r1": FetchError("HTTPStatusError: 403"),
            "https://g.example/r2": FetchedPage("https://a.example/x", "image/png", b"\x89PNG"),
            "https://g.example/r3": FetchedPage(
                "https://b.example/", "text/html", html("Kısa", "az")
            ),
            "https://g.example/r4": FetchedPage("https://c.example/", "text/html", html("Birinci")),
            "https://g.example/r5": FetchedPage("https://c.example/", "text/html", html("Birinci")),
            "https://g.example/r6": FetchedPage("https://d.example/", "", html("İkinci")),
            "https://g.example/r7": FetchedPage("https://e.example/", "text/html", html("Üçüncü")),
        }
    )
    files, log = await research(
        "Fotosentez", "tr", tmp_path, client=FakeSearch(found), fetcher=fetcher
    )
    assert [f.uri for f in files] == ["https://c.example/", "https://d.example/"]
    assert [f.title for f in files] == ["Birinci", "İkinci"]
    notes = [p.note or "" for p in log.pages]
    assert notes[0].startswith("indirilemedi")
    assert notes[1].startswith("desteklenmeyen içerik türü: image/png")
    assert notes[2].startswith("metin çok kısa")
    assert notes[4] == "aynı sayfa daha önce alındı"
    assert notes[6] == "kaynak sınırına ulaşıldı"
    assert sorted(p.name for p in (tmp_path / "web").iterdir()) == [
        "01",
        "02",
    ]  # atlananlar silinir


async def test_no_usable_page_raises_with_log(tmp_path):
    found = [FoundSource("https://g.example/r1", "x")]
    fetcher = FakeFetcher({"https://g.example/r1": FetchError("ConnectTimeout")})
    with pytest.raises(ResearchError, match="kullanılabilir kaynak bulunamadı") as e:
        await research("Fotosentez", "tr", tmp_path, client=FakeSearch(found), fetcher=fetcher)
    assert e.value.log is not None and e.value.log.pages[0].status == "skipped"


async def test_search_failure_is_user_facing(tmp_path):
    client = FakeSearch(LLMError("gemini sağlayıcısı web aramasını desteklemiyor"))
    with pytest.raises(ResearchError, match="web araması yapılamadı"):
        await research("Fotosentez", "tr", tmp_path, client=client, fetcher=FakeFetcher({}))


async def test_providers_without_search_raise_llm_error():
    from tutor.providers.llm import LLMClient

    class NoSearch(LLMClient):
        provider = "nosearch"

        async def _generate(self, **kwargs):  # pragma: no cover
            raise NotImplementedError

    with pytest.raises(LLMError, match="web aramasını desteklemiyor"):
        await NoSearch().search(prompt_id="p", system="s", user="u", model="m")


async def test_gemini_search_takes_urls_from_grounding_metadata():
    """Metin cevabındaki adres değil, kaynak listesindekiler kullanılır; tekrarlar atılır."""
    response = types.GenerateContentResponse.model_validate(
        {
            "candidates": [
                {
                    "content": {"parts": [{"text": "Kaynak: https://uydurma.example/"}]},
                    "grounding_metadata": {
                        "web_search_queries": ["fotosentez konu anlatımı"],
                        "grounding_chunks": [
                            {"web": {"uri": "https://redirect.example/a", "title": "a.org"}},
                            {"web": {"uri": "https://redirect.example/a", "title": "a.org"}},
                            {"web": {"uri": "https://redirect.example/b", "title": "b.org"}},
                        ],
                    },
                }
            ],
            "usage_metadata": {"prompt_token_count": 40, "candidates_token_count": 300},
        }
    )

    class Models:
        async def generate_content(self, **kwargs):
            tools = kwargs["config"].tools
            assert tools and tools[0].google_search is not None
            assert kwargs["config"].response_json_schema is None  # araçla birlikte kullanılamaz
            return response

    client = GeminiClient.__new__(GeminiClient)
    client._client = type("C", (), {"aio": type("A", (), {"models": Models()})()})()
    found, usage = await client._search(system="s", user="u", model="gemini-2.5-flash")
    assert [(f.url, f.title) for f in found] == [
        ("https://redirect.example/a", "a.org"),
        ("https://redirect.example/b", "b.org"),
    ]
    assert usage.input_tokens == 40


async def test_http_fetcher_follows_redirects_and_limits_size(monkeypatch):
    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/redirect":
            return httpx.Response(302, headers={"location": "https://site.example/page"})
        if request.url.path == "/page":
            return httpx.Response(
                200, headers={"content-type": "text/html; charset=utf-8"}, content=b"<p>ok</p>"
            )
        if request.url.path == "/big":
            return httpx.Response(200, content=b"x" * 2048)
        return httpx.Response(404)

    fetcher = HttpWebFetcher(transport=httpx.MockTransport(handler))
    page = await fetcher.fetch("https://g.example/redirect")
    assert page.url == "https://site.example/page" and page.content_type == "text/html"
    with pytest.raises(FetchError, match="404"):
        await fetcher.fetch("https://g.example/missing")
    monkeypatch.setattr(settings, "research_max_page_bytes", 1024)
    with pytest.raises(FetchError, match="bayttan büyük"):
        await fetcher.fetch("https://g.example/big")
