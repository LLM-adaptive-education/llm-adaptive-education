"""Ön test ve son test: `Assessment`, `AssessmentResult`."""

from typing import Literal

from pydantic import Field, model_validator

from .common import Id, Language, Strict

AssessmentKind = Literal["pre", "post"]


class Option(Strict):
    text: str = Field(min_length=1)
    correct: bool = False


class Question(Strict):
    id: Id
    stem: str = Field(min_length=1)
    options: list[Option] = Field(min_length=2, max_length=5)
    concept_ids: list[Id] = Field(min_length=1)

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
        return self


class Answer(Strict):
    question_id: Id
    option_index: int | None = Field(default=None, ge=0, description="None: boş bırakıldı.")
    response_ms: int = Field(ge=0)


class AssessmentResult(Strict):
    assessment_id: Id
    learner_id: Id
    answers: list[Answer]
    concept_scores: dict[str, float] = Field(
        default_factory=dict,
        description=(
            "Kavram id → bilme puanı (0–1). Kodla hesaplanır: doğrudan ölçülen kavramda doğru "
            "oranı, ölçülmeyende harita üzerinden çıkarım (P44), ana kavramda alt kavramlarının "
            "ortalaması. Hiç kanıtı olmayan kavram burada yer almaz."
        ),
    )
    inferred: list[Id] = Field(
        default_factory=list,
        description="Puanı doğrudan soruyla değil, çıkarımla bulunan kavramlar (P44).",
    )


# --- Tarayıcıya giden şekil: doğru cevabı içermez ----------------


class PublicQuestion(Strict):
    id: Id
    stem: str
    options: list[str]


class PublicAssessment(Strict):
    id: Id
    kind: AssessmentKind
    language: Language
    questions: list[PublicQuestion]

    @classmethod
    def from_assessment(cls, a: Assessment) -> "PublicAssessment":
        return cls(
            id=a.id,
            kind=a.kind,
            language=a.language,
            questions=[
                PublicQuestion(
                    id=q.id,
                    stem=q.stem,
                    options=[o.text for o in q.options],
                )
                for q in a.questions
            ],
        )
