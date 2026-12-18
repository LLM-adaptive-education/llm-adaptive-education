import httpx
import pytest

from tutor.api.main import app
from tutor.config import settings
from tutor.jobs import InProcessJobQueue
from tutor.pipeline.media import MediaBuilder
from tutor.providers.image import ImageClient
from tutor.providers.tts import (
    MockTTSClient,
    estimate_word_timings,
    get_tts_client,
    normalize,
    resolve_voice,
    visemes_from_words,
)
from tutor.providers.tts.evren import EvrenTTSClient, wav_duration_ms
from tutor.providers.tts.mock import silent_wav
from tutor.providers.tts.openai_tts import OpenAITTSClient
from tutor.providers.tts.visemes import letter_viseme
from tutor.schemas import BuiltLesson, Lesson


@pytest.fixture(autouse=True)
def tmp_runs(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "runs_dir", tmp_path)
    app.state.queue = InProcessJobQueue()


def test_turkish_letter_visemes():
    assert [letter_viseme(c) for c in "Iİöüm,"] == ["I", "I", "O", "U", "MBP", None]


def test_estimated_timings_and_visemes():
    words = estimate_word_timings("Merhaba Ece", 1000)
    assert words[0].start_ms == 0 and words[-1].end_ms <= 1000
    assert words[0].end_ms > words[1].end_ms - words[1].start_ms  # uzun kelime daha uzun
    visemes = visemes_from_words(words)
    assert visemes[0].viseme == "MBP" and visemes[-1].viseme == "rest"
    starts = [v.start_ms for v in visemes]
    assert starts == sorted(starts)
    assert all(a.viseme != b.viseme for a, b in zip(visemes, visemes[1:], strict=False))


class CountingTTS(MockTTSClient):
    calls = 0

    async def synthesize(self, text, *, voice, language):
        CountingTTS.calls += 1
        return await super().synthesize(text, voice=voice, language=language)


class BrokenImages(ImageClient):
    provider = "broken"

    async def generate(self, prompt):
        raise RuntimeError("servis yok")


async def test_build_lesson_writes_assets_and_uses_cache(example, tmp_path):
    lesson = Lesson.model_validate(example("lesson"))
    steps_with_say = sum(1 for s in lesson.segments for sc in s.scenes for st in sc.steps if st.say)
    CountingTTS.calls = 0
    built = await MediaBuilder(tmp_path / "r1", tts=CountingTTS()).build_lesson(lesson)
    assert isinstance(built, BuiltLesson) and CountingTTS.calls == steps_with_say
    for seg in built.segments:
        for sc in seg.scenes:
            for st in sc.steps:
                if st.audio:
                    assert (tmp_path / "r1" / st.audio.src).is_file() and st.audio.visemes
    await MediaBuilder(tmp_path / "r2", tts=CountingTTS()).build_lesson(lesson)
    assert CountingTTS.calls == steps_with_say  # ikinci ders cache'ten


async def test_image_failure_falls_back_to_placeholder(example, tmp_path):
    lesson = Lesson.model_validate(example("lesson"))
    built = await MediaBuilder(tmp_path / "r", images=BrokenImages()).build_lesson(lesson)
    image = built.segments[1].scenes[0].initial[1]
    assert image.src and (tmp_path / "r" / image.src).read_bytes().startswith(b"<svg")


@pytest.fixture
async def client():
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as c:
        yield c


async def test_example_lesson_api(client):
    job = (await client.post("/lessons/example")).json()
    stream = (await client.get(f"/jobs/{job['id']}/events")).text
    assert stream.count("event: segment_ready") == 2 and "event: done" in stream
    seg = (await client.get(f"/lessons/{job['id']}/segments/0")).json()
    src = seg["scenes"][0]["steps"][0]["audio"]["src"]
    audio = await client.get(f"/lessons/{job['id']}/{src}")
    assert audio.status_code == 200 and audio.content[:4] == b"RIFF"
    lesson = (await client.get(f"/lessons/{job['id']}")).json()
    BuiltLesson.model_validate(lesson)
    assert (await client.get(f"/lessons/{job['id']}/assets/..%2F00_input.json")).status_code == 404
    assert (await client.get(f"/lessons/{job['id']}/segments/9")).status_code == 409


def test_evren_tts_factory_needs_key(monkeypatch):
    assert isinstance(get_tts_client("evren"), MockTTSClient)
    monkeypatch.setattr(settings, "evren_api_key", "test-anahtari")
    assert isinstance(get_tts_client("evren"), EvrenTTSClient)


async def test_evren_tts_reads_duration_from_wav(monkeypatch):
    client = EvrenTTSClient("k", "https://evren.invalid/v1", "voxcpm2")
    sent = {}

    async def create(**kwargs):
        sent.update(kwargs)
        return type("Response", (), {"content": silent_wav(1500)})()

    monkeypatch.setattr(client._client.audio.speech, "create", create)
    result = await client.synthesize("Merhaba Ece", voice="default", language="tr")
    assert result.extension == "wav" and result.duration_ms == 1500
    assert sent == {
        "model": "voxcpm2",
        "voice": "default",
        "input": "Merhaba Ece",
        "response_format": "wav",
    }
    words, visemes = normalize("Merhaba Ece", result)
    assert words[-1].end_ms <= 1500 and visemes
    assert "voxcpm2" in client.cache_key_parts("default", "tr")


def test_openai_tts_factory_needs_key(monkeypatch):
    assert isinstance(get_tts_client("openai"), MockTTSClient)
    monkeypatch.setattr(settings, "openai_api_key", "test-anahtari")
    assert isinstance(get_tts_client("openai"), OpenAITTSClient)
    with pytest.raises(ValueError):
        get_tts_client("yok")


async def test_openai_tts_wraps_pcm_in_wav(monkeypatch):
    client = OpenAITTSClient("k", "gpt-4o-mini-tts", instructions="Sakin bir öğretmen gibi oku.")
    sent = {}

    async def create(**kwargs):
        sent.update(kwargs)
        return type("Response", (), {"content": b"\x00\x00" * 24000 * 2})()  # 2 sn PCM

    monkeypatch.setattr(client._client.audio.speech, "create", create)
    result = await client.synthesize("Merhaba Ece", voice="marin", language="tr")
    assert result.extension == "wav" and result.duration_ms == 2000
    assert result.audio[:4] == b"RIFF" and wav_duration_ms(result.audio) == 2000
    assert sent == {
        "model": "gpt-4o-mini-tts",
        "voice": "marin",
        "input": "Merhaba Ece",
        "response_format": "pcm",
        "instructions": "Sakin bir öğretmen gibi oku.",
    }
    assert client.cache_key_parts("marin", "tr") != client.cache_key_parts("cedar", "tr")


async def test_openai_tts_omits_empty_instructions(monkeypatch):
    client = OpenAITTSClient("k", "tts-1")
    sent = {}

    async def create(**kwargs):
        sent.update(kwargs)
        return type("Response", (), {"content": b""})()

    monkeypatch.setattr(client._client.audio.speech, "create", create)
    await client.synthesize("Merhaba", voice="alloy", language="tr")
    assert "instructions" not in sent


def test_voice_follows_provider_and_avatar(monkeypatch):
    assert resolve_voice("openai", "female") == "marin"
    assert resolve_voice("openai", "male") == "cedar"
    assert resolve_voice("openai", "robot") == "marin"  # eşlemede yok → varsayılan
    assert resolve_voice("evren", "male") == "default"
    assert resolve_voice("bilinmeyen") == "default"
    monkeypatch.setattr(settings, "tts_voice", "nova")  # ayar dosyayı ezer
    assert resolve_voice("openai", "male") == "nova"


async def test_media_builder_voice_per_avatar(example, tmp_path):
    lesson = Lesson.model_validate(example("lesson"))
    voices = []

    class OpenAILike(MockTTSClient):
        provider = "openai"

        async def synthesize(self, text, *, voice, language):
            voices.append(voice)
            return await super().synthesize(text, voice=voice, language=language)

    seg = lesson.segments[0]
    for avatar in ("female", "male"):
        builder = MediaBuilder(tmp_path / avatar, tts=OpenAILike(), avatar_id=avatar)
        await builder.build_segment(seg, "tr")
    assert set(voices) == {"marin", "cedar"}  # avatar başka → ses ve cache anahtarı başka
