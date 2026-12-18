"""OpenAI TTS istemcisi (`gpt-4o-mini-tts` ve benzerleri), `/v1/audio/speech` uç noktası.

Yalnızca ses döndürür; kelime zamanlaması ve viseme `normalize` ile tahmin edilir. Ses ham
PCM olarak istenir (24 kHz, 16 bit, mono) ve WAV'a burada sarılır: süre bayt sayısından kesin
hesaplanır, sağlayıcının WAV başlığına güvenmek gerekmez. Sesler sabittir (aynı `voice` hep
aynı sesle okur); avatara göre ses eşlemesi `voices.json` dosyasındadır."""

import io
import wave

from openai import AsyncOpenAI

from .base import TTSClient, TTSResult

PCM_RATE = 24000
PCM_WIDTH = 2  # bayt / örnek


def pcm_to_wav(pcm: bytes, rate: int = PCM_RATE) -> bytes:
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(PCM_WIDTH)
        w.setframerate(rate)
        w.writeframes(pcm)
    return buf.getvalue()


class OpenAITTSClient(TTSClient):
    provider = "openai"

    def __init__(self, api_key: str, model: str, instructions: str = "") -> None:
        self._client = AsyncOpenAI(api_key=api_key, timeout=120)
        self._model = model
        self._instructions = instructions

    async def synthesize(self, text: str, *, voice: str, language: str) -> TTSResult:
        kwargs = {"model": self._model, "voice": voice, "input": text, "response_format": "pcm"}
        if self._instructions:  # ton talimatı; yalnızca destekleyen modellere verilmeli
            kwargs["instructions"] = self._instructions
        response = await self._client.audio.speech.create(**kwargs)
        pcm = response.content
        duration_ms = int(len(pcm) / (PCM_RATE * PCM_WIDTH) * 1000)
        return TTSResult(audio=pcm_to_wav(pcm), extension="wav", duration_ms=duration_ms)

    def cache_key_parts(self, voice: str, language: str) -> tuple[str, ...]:
        return (self.provider, self._model, self._instructions, voice, language)
