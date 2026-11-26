"""Pipeline'daki LLM çağrılarının ortak döngüsü: üret → koda çevir → gerekirse tekrar dene.

Çıktıyı sözleşme şemasına çeviren `build` fonksiyonu kodun bildiği alanları (id, sıra,
süre) kendisi doldurur ve pedagoji kurallarını denetler. Kural ihlalleri çıktıyı reddetmez:
`warn()` ile bildirilir ve çıktıyla birlikte `runs/llm_warnings/` altına (`log_calls_to` bloğunda
o klasöre) yazılır (karar,
26 Ekim). Yeniden deneme (en fazla `settings.llm_max_attempts`) yalnızca API hatasında ya da
çıktı sözleşme şemasına çevrilemeyecek kadar bozuksa (`ValueError` / `ValidationError`) yapılır;
böyle her çıktı `runs/llm_rejections/` altına yazılır."""

import json
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from contextvars import ContextVar
from datetime import UTC, datetime
from typing import Literal

from pydantic import BaseModel, ValidationError

from tutor.config import settings
from tutor.prompts import Prompt
from tutor.providers.llm import LLMClient, LLMError, MockLLMClient, call_log_dir, get_llm_client

Role = Literal["strong", "fast"]


class StageError(Exception):
    """Aşama, denemeler bittiği halde geçerli çıktı üretemedi."""


_warnings: ContextVar[list[str] | None] = ContextVar("rule_warnings", default=None)


def warn(message: str) -> None:
    """Kural ihlalini bildirir; çıktı reddedilmez. Toplayıcı yoksa yok sayılır."""
    sink = _warnings.get()
    if sink is not None:
        sink.append(message)


@contextmanager
def collect_warnings() -> Iterator[list[str]]:
    """Blok içinde `warn()` ile bildirilen ihlalleri toplar."""
    sink: list[str] = []
    token = _warnings.set(sink)
    try:
        yield sink
    finally:
        _warnings.reset(token)


_routes: ContextVar[dict[Role, str] | None] = ContextVar("llm_routes", default=None)


@contextmanager
def use_routes(*, strong: str | None = None, fast: str | None = None) -> Iterator[None]:
    """Blok içinde rollerin modelini ayarlardan (`LLM_STRONG`, `LLM_FAST`) bağımsız belirler
    ("sağlayıcı:model"). Verilmeyen rol ayardaki modeli kullanır. Değerlendirmede bir aşamayı
    farklı modelle çalıştırmak için; blok içinde başlatılan asyncio görevleri de devralır."""
    override = dict(_routes.get() or {})
    if strong:
        override["strong"] = strong
    if fast:
        override["fast"] = fast
    token = _routes.set(override)
    try:
        yield
    finally:
        _routes.reset(token)


def route_for(role: Role) -> str:
    """Rolün o an kullanılacak modeli ("sağlayıcı:model")."""
    override = (_routes.get() or {}).get(role)
    if override:
        return override
    return settings.llm_strong if role == "strong" else settings.llm_fast


def resolve(role: Role) -> tuple[LLMClient, str]:
    provider, _, model = route_for(role).partition(":")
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
    owned = client is None  # burada oluşturulan istemci iş bitince kapatılır
    if client is None:
        client, model = resolve(role)
    else:
        model = route_for(role).partition(":")[2]
    try:
        return await _generate_loop(prompt, variables, output_type, build, client, model)
    finally:
        if owned:
            await client.aclose()


async def _generate_loop[O: BaseModel, R](
    prompt: Prompt,
    variables: dict[str, object],
    output_type: type[O],
    build: Callable[[O], R],
    client: LLMClient,
    model: str,
) -> R:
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
            with collect_warnings() as found:
                built = build(result.output)
        except (ValueError, ValidationError) as e:
            _save_rejection(prompt, model, attempt, result.output, e)
            if attempt == settings.llm_max_attempts:
                raise StageError(f"{prompt.name}: {attempt} denemede geçerli çıktı yok: {e}") from e
            feedback = (
                "\n\n## Önceki çıktındaki hatalar\n"
                "Aşağıdaki hataları düzelterek çıktının tamamını yeniden üret:\n"
                f"{_errors(e)}"
            )
            continue
        if found:
            _save(prompt, model, attempt, result.output, "llm_warnings", "warnings", found)
        return built
    raise StageError(f"{prompt.name}: geçerli çıktı üretilemedi")  # pragma: no cover


def _save_rejection(
    prompt: Prompt, model: str, attempt: int, output: BaseModel, error: Exception
) -> None:
    _save(prompt, model, attempt, output, "llm_rejections", "errors", _errors(error))


def _save(
    prompt: Prompt,
    model: str,
    attempt: int,
    output: BaseModel,
    folder_name: str,
    key: str,
    value: object,
) -> None:
    folder = call_log_dir() / folder_name  # log_calls_to bloğunda çalıştırma klasörü
    folder.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%S%f")
    record = {
        "prompt_id": prompt.id,
        "model": model,
        "attempt": attempt,
        key: value,
        "output": output.model_dump(mode="json"),
    }
    path = folder / f"{stamp}_{prompt.name}_{attempt}.json"
    path.write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")


def _errors(e: Exception) -> str:
    if isinstance(e, ValidationError):
        return "\n".join(f"- {'.'.join(map(str, err['loc']))}: {err['msg']}" for err in e.errors())
    return f"- {e}"
