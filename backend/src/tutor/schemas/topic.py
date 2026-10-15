"""Agent 1'in konu bilgisi çıktısı: `TopicKnowledge`.

`konu_bilgisi.md`'nin yapılandırılmış halidir. Ders hazırlayan agent'lar ham kaynağı görmez;
gereken her bilgi buradadır (P9). Kavram başına bir bölüm vardır ve bölüm kavram haritasındaki
kimliği taşır (P8). md metni bu modelden kodla üretilir (`pipeline/topic/markdown.py`)."""

from pydantic import Field, model_validator

from .common import Id, Language, SourceRef, Strict
from .lesson_plan import GlossaryTerm


class MisconceptionNote(Strict):
    """Sık yanılgı. `label` test şıklarındaki `misconception` etiketiyle aynıdır (P4, P25)."""

    label: Id
    description: str = Field(min_length=1)


class KnowledgeSection(Strict):
    concept_id: Id
    name: str
    definition: str = Field(min_length=1)
    explanation: str = Field(min_length=1)
    key_points: list[str] = Field(min_length=1)
    examples: list[str] = Field(default_factory=list, description="Kaynaktaki örnekler.")
    misconceptions: list[MisconceptionNote] = Field(min_length=1)
    source_refs: list[SourceRef] = Field(min_length=1)


class TopicKnowledge(Strict):
    topic: str
    language: Language
    strict_sources: bool = False
    overview: str = Field(
        min_length=1, description="Konunun kısa özeti ve kavramların birbiriyle ilişkisi."
    )
    sections: list[KnowledgeSection] = Field(min_length=1)
    terms: list[GlossaryTerm] = Field(default_factory=list)

    @model_validator(mode="after")
    def _unique(self) -> "TopicKnowledge":
        ids = [s.concept_id for s in self.sections]
        if len(set(ids)) != len(ids):
            raise ValueError("her kavramın tek bir bölümü olmalı")
        return self

    def section(self, concept_id: str) -> KnowledgeSection:
        for s in self.sections:
            if s.concept_id == concept_id:
                return s
        raise KeyError(concept_id)

    def chunk_ids(self) -> set[str]:
        return {r.chunk_id for s in self.sections for r in s.source_refs if r.chunk_id}
