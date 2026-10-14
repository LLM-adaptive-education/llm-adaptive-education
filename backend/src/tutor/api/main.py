"""FastAPI uygulaması. Çalıştırma: `make dev-backend`."""

from fastapi import FastAPI

from tutor.config import settings

app = FastAPI(title="Proje A — Kişiselleştirilmiş Ders API")


@app.get("/health")
def health() -> dict:
    return {
        "status": "ok",
        "providers": {
            "openai": bool(settings.openai_api_key),
            "gemini": bool(settings.gemini_api_key),
        },
    }
