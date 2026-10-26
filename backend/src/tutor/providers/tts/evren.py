"""EVREN (SSYZ) TTS istemcisi: `voxcpm2`, OpenAI uyumlu `/v1/audio/speech` uç noktası.

Yalnızca ses döndürür; kelime zamanlaması ve viseme vermez. Bunlar `normalize` ile ses
süresinden tahmin edilir (forced alignment eklenene kadar). Süre WAV başlığından okunur."""

import io
import wave

from openai import AsyncOpenAI

from .base import TTSClient, TTSResult


def wav_duration_ms(data: bytes) -> int:
    with wave.open(io.BytesIO(data)) as w:
        return int(w.getnframes() / w.getframerate() * 1000)


class EvrenTTSClient(TTSClient):
    provider = "evren"

    def __init__(self, api_key: str, base_url: str, model: str) -> None:
        self._client = AsyncOpenAI(api_key=api_key, base_url=base_url, timeout=120)
        self._model = model

    async def synthesize(self, text: str, *, voice: str, language: str) -> TTSResult:
        response = await self._client.audio.speech.create(
            model=self._model, voice=voice, input=text, response_format="wav"
        )
        audio = response.content
        return TTSResult(audio=audio, extension="wav", duration_ms=wav_duration_ms(audio))

    def cache_key_parts(self, voice: str, language: str) -> tuple[str, ...]:
        return (self.provider, self._model, voice, language)
