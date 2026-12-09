"""Tanıma testi çıktısı: `LearnerProfile`. Sorular: docs/sistem_tasarimi.md, Modül 3."""

from typing import Literal

from pydantic import Field

from .common import Id, Language, Strict

AgeRange = Literal["13-17", "18-22", "23-30", "31+"]
Education = Literal["high_school", "associate", "bachelor", "graduate", "working"]
LearningPreference = Literal["examples", "visuals", "step_by_step", "big_picture"]
Tone = Literal["friendly_humorous", "friendly_serious", "formal"]
Pace = Literal["slow_detailed", "medium", "fast_summary"]
LearningStyle = Literal["from_basics", "fast_if_known", "key_points_only"]
# Öğrencinin seçtiği rehber avatar (docs/sistem_tasarimi.md, Modül 7).
AvatarId = Literal["female", "male"]


class LearnerProfile(Strict):
    learner_id: Id
    nickname: str = Field(min_length=1, max_length=40)
    language: Language
    age_range: AgeRange
    education: Education
    field: str | None = None
    hobbies: list[str] = Field(default_factory=list)
    favorite_interests: str | None = Field(
        default=None, description="Serbest metin: en sevdiği 1–2 şeyin açıklaması."
    )
    learning_preference: LearningPreference
    tone: Tone
    pace: Pace
    learning_style: LearningStyle
    avatar: AvatarId = Field(default="female", description="Bütün akışta görünen rehber avatar.")
