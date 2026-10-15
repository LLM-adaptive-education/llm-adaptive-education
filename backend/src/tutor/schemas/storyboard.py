"""Agent 2'nin (ders mimarı) çıktısı: ders senaryosu `LessonStoryboard`.

İçerik yazmaz; her segmentin slaytlarını kısa maddelerle tarif eder (P18). Kısıtlar
(`LessonPlan`) planlayıcıdan gelir; senaryonun bunlara uyduğunu kod denetler (P12, P15–P17).
Slayt yazıcı (Agent 3) her slaytı bir sahne olarak yazar (P20)."""

from pydantic import Field, model_validator

from .common import Id, Language, Strict
from .lesson import SceneKind


class SlidePlan(Strict):
    kind: SceneKind
    purpose: str = Field(min_length=1, description="Slaytın amacı; tek cümle.")
    key_points: list[str] = Field(default_factory=list)
    example: str | None = Field(default=None, description="Varsa örnek fikri.")
    visual_idea: str | None = Field(default=None, description="Varsa görsel fikri.")
    est_seconds: int = Field(ge=3, le=300, description="Tahmini seslendirme süresi.")


class StoryboardSegment(Strict):
    segment_id: Id
    concept_id: Id
    interest_theme: str | None = Field(
        default=None, description="Bu segmentin örneğinde kullanılacak ilgi alanı (P12)."
    )
    intro: str = Field(min_length=1, description="Segmentin açılış fikri.")
    transition: str | None = Field(default=None, description="Sonraki segmente geçiş fikri.")
    slides: list[SlidePlan] = Field(min_length=1)

    @property
    def est_seconds(self) -> int:
        return sum(s.est_seconds for s in self.slides)


class LessonStoryboard(Strict):
    lesson_id: Id
    language: Language
    segments: list[StoryboardSegment] = Field(min_length=1)

    @model_validator(mode="after")
    def _unique(self) -> "LessonStoryboard":
        ids = [s.segment_id for s in self.segments]
        if len(set(ids)) != len(ids):
            raise ValueError("segment id'leri benzersiz olmalı")
        return self

    def segment(self, segment_id: str) -> StoryboardSegment:
        for s in self.segments:
            if s.segment_id == segment_id:
                return s
        raise KeyError(segment_id)
