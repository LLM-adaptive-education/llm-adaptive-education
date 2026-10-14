"""Kavram haritası: `ConceptMap`."""

from typing import Literal

from pydantic import Field, model_validator

from .common import Id, Language, SourceRef, Strict

Difficulty = Literal["basic", "intermediate", "advanced"]


class Concept(Strict):
    id: Id
    name: str
    definition: str = Field(description="Bir-iki cümlelik kısa tanım.")
    difficulty: Difficulty
    source_refs: list[SourceRef] = Field(default_factory=list)


class Prerequisite(Strict):
    """`prerequisite_id` bilinmeden `concept_id` anlaşılamaz."""

    prerequisite_id: Id
    concept_id: Id


class ConceptMap(Strict):
    topic: str
    language: Language
    concepts: list[Concept] = Field(min_length=1)
    prerequisites: list[Prerequisite] = Field(default_factory=list)

    @model_validator(mode="after")
    def _graph(self) -> "ConceptMap":
        ids = [c.id for c in self.concepts]
        if len(set(ids)) != len(ids):
            raise ValueError("kavram id'leri benzersiz olmalı")
        known = set(ids)
        for e in self.prerequisites:
            for cid in (e.prerequisite_id, e.concept_id):
                if cid not in known:
                    raise ValueError(f"ön koşul ilişkisinde bilinmeyen kavram: {cid}")
            if e.prerequisite_id == e.concept_id:
                raise ValueError(f"kavram kendisinin ön koşulu olamaz: {e.concept_id}")
        if self.topological_order() is None:
            raise ValueError("ön koşul ilişkilerinde döngü var")
        return self

    def prerequisites_of(self, concept_id: str) -> list[str]:
        return [e.prerequisite_id for e in self.prerequisites if e.concept_id == concept_id]

    def topological_order(self) -> list[str] | None:
        """Ön koşullar önce gelecek şekilde kavram sırası; döngü varsa None.

        Eşit durumda kavramların listedeki sırası korunur (deterministik)."""
        indegree = {c.id: 0 for c in self.concepts}
        for e in self.prerequisites:
            indegree[e.concept_id] += 1
        order: list[str] = []
        ready = [c.id for c in self.concepts if indegree[c.id] == 0]
        while ready:
            cid = ready.pop(0)
            order.append(cid)
            for e in self.prerequisites:
                if e.prerequisite_id == cid:
                    indegree[e.concept_id] -= 1
                    if indegree[e.concept_id] == 0:
                        ready.append(e.concept_id)
        return order if len(order) == len(self.concepts) else None
