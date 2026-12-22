"""Ses seçimi: sağlayıcı ve avatara göre hangi `voice` kullanılacağı.

Öncelik: `TTS_VOICE` ayarı (doluysa her avatar için) → `voices.json` içinde sağlayıcının
`avatars` eşlemesi → sağlayıcının `default` sesi → "default". Eşleme ayrı bir dosyada durur;
yeni sağlayıcı ya da avatar eklemek kod değişikliği istemez."""

import json
from functools import cache
from pathlib import Path

from tutor.config import settings

VOICES_FILE = Path(__file__).with_name("voices.json")


@cache
def _voices() -> dict:
    return json.loads(VOICES_FILE.read_text(encoding="utf-8"))


def resolve_voice(provider: str, avatar_id: str | None = None) -> str:
    if settings.tts_voice:
        return settings.tts_voice
    entry = _voices().get(provider, {})
    return entry.get("avatars", {}).get(avatar_id or "", entry.get("default", "default"))
