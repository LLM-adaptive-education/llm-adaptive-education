"""Hakem ve çözücünün LLM çıktı şemaları (docs/hakem_rubrigi.md). Sağlayıcıların ortak JSON
Schema alt kümesiyle yazılır: varsayılan yok, sınır yok; doğrulama kodda."""

from typing import Literal

from pydantic import BaseModel

Confidence = Literal["low", "medium", "high"]


class Claim(BaseModel):
    claim: str
    label: Literal["supported", "contradicted", "not_in_source"]
    evidence: str


class FaithfulnessOut(BaseModel):
    claims: list[Claim]


class Criterion(BaseModel):
    score: int | None  # 1–5; R5 için uygulanamazsa null
    reason: str


class RubricOut(BaseModel):
    r1_clarity: Criterion
    r2_intuition_first: Criterion
    r3_examples: Criterion
    r4_level_fit: Criterion
    r5_misconceptions: Criterion
    r6_scope: Criterion
    r7_screen_voice: Criterion


class ToneOut(BaseModel):
    tone: Literal["friendly_humorous", "friendly_serious", "formal"]
    confidence: Confidence
    reason: str


class ProfileMatchOut(BaseModel):
    match: Literal["A1_B2", "A2_B1"]
    confidence: Confidence
    reason: str


class SolverOut(BaseModel):
    option_index: int
