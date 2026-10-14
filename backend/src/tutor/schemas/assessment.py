"""Ön test ve son test: `Assessment`, `AssessmentResult`."""

from typing import Literal

from pydantic import Field, model_validator

from .common import Id, Language, Strict

AssessmentKind = Literal["pre", "post"]

PRE_TEST_MAX_SECONDS = 300
"""Ön test en fazla 5 dakikada çözülebilmeli (karar)."""


class Option(Strict):
    text: str = Field(min_length=1)
    correct: bool = False
    misconception: str | None = Field(
        default=None,
        description="Yanlış şık hangi kavram yanılgısını temsil ediyor (kısa etiket).",
    )


class Question(Strict):
    id: Id
    stem: str = Field(min_length=1)
    options: list[Option] = Field(min_length=2, max_length=5)
    concept_ids: list[Id] = Field(min_length=1)
    est_seconds: int = Field(ge=5, le=180, description="Tahmini çözüm süresi.")

    @model_validator(mode="after")
    def _options(self) -> "Question":
        if sum(o.correct for o in self.options) != 1:
            raise ValueError(f"soru {self.id}: tam bir doğru şık olmalı")
        for o in self.options:
            if o.correct and o.misconception:
                raise ValueError(f"soru {self.id}: doğru şıkta yanılgı etiketi olamaz")
        texts = [o.text.strip().lower() for o in self.options]
        if len(set(texts)) != len(texts):
            raise ValueError(f"soru {self.id}: şıklar tekrar ediyor")
        return self

    @property
    def correct_index(self) -> int:
        return next(i for i, o in enumerate(self.options) if o.correct)


class Assessment(Strict):
    id: Id
    kind: AssessmentKind
    language: Language
    questions: list[Question] = Field(min_length=1)

    @model_validator(mode="after")
    def _limits(self) -> "Assessment":
        ids = [q.id for q in self.questions]
        if len(set(ids)) != len(ids):
            raise ValueError("soru id'leri benzersiz olmalı")
        if self.kind == "pre" and self.total_seconds > PRE_TEST_MAX_SECONDS:
            raise ValueError(
                f"ön test {self.total_seconds} sn; en fazla {PRE_TEST_MAX_SECONDS} sn olmalı"
            )
        return self

    @property
    def total_seconds(self) -> int:
        return sum(q.est_seconds for q in self.questions)


class Answer(Strict):
    question_id: Id
    option_index: int | None = Field(default=None, ge=0, description="None: boş bırakıldı.")
    response_ms: int = Field(ge=0)


class AssessmentResult(Strict):
    assessment_id: Id
    learner_id: Id
    answers: list[Answer]
    concept_scores: dict[str, float] = Field(
        default_factory=dict, description="Kavram id → doğru oranı (0–1). Kodla hesaplanır."
    )
    misconceptions: dict[str, list[str]] = Field(
        default_factory=dict,
        description="Kavram id → öğrencinin seçtiği yanlış şıkların yanılgı etiketleri.",
    )


# --- Tarayıcıya giden şekil: doğru cevap ve yanılgı etiketi içermez ----------------


class PublicQuestion(Strict):
    id: Id
    stem: str
    options: list[str]
    est_seconds: int


class PublicAssessment(Strict):
    id: Id
    kind: AssessmentKind
    language: Language
    questions: list[PublicQuestion]
    total_seconds: int

    @classmethod
    def from_assessment(cls, a: Assessment) -> "PublicAssessment":
        return cls(
            id=a.id,
            kind=a.kind,
            language=a.language,
            total_seconds=a.total_seconds,
            questions=[
                PublicQuestion(
                    id=q.id,
                    stem=q.stem,
                    options=[o.text for o in q.options],
                    est_seconds=q.est_seconds,
                )
                for q in a.questions
            ],
        )
