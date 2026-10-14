"""Öğrenci uç noktaları: tanıma testi sonucu olan `LearnerProfile`'ı kaydetme ve okuma.

Veritabanı henüz yok; profiller `runs/learners/<id>.json` dosyalarında tutulur."""

import uuid

from fastapi import APIRouter, HTTPException
from pydantic import Field

from tutor.config import settings
from tutor.schemas import LearnerProfile
from tutor.schemas.common import Strict
from tutor.schemas.profile import (
    AgeRange,
    Education,
    LearningPreference,
    LearningStyle,
    Pace,
    Tone,
)

router = APIRouter(prefix="/learners", tags=["learners"])


def _path(learner_id: str):
    d = settings.runs_dir / "learners"
    d.mkdir(parents=True, exist_ok=True)
    return d / f"{learner_id}.json"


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


@router.post("", response_model=LearnerProfile, status_code=201)
def create_learner(body: ProfileIn) -> LearnerProfile:
    profile = LearnerProfile(
        learner_id=f"lr_{uuid.uuid4().hex[:10]}",
        language=settings.default_language,
        **body.model_dump(),
    )
    _path(profile.learner_id).write_text(profile.model_dump_json(indent=2), encoding="utf-8")
    return profile


@router.get("/{learner_id}", response_model=LearnerProfile)
def get_learner(learner_id: str) -> LearnerProfile:
    if not learner_id.startswith("lr_") or not learner_id.replace("_", "").isalnum():
        raise HTTPException(404, "öğrenci bulunamadı")
    path = _path(learner_id)
    if not path.exists():
        raise HTTPException(404, "öğrenci bulunamadı")
    return LearnerProfile.model_validate_json(path.read_text(encoding="utf-8"))


@router.put("/{learner_id}", response_model=LearnerProfile)
def update_learner(learner_id: str, body: ProfileIn) -> LearnerProfile:
    current = get_learner(learner_id)
    profile = LearnerProfile(
        learner_id=current.learner_id, language=current.language, **body.model_dump()
    )
    _path(learner_id).write_text(profile.model_dump_json(indent=2), encoding="utf-8")
    return profile
