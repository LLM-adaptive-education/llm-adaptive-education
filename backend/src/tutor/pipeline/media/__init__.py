"""Medya aşaması: `Lesson` → `BuiltLesson`.

- Her seslendirmenin sesi TTS ile üretilir (ses avatara göre seçilir); kelime zamanlamaları
  ve viseme'ler normalize edilir.
- Her `image_prompt` için görsel üretilir.
- Dosyalar `runs/<id>/assets/` altına yazılır; yolları ders JSON'una eklenir.
- Aynı içerik bir daha üretilmez: `runs/cache/` altında içerik hash'iyle cache'lenir.
- Görsel üretimi başarısız olursa nesne yer tutucuyla kalır, ders durmaz (Mimari kararlar 7).
"""

import asyncio
import hashlib
from pathlib import Path

from tutor.config import settings
from tutor.providers.image import STYLE, ImageClient, get_image_client
from tutor.providers.tts import TTSClient, get_tts_client, normalize, resolve_voice
from tutor.schemas import BuiltLesson, ImageObject, Lesson, Segment, StepAudio

MAX_PARALLEL = 4


def _hash(*parts: str) -> str:
    return hashlib.sha256("|".join(parts).encode()).hexdigest()[:16]


class MediaBuilder:
    def __init__(
        self,
        run_dir: Path,
        tts: TTSClient | None = None,
        images: ImageClient | None = None,
        voice: str | None = None,
        avatar_id: str | None = None,
    ) -> None:
        """`voice` verilmezse ses sağlayıcıya ve avatara göre seçilir (`resolve_voice`)."""
        self.assets = run_dir / "assets"
        self.assets.mkdir(parents=True, exist_ok=True)
        self.cache = settings.runs_dir / "cache"
        self.cache.mkdir(parents=True, exist_ok=True)
        self.tts = tts or get_tts_client(settings.tts_provider)
        self.images = images or get_image_client(settings.image_provider)
        self.voice = voice or resolve_voice(self.tts.provider, avatar_id)
        self._limit = asyncio.Semaphore(MAX_PARALLEL)

    async def build_segment(self, segment: Segment, language: str) -> Segment:
        """Tek segmentin medyasını üretir (segmentler hazır oldukça oynatılabilsin diye)."""
        seg = segment.model_copy(deep=True)
        jobs = []
        for scene in seg.scenes:
            for i, step in enumerate(scene.steps):
                if step.say is not None:
                    jobs.append(self._audio(step, f"{scene.id}_{i:02d}", language))
            for obj in scene.objects():
                if isinstance(obj, ImageObject) and not obj.src:
                    jobs.append(self._image(obj))
        await asyncio.gather(*jobs)
        return seg

    async def build_lesson(self, lesson: Lesson) -> BuiltLesson:
        segments = [await self.build_segment(s, lesson.language) for s in lesson.segments]
        return BuiltLesson.model_validate(
            lesson.model_copy(update={"segments": segments}).model_dump()
        )

    async def _audio(self, step, name: str, language: str) -> None:
        text = step.say.spoken
        key = _hash(*self.tts.cache_key_parts(self.voice, language), text)
        async with self._limit:
            cached = next(self.cache.glob(f"tts_{key}.*"), None)
            if cached is None:
                result = await self.tts.synthesize(text, voice=self.voice, language=language)
                words, visemes = normalize(text, result)
                cached = self.cache / f"tts_{key}.{result.extension}"
                _write_atomic(cached, result.audio)
                meta = StepAudio(
                    src="", duration_ms=result.duration_ms, words=words, visemes=visemes
                )
                _write_atomic(self.cache / f"ttsmeta_{key}.json", meta.model_dump_json().encode())
        meta = StepAudio.model_validate_json((self.cache / f"ttsmeta_{key}.json").read_text())
        target = self.assets / f"{name}{cached.suffix}"
        target.write_bytes(cached.read_bytes())
        step.audio = meta.model_copy(update={"src": f"assets/{target.name}"})

    async def _image(self, obj: ImageObject) -> None:
        key = _hash(self.images.provider, STYLE, obj.image_prompt)
        async with self._limit:
            cached = next(self.cache.glob(f"img_{key}.*"), None)
            if cached is None:
                try:
                    result = await self.images.generate(f"{obj.image_prompt}. {STYLE}")
                except Exception:  # görsel olmadan da ders oynar
                    result = await get_image_client("mock").generate(obj.alt)
                cached = self.cache / f"img_{key}.{result.extension}"
                _write_atomic(cached, result.data)
        target = self.assets / f"{obj.id}_{key[:6]}{cached.suffix}"
        target.write_bytes(cached.read_bytes())
        obj.src = f"assets/{target.name}"


def _write_atomic(path: Path, data: bytes) -> None:
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_bytes(data)
    tmp.replace(path)


__all__ = ["MediaBuilder"]
