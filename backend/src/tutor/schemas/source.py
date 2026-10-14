"""Kaynak alma çıktısı: `SourceIndex`."""

from datetime import datetime
from typing import Literal

from pydantic import Field, model_validator

from .common import Id, Language, Strict

SourceMode = Literal["A", "B"]
"""A: kullanıcı kaynak verir. B: kullanıcı sadece konu verir, agent web'de araştırır."""

SourceKind = Literal["pdf", "slides", "text", "transcript", "web"]


class Source(Strict):
    id: Id
    kind: SourceKind
    title: str
    uri: str | None = None
    accessed_at: datetime | None = None
    reason: str | None = Field(
        default=None, description="Mod B: agent bu kaynağı neden seçti (kısa not)."
    )


class Chunk(Strict):
    id: Id
    source_id: Id
    order: int = Field(ge=0)
    text: str = Field(min_length=1)
    page: int | None = None


class SourceIndex(Strict):
    topic: str
    language: Language
    mode: SourceMode
    strict_sources: bool = Field(
        default=False, description="True ise içerik yalnızca verilen kaynaklara dayanır."
    )
    sources: list[Source]
    chunks: list[Chunk]

    @model_validator(mode="after")
    def _refs(self) -> "SourceIndex":
        source_ids = {s.id for s in self.sources}
        if len(source_ids) != len(self.sources):
            raise ValueError("kaynak id'leri benzersiz olmalı")
        chunk_ids = [c.id for c in self.chunks]
        if len(set(chunk_ids)) != len(chunk_ids):
            raise ValueError("parça id'leri benzersiz olmalı")
        for c in self.chunks:
            if c.source_id not in source_ids:
                raise ValueError(f"parça {c.id}: bilinmeyen kaynak {c.source_id}")
        return self
