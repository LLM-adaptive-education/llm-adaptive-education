"""Pipeline'daki LLM çağrılarının ortak döngüsü: üret → koda çevir ve doğrula → hata varsa
hata listesini LLM'e geri verip tekrar dene (en fazla `settings.llm_max_attempts`).

Çıktıyı sözleşme şemasına çeviren `build` fonksiyonu kodun bildiği alanları (id, sıra,
süre) kendisi doldurur ve kuralları denetler; ihlalde `ValueError` ya da Pydantic
`ValidationError` fırlatır. Reddedilen her çıktı hata listesiyle birlikte
`runs/llm_rejections/` altına yazılır; hangi kuralın sorun çıkardığı buradan görülür."""

import json
from collections.abc import Callable
from datetime import UTC, datetime
from typing import Literal

from pydantic import BaseModel, ValidationError

from tutor.config import settings
from tutor.prompts import Prompt
from tutor.providers.llm import LLMClient, LLMError, MockLLMClient, get_llm_client

Role = Literal["strong", "fast"]


class StageError(Exception):
    """Aşama, denemeler bittiği halde geçerli çıktı üretemedi."""


def resolve(role: Role) -> tuple[LLMClient, str]:
    route = settings.llm_strong if role == "strong" else settings.llm_fast
    provider, _, model = route.partition(":")
    client = get_llm_client(provider)
    if isinstance(client, MockLLMClient):
        from .mocks import RESPONDERS  # anahtarsız geliştirme için alan bilgili sahte yanıtlar

        client.responders = {**RESPONDERS, **client.responders}
    return client, model


async def generate_validated[O: BaseModel, R](
    *,
    role: Role,
    prompt: Prompt,
    variables: dict[str, object],
    output_type: type[O],
    build: Callable[[O], R],
    client: LLMClient | None = None,
) -> R:
    if client is None:
        client, model = resolve(role)
    else:
        model = resolve(role)[1]
    user = prompt.render_user(**variables)
    feedback = ""
    for attempt in range(1, settings.llm_max_attempts + 1):
        try:
            result = await client.generate(
                prompt_id=prompt.id,
                system=prompt.system,
                user=user + feedback,
                output_type=output_type,
                model=model,
            )
        except LLMError as e:
            if attempt == settings.llm_max_attempts:
                raise StageError(f"{prompt.name}: LLM hatası: {e}") from e
            continue
        try:
            return build(result.output)
        except (ValueError, ValidationError) as e:
            _save_rejection(prompt, model, attempt, result.output, e)
            if attempt == settings.llm_max_attempts:
                raise StageError(f"{prompt.name}: {attempt} denemede geçerli çıktı yok: {e}") from e
            feedback = (
                "\n\n## Önceki çıktındaki hatalar\n"
                "Aşağıdaki hataları düzelterek çıktının tamamını yeniden üret:\n"
                f"{_errors(e)}"
            )
    raise StageError(f"{prompt.name}: geçerli çıktı üretilemedi")  # pragma: no cover


def _save_rejection(
    prompt: Prompt, model: str, attempt: int, output: BaseModel, error: Exception
) -> None:
    folder = settings.runs_dir / "llm_rejections"
    folder.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%S%f")
    record = {
        "prompt_id": prompt.id,
        "model": model,
        "attempt": attempt,
        "errors": _errors(error),
        "output": output.model_dump(mode="json"),
    }
    path = folder / f"{stamp}_{prompt.name}_{attempt}.json"
    path.write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")


def _errors(e: Exception) -> str:
    if isinstance(e, ValidationError):
        return "\n".join(f"- {'.'.join(map(str, err['loc']))}: {err['msg']}" for err in e.errors())
    return f"- {e}"
