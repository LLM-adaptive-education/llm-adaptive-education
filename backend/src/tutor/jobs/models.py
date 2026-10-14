"""Arka plan işleri ve ilerleme olayları."""

from datetime import UTC, datetime
from typing import Any, Literal

from pydantic import BaseModel, Field

JobStatus = Literal["queued", "running", "done", "failed"]
EventType = Literal["status", "progress", "segment_ready", "done", "error"]


def _now() -> datetime:
    return datetime.now(UTC)


class JobEvent(BaseModel):
    """Tarayıcıya SSE ile giden olay. `seq` olay sırasıdır; yeniden bağlanmada kullanılır."""

    seq: int
    type: EventType
    message: str = ""
    data: dict[str, Any] = Field(default_factory=dict)
    at: datetime = Field(default_factory=_now)


class Job(BaseModel):
    id: str
    kind: str
    status: JobStatus = "queued"
    created_at: datetime = Field(default_factory=_now)
    events: list[JobEvent] = Field(default_factory=list)
    error: str | None = None
