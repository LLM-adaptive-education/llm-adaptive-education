"""Agent 1'in LLM çıktı şeması (prompt B, konu paketi). Sözleşme şemalarından ayrıdır:
varsayılan değer ve kısıt içermez, kimlikleri LLM değil kod üretir. Kod bunu `TopicKnowledge`,
`ConceptMap` ve `Assessment`'a çevirir."""

from typing import Literal

from pydantic import BaseModel


class MisconceptionOut(BaseModel):
    label: str
    description: str


class ConceptOut(BaseModel):
    key: str
    name: str
    definition: str
    difficulty: Literal["basic", "intermediate", "advanced"]
    explanation: str
    key_points: list[str]
    examples: list[str]
    misconceptions: list[MisconceptionOut]
    chunk_ids: list[str]
    external: bool


class PrerequisiteOut(BaseModel):
    prerequisite_key: str
    concept_key: str


class TermOut(BaseModel):
    term: str
    definition: str


class OptionOut(BaseModel):
    text: str
    correct: bool
    misconception: str | None


class QuestionOut(BaseModel):
    stem: str
    options: list[OptionOut]
    concept_keys: list[str]
    est_seconds: int


class TopicPackageOut(BaseModel):
    overview: str
    concepts: list[ConceptOut]
    prerequisites: list[PrerequisiteOut]
    terms: list[TermOut]
    pre_test: list[QuestionOut]
    post_test: list[QuestionOut]
