"""Planlayıcının (kod) çıktısı: dersin kısıtları `LessonPlan`.

Neyin, hangi sırayla, hangi derinlikte ve ne kadar sürede anlatılacağını söyler. Ders mimarı
(Agent 2) bu kısıtlar içinde senaryoyu yazar; ilgi alanı temalarını da o seçer."""

from typing import Literal

from pydantic import Field, model_validator

from .common import Id, Language, Strict
from .concept import LinkKind
from .profile import Pace, Tone

Depth = Literal["recap", "standard", "detailed"]
"""recap: bilinen kavram, kısa hatırlatma. standard: kısmen bilinen ya da ölçülmemiş.
detailed: bilinmeyen. Tamamen bilinen ve hatırlatmaya gerek olmayan kavramlar plana hiç girmez."""


class GlossaryTerm(Strict):
    term: str
    definition: str


class MissedQuestion(Strict):
    """Öğrencinin ön testte yanlış cevapladığı ya da boş bıraktığı soru (P13)."""

    stem: str
    chosen: str | None = Field(description="Öğrencinin seçtiği şık; boş bıraktıysa None.")
    correct: str


class PlannedSubconcept(Strict):
    """Segmentte anlatılacak alt kavram ve derinliği (P11)."""

    concept_id: Id
    name: str
    definition: str
    depth: Depth


class PlannedLink(Strict):
    """Plandaki iki kavram arasındaki yan bağlantı; Agent 2'ye adlarıyla verilir."""

    source: str
    target: str
    kind: LinkKind
    description: str


class PlannedSegment(Strict):
    """Bir ana kavramın segmenti."""

    segment_id: Id
    concept_id: Id = Field(description="Ana kavramın id'si.")
    concept_name: str
    order: int = Field(ge=0)
    depth: Depth = Field(description="Alt kavramların en derini.")
    subconcepts: list[PlannedSubconcept] = Field(
        default_factory=list,
        description="Anlatılacak alt kavramlar, ön koşul sırasıyla. Bilinen ve hatırlatılması "
        "gerekmeyenler yer almaz.",
    )
    target_duration_sec: int = Field(ge=10, le=600)
    goal: str = Field(description="Bu segmentin öğrenme hedefi; segment yalnızca bunu anlatır.")
    missed_questions: list[MissedQuestion] = Field(
        default_factory=list,
        description="Bu ana kavramı (ya da alt kavramlarını) ölçen ve ön testte yanlış "
        "cevaplanan sorular (P13, P25).",
    )


class LessonPlan(Strict):
    lesson_id: Id
    learner_id: Id
    topic: str
    language: Language
    avatar_id: Id
    nickname: str
    tone: Tone
    pace: Pace
    glossary: list[GlossaryTerm] = Field(default_factory=list)
    links: list[PlannedLink] = Field(
        default_factory=list, description="Plandaki kavramlar arasındaki yan bağlantılar."
    )
    segments: list[PlannedSegment] = Field(min_length=1)

    @model_validator(mode="after")
    def _order(self) -> "LessonPlan":
        orders = [s.order for s in self.segments]
        if orders != list(range(len(self.segments))):
            raise ValueError("segment sırası 0'dan başlayıp kesintisiz artmalı")
        ids = [s.segment_id for s in self.segments]
        if len(set(ids)) != len(ids):
            raise ValueError("segment id'leri benzersiz olmalı")
        return self
