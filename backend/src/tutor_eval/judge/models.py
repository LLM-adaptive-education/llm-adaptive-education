"""Hakem ve çözücünün çıktı şemaları (docs/hakem_rubrigi.md, 3 Aralık sürümü).

Hakem abonelikte subagent'larla çalışır; şema modele zorlanamaz, cevap kodla bu modellere göre
doğrulanır. Alanlar sağlayıcıların ortak JSON Schema alt kümesiyle yazılır (varsayılan yok, sınır
yok); şemanın anlatamadığı kurallar (hangi maddede "uygulanamaz" verilebilir, kanıt zorunluluğu)
`judge.checks` içindedir."""

from typing import Literal

from pydantic import BaseModel

Confidence = Literal["low", "medium", "high"]
Answer = Literal["yes", "no", "na"]
Label = Literal["supported", "contradicted", "not_in_source"]


# --- Sadakat (iki aşama) ---


class Claim(BaseModel):
    claim: str
    label: Label
    evidence: str  # supported/contradicted: konu bilgisinden alıntı; not_in_source: boş


class FaithfulnessOut(BaseModel):
    claims: list[Claim]


class ClaimVerdict(BaseModel):
    claim_index: int  # aşama 1 listesindeki sıra (0'dan)
    label: Label
    evidence: str
    reason: str


class FaithfulnessVerifyOut(BaseModel):
    verdicts: list[ClaimVerdict]


# --- Kontrol listeleri ---


class Check(BaseModel):
    answer: Answer
    reason: str  # "no" için metinden kısa alıntıya dayanan gerekçe; diğerlerinde boş olabilir


class SegmentChecklistOut(BaseModel):
    k1_terms_explained: Check
    k2_sentences_clear: Check
    k3_intuition_first: Check
    k4_concrete_example: Check
    k5_worked_example: Check
    k6_interest_fit: Check
    k7_language_level: Check
    k8_depth_fit: Check
    k9_missed_addressed: Check
    k10_misconception_explained: Check
    k11_plan_scope: Check
    k12_no_repetition: Check
    k13_screen_not_verbatim: Check
    k14_screen_relevant: Check


class LessonChecklistOut(BaseModel):
    d1_transitions: Check
    d2_greeting_once: Check
    d3_tone_consistent: Check
    d4_tone_matches: Check


class StoryboardChecklistOut(BaseModel):
    s1_slide_order: Check
    s2_missed_targeted: Check
    s3_plan_scope: Check
    s4_depth_fit: Check
    s5_preference_fit: Check
    s6_interest_fit: Check
    s7_no_content: Check


# --- İkili karşılaştırma ---

Aspect = Literal[
    "clarity",
    "examples",
    "level_fit",
    "misconceptions",
    "scope",
    "screen_voice",
    "accuracy",
    "other",
]


class PairwiseOut(BaseModel):
    winner: Literal["A", "B", "tie"]
    confidence: Confidence
    deciding_aspect: Aspect
    reason: str


# --- Ton ve çözücü ---


class ToneOut(BaseModel):
    tone: Literal["friendly_humorous", "friendly_serious", "formal"]
    confidence: Confidence
    reason: str


class SolverAnswer(BaseModel):
    question_id: str
    option_index: int


class SolverOut(BaseModel):
    answers: list[SolverAnswer]
