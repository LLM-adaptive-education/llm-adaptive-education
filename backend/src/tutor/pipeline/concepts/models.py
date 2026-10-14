"""LLM'e giden çıktı şeması (prompt B). Sözleşme şemalarından ayrıdır: varsayılan değer ve
kısıt içermez, kimlikleri LLM değil kod üretir. Kod bunu `ConceptMap` ve `Assessment`'a çevirir."""

from typing import Literal

from pydantic import BaseModel


class ConceptOut(BaseModel):
    key: str
    name: str
    definition: str
    difficulty: Literal["basic", "intermediate", "advanced"]
    chunk_ids: list[str]
    external: bool


class PrerequisiteOut(BaseModel):
    prerequisite_key: str
    concept_key: str


class OptionOut(BaseModel):
    text: str
    correct: bool
    misconception: str | None


class QuestionOut(BaseModel):
    stem: str
    options: list[OptionOut]
    concept_keys: list[str]
    est_seconds: int


class ConceptsAndTestsOut(BaseModel):
    concepts: list[ConceptOut]
    prerequisites: list[PrerequisiteOut]
    pre_test: list[QuestionOut]
    post_test: list[QuestionOut]
