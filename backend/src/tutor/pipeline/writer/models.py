"""Segment yazıcının LLM çıktı şeması (düz; birleşik tip ve varsayılan yok).
Kod bunu sözleşmedeki `Segment`'e çevirir ve kuralları denetler."""

from typing import Literal

from pydantic import BaseModel


class ObjOut(BaseModel):
    id: str
    type: Literal["text", "latex", "image"]
    region: Literal["title", "body", "work", "aside", "visual"]
    text: str | None
    bullet: bool | None
    image_prompt: str | None
    alt: str | None


class StepOut(BaseModel):
    action: Literal["create", "highlight", "fadeOut", "wait"]
    object: ObjOut | None
    target: str | None
    emphasis: Literal["focus", "correct", "error"] | None
    spoken: str | None


class SceneOut(BaseModel):
    kind: Literal["title", "concept", "worked_example", "summary"]
    initial: list[ObjOut]
    steps: list[StepOut]


class SegmentOut(BaseModel):
    scenes: list[SceneOut]
    interest_theme_used: str | None
    chunk_ids: list[str]
    uses_external: bool
