"""Görsel üretim katmanı. LLM yalnızca `image_prompt` yazar; görseli bu istemci üretir.
Gerçek sağlayıcı Faz 2 başında seçilecek."""

import hashlib
from abc import ABC, abstractmethod
from dataclasses import dataclass
from html import escape

STYLE = "Sade, düz renkli eğitim illüstrasyonu; görselin içinde yazı ya da etiket yok."
"""Her görsel prompt'una eklenen ortak stil talimatı (P29)."""


@dataclass
class ImageResult:
    data: bytes
    extension: str  # "png", "svg"


class ImageClient(ABC):
    provider: str = ""

    @abstractmethod
    async def generate(self, prompt: str) -> ImageResult: ...


class MockImageClient(ImageClient):
    """Prompt'tan türetilen renkte, alt metni gösteren yer tutucu SVG."""

    provider = "mock"

    async def generate(self, prompt: str) -> ImageResult:
        hue = int(hashlib.sha1(prompt.encode()).hexdigest()[:4], 16) % 360
        label = escape(prompt[:60])
        svg = (
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 400">'
            f'<rect width="640" height="400" rx="16" fill="hsl({hue} 45% 88%)"/>'
            f'<text x="320" y="200" font-family="sans-serif" font-size="18" text-anchor="middle" '
            f'fill="hsl({hue} 40% 30%)">{label}</text></svg>'
        )
        return ImageResult(svg.encode(), "svg")


def get_image_client(provider: str = "mock") -> ImageClient:
    if provider == "mock":
        return MockImageClient()
    raise ValueError(f"görsel sağlayıcısı henüz eklenmedi: {provider}")


__all__ = ["STYLE", "ImageClient", "ImageResult", "MockImageClient", "get_image_client"]
