"""Ders mimarının (Agent 2) LLM çıktı şeması (düz; varsayılan yok).
Kod bunu sözleşmedeki `LessonStoryboard`'a çevirir ve kısıtlara uyduğunu denetler."""

from typing import Literal

from pydantic import BaseModel


class SlideOut(BaseModel):
    kind: Literal["title", "concept", "worked_example", "summary"]
    purpose: str
    key_points: list[str]
    example: str | None
    visual_idea: str | None
    est_seconds: int


class StoryboardSegmentOut(BaseModel):
    segment_id: str
    interest_theme: str | None
    intro: str
    transition: str | None
    slides: list[SlideOut]


class StoryboardOut(BaseModel):
    segments: list[StoryboardSegmentOut]
