"""TTS sağlayıcı katmanı. Varsayılan gerçek sağlayıcı EVREN `voxcpm2`; OpenAI de seçilebilir
(`TTS_PROVIDER=openai`; bkz. docs/tts_arastirmasi.md). Anahtar yoksa mock kullanılır.
Ses avatara göre `voices.json` dosyasından seçilir (`resolve_voice`)."""

from tutor.config import settings

from .base import TTSClient, TTSResult, estimate_word_timings, normalize
from .mock import MockTTSClient
from .visemes import VISEMES, visemes_from_words
from .voices import resolve_voice

PROVIDERS = ("mock", "evren", "openai")


def get_tts_client(provider: str = "mock") -> TTSClient:
    if provider == "evren" and settings.evren_api_key:
        from .evren import EvrenTTSClient

        return EvrenTTSClient(
            settings.evren_api_key, settings.evren_base_url, settings.evren_tts_model
        )
    if provider == "openai" and settings.openai_api_key:
        from .openai_tts import OpenAITTSClient

        return OpenAITTSClient(
            settings.openai_api_key, settings.openai_tts_model, settings.openai_tts_instructions
        )
    if provider in PROVIDERS:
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
    "resolve_voice",
    "visemes_from_words",
]
