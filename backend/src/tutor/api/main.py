"""FastAPI uygulaması. Çalıştırma: `make dev-backend`."""

from fastapi import FastAPI

from tutor.config import settings
from tutor.jobs import InProcessJobQueue

from . import jobs, learners, lessons, topics

app = FastAPI(title="Proje A — Kişiselleştirilmiş Ders API")
app.state.queue = InProcessJobQueue()
app.include_router(jobs.router)
app.include_router(topics.router)
app.include_router(learners.router)
app.include_router(lessons.router)


@app.get("/health")
def health() -> dict:
    return {
        "status": "ok",
        "providers": {
            "openai": bool(settings.openai_api_key),
            "gemini": bool(settings.gemini_api_key),
            "evren": bool(settings.evren_api_key),
            "alibaba": bool(settings.dashscope_api_key),
        },
        "llm": {"strong": settings.llm_strong, "fast": settings.llm_fast},
    }
