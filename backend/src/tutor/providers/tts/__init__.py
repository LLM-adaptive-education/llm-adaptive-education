"""TTS sağlayıcı katmanı. Varsayılan gerçek sağlayıcı EVREN `voxcpm2`
(bkz. docs/tts_arastirmasi.md). Anahtar yoksa mock kullanılır."""

from tutor.config import settings

from .base import TTSClient, TTSResult, estimate_word_timings, normalize
from .mock import MockTTSClient
from .visemes import VISEMES, visemes_from_words


def get_tts_client(provider: str = "mock") -> TTSClient:
    if provider == "evren" and settings.evren_api_key:
        from .evren import EvrenTTSClient

        return EvrenTTSClient(
            settings.evren_api_key, settings.evren_base_url, settings.evren_tts_model
        )
    if provider in ("mock", "evren"):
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
