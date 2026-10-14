"""Sağlayıcıdan bağımsız TTS arayüzü. Sağlayıcı kelime zamanlaması vermiyorsa forced
alignment (ileride) ya da tahmin, viseme vermiyorsa Türkçe harf kuralı kullanılır; böylece
avatar her sağlayıcıda aynı normalize veriyi alır."""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field

from tutor.schemas import VisemeEvent, WordTiming

from .visemes import visemes_from_words


@dataclass
class TTSResult:
    audio: bytes
    extension: str  # "wav", "mp3"
    duration_ms: int
    words: list[WordTiming] | None = None
    visemes: list[VisemeEvent] | None = None
    extra: dict = field(default_factory=dict)


class TTSClient(ABC):
    provider: str = ""

    @abstractmethod
    async def synthesize(self, text: str, *, voice: str, language: str) -> TTSResult: ...

    def cache_key_parts(self, voice: str, language: str) -> tuple[str, ...]:
        return (self.provider, voice, language)


def estimate_word_timings(text: str, duration_ms: int) -> list[WordTiming]:
    """Zamanlama vermeyen sağlayıcılar için yedek: süreyi kelime uzunluklarıyla orantılı böler."""
    words = text.split()
    if not words:
        return []
    weights = [len(w) + 1 for w in words]
    total = sum(weights)
    out, t = [], 0.0
    for w, weight in zip(words, weights, strict=True):
        span = duration_ms * weight / total
        out.append(WordTiming(word=w, start_ms=int(t), end_ms=int(t + span)))
        t += span
    return out


def normalize(text: str, result: TTSResult) -> tuple[list[WordTiming], list[VisemeEvent]]:
    words = result.words or estimate_word_timings(text, result.duration_ms)
    visemes = result.visemes or visemes_from_words(words)
    return words, visemes
