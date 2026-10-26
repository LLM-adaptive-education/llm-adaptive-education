"""Agent 1'in LLM çıktı şeması (prompt B, konu paketi). Sözleşme şemalarından ayrıdır:
varsayılan değer ve kısıt içermez, kimlikleri LLM değil kod üretir. Kod bunu `TopicKnowledge`,
`ConceptMap` ve `Assessment`'a çevirir."""

from pydantic import BaseModel


class ConceptOut(BaseModel):
    key: str
    name: str
    definition: str
    chunk_ids: list[str]
    external: bool


class PrerequisiteOut(BaseModel):
    prerequisite_key: str
    concept_key: str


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
    knowledge: str
    pre_test: list[QuestionOut]
    post_test: list[QuestionOut]
