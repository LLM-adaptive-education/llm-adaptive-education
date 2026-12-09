"""API giriş/çıkış modelleri. Sözleşme şemalarıyla birlikte TypeScript tiplerine dönüşür;
frontend backend'le aynı tipleri kullanır."""

from typing import Any, Literal

from pydantic import Field

from .assessment import Answer
from .common import Id, Strict
from .profile import (
    AgeRange,
    AvatarId,
    Education,
    LearningPreference,
    LearningStyle,
    Pace,
    Tone,
)
from .source import SourceMode


class ProfileIn(Strict):
    """Tanıma testinin cevapları; `learner_id` ve `language` sunucu tarafından eklenir."""

    nickname: str = Field(min_length=1, max_length=40)
    age_range: AgeRange
    education: Education
    field: str | None = None
    hobbies: list[str] = Field(default_factory=list)
    favorite_interests: str | None = None
    learning_preference: LearningPreference
    tone: Tone
    pace: Pace
    learning_style: LearningStyle
    avatar: AvatarId = "female"


class AnswersIn(Strict):
    learner_id: Id  # dosya adına yazılır; güvenli kimlik deseni zorunlu
    answers: list[Answer]


class LessonRequest(Strict):
    topic_id: Id
    learner_id: Id


class TopicSource(Strict):
    """Konunun dayandığı kaynak (konu hazır ekranında listelenir)."""

    title: str
    uri: str | None = Field(default=None, description="Web kaynağıysa adresi (Mod B).")


class TopicSummary(Strict):
    id: str
    ready: bool
    topic: str | None = None
    mode: SourceMode | None = None
    concepts: list[str] = Field(
        default_factory=list, description="Ana kavramların adları, ders sırasıyla."
    )
    sources: list[TopicSource] = Field(default_factory=list)


class ConceptResult(Strict):
    """Bir ana kavramın ön ve son test puanı (P44; ölçülmediyse None)."""

    concept_id: str
    name: str
    pre: float | None
    post: float | None


class Results(Strict):
    topic: str
    concepts: list[ConceptResult]


class LessonInfo(Strict):
    id: str
    total_segments: int | None
    segment_titles: list[str] = Field(
        default_factory=list, description="Segmentlerin kavram adları, ders sırasıyla."
    )
    ready_segments: list[int]
    finished: bool


class JobRef(Strict):
    """İş oluşturan uç noktaların cevabı (ayrıntılı durum: GET /jobs/{id})."""

    id: str
    kind: str
    status: Literal["queued", "running", "done", "failed"]


class JobEventOut(Strict):
    """SSE ile gelen olayın `data` alanı."""

    seq: int
    type: Literal["status", "progress", "segment_ready", "done", "error"]
    message: str
    data: dict[str, Any]
    at: str
