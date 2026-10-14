"""Anahtarsız geliştirme için TTS: konuşma süresi kadar sessiz bir WAV üretir.
Süre kelime sayısından hesaplanır (`settings.words_per_second`)."""

import io
import wave

from tutor.config import settings

from .base import TTSClient, TTSResult

SAMPLE_RATE = 16000


def silent_wav(duration_ms: int) -> bytes:
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SAMPLE_RATE)
        w.writeframes(b"\x00\x00" * (SAMPLE_RATE * duration_ms // 1000))
    return buf.getvalue()


class MockTTSClient(TTSClient):
    provider = "mock"

    async def synthesize(self, text: str, *, voice: str, language: str) -> TTSResult:
        duration_ms = max(300, int(len(text.split()) / settings.words_per_second * 1000))
        return TTSResult(audio=silent_wav(duration_ms), extension="wav", duration_ms=duration_ms)
