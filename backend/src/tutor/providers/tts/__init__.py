"""TTS sağlayıcı katmanı. Gerçek sağlayıcılar Faz 0 denemesinden sonra eklenecek
(bkz. docs/tts_arastirmasi.md)."""

from .base import TTSClient, TTSResult, estimate_word_timings, normalize
from .mock import MockTTSClient
from .visemes import VISEMES, visemes_from_words


def get_tts_client(provider: str = "mock") -> TTSClient:
    if provider == "mock":
        return MockTTSClient()
    raise ValueError(f"TTS sağlayıcısı henüz eklenmedi: {provider}")


__all__ = [
    "VISEMES",
    "MockTTSClient",
    "TTSClient",
    "TTSResult",
    "estimate_word_timings",
    "get_tts_client",
    "normalize",
    "visemes_from_words",
]
