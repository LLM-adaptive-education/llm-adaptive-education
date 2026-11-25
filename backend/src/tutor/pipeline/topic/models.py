"""Agent 1'in LLM çıktı şeması (prompt B, konu paketi). Sözleşme şemalarından ayrıdır:
varsayılan değer ve kısıt içermez, kimlikleri LLM değil kod üretir. Kod bunu `TopicKnowledge`,
`ConceptMap` ve `Assessment`'a çevirir.

Kavram haritası iç içe yazılır: ana kavramlar ve her birinin alt kavramları (P43)."""

from pydantic import BaseModel

from tutor.schemas import LinkKind


class SubconceptOut(BaseModel):
    key: str
    name: str
    definition: str
    chunk_ids: list[str]
    external: bool


class ConceptOut(BaseModel):
    key: str
    name: str
    definition: str
    chunk_ids: list[str]
    external: bool
    subconcepts: list[SubconceptOut]


class PrerequisiteOut(BaseModel):
    prerequisite_key: str
    concept_key: str


class LinkOut(BaseModel):
    source_key: str
    target_key: str
    kind: LinkKind
    description: str


class OptionOut(BaseModel):
    text: str
    correct: bool


class QuestionOut(BaseModel):
    stem: str
    options: list[OptionOut]
    concept_keys: list[str]


class TopicPackageOut(BaseModel):
    concepts: list[ConceptOut]
    prerequisites: list[PrerequisiteOut]
    links: list[LinkOut]
    knowledge: str
    pre_test: list[QuestionOut]
    post_test: list[QuestionOut]
