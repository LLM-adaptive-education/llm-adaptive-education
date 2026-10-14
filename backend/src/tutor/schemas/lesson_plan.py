"""Planlayıcının (kod) çıktısı: ders özeti `LessonPlan`.

Bütün segment yazıcı çağrılarına aynen verilir."""

from typing import Literal

from pydantic import Field, model_validator

from .common import Id, Language, Strict
from .profile import Pace, Tone

Depth = Literal["recap", "standard", "detailed"]
"""recap: bilinen kavram, kısa hatırlatma. standard: kısmen bilinen. detailed: bilinmeyen.
Tamamen bilinen ve hatırlatmaya gerek olmayan kavramlar plana hiç girmez."""


class GlossaryTerm(Strict):
    term: str
    definition: str


class PlannedSegment(Strict):
    segment_id: Id
    concept_id: Id
    order: int = Field(ge=0)
    depth: Depth
    target_duration_sec: int = Field(ge=10, le=600)
    goal: str = Field(description="Bu segmentin öğrenme hedefi; yazıcı yalnızca bunu anlatır.")
    interest_theme: str | None = Field(
        default=None, description="Örnek için önerilen ilgi alanı teması; uymuyorsa kullanılmaz."
    )
    target_misconceptions: list[str] = Field(
        default_factory=list,
        description="Ön testte görülen, bu segmentin hedeflemesi gereken yanılgılar.",
    )


class LessonPlan(Strict):
    lesson_id: Id
    learner_id: Id
    topic: str
    language: Language
    avatar_id: Id
    nickname: str
    tone: Tone
    pace: Pace
    glossary: list[GlossaryTerm] = Field(default_factory=list)
    segments: list[PlannedSegment] = Field(min_length=1)

    @model_validator(mode="after")
    def _order(self) -> "LessonPlan":
        orders = [s.order for s in self.segments]
        if orders != list(range(len(self.segments))):
            raise ValueError("segment sırası 0'dan başlayıp kesintisiz artmalı")
        ids = [s.segment_id for s in self.segments]
        if len(set(ids)) != len(ids):
            raise ValueError("segment id'leri benzersiz olmalı")
        return self
