"""LLM sağlayıcı katmanı. Pipeline LLM'e yalnızca bu paket üzerinden gider."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from contextvars import ContextVar
from pathlib import Path
from typing import TYPE_CHECKING

from tutor.config import settings

from .base import (
    FoundSource,
    LLMClient,
    LLMError,
    LLMResult,
    LLMUsage,
    call_log_dir,
    log_calls_to,
)
from .mock_client import MOCK_SEARCH_HOST, MockLLMClient, fake_instance

if TYPE_CHECKING:
    from .gemini_batch import GeminiBatcher
    from .openai_batch import OpenAIBatcher

PROVIDERS = ("openai", "gemini", "evren", "anthropic", "alibaba", "local", "mock")

_gemini_batcher: ContextVar["GeminiBatcher | None"] = ContextVar("gemini_batcher", default=None)
_openai_batcher: ContextVar["OpenAIBatcher | None"] = ContextVar("openai_batcher", default=None)


@asynccontextmanager
async def llm_batch(
    *,
    idle: float = 15.0,
    poll: float = 30.0,
    openai_state: Path | None = None,
    openai_wait: bool = True,
) -> AsyncIterator["OpenAIBatcher | None"]:
    """Blok içinde Gemini ve OpenAI'nin yapılandırılmış çıktı çağrıları Batch API ile (yarı
    fiyatına, gecikmeli) yapılır; yalnızca değerlendirme üretimi kullanır (`gemini_batch.py`,
    `openai_batch.py`). Anahtarı olmayan sağlayıcı etkilenmez (mock çalışır). Blok içinde
    başlatılan görevler devralır. Diğer sağlayıcılar normal istekle gider. `openai_state`:
    OpenAI batch işlerinin kaydı; süreç yeniden başlarsa cevaplar oradaki işlerden alınır.
    `openai_wait=False`: OpenAI işleri izlenmez (gönder ve çık). Blok OpenAI batcher'ını
    (anahtar yoksa None) verir."""
    from contextlib import AsyncExitStack

    async with AsyncExitStack() as stack:
        openai = None
        if settings.gemini_api_key:
            from .gemini_batch import GeminiBatcher

            gemini = GeminiBatcher(settings.gemini_api_key, idle=idle, poll=poll)
            stack.push_async_callback(gemini.aclose)
            stack.callback(_gemini_batcher.reset, _gemini_batcher.set(gemini))
        if settings.openai_api_key:
            from .openai_batch import OpenAIBatcher

            openai = OpenAIBatcher(
                settings.openai_api_key,
                idle=idle,
                poll=poll,
                state_path=openai_state,
                wait=openai_wait,
            )
            stack.push_async_callback(openai.aclose)
            stack.callback(_openai_batcher.reset, _openai_batcher.set(openai))
        yield openai


def resolved_provider(provider: str) -> str:
    """İstemci oluşturmadan, `get_llm_client`'ın hangi sağlayıcıyı döndüreceği: anahtar (yerel
    modelde sunucu adresi) yoksa "mock"."""
    configured = {
        "openai": settings.openai_api_key,
        "gemini": settings.gemini_api_key,
        "evren": settings.evren_api_key,
        "anthropic": settings.anthropic_api_key,
        "alibaba": settings.dashscope_api_key,
        "local": settings.local_base_url,
        "mock": "",
    }
    if provider not in configured:
        raise ValueError(f"bilinmeyen LLM sağlayıcısı: {provider}")
    return provider if configured[provider] else "mock"


def get_llm_client(provider: str) -> LLMClient:
    """Sağlayıcı istemcisini döndürür. Anahtar (yerel modelde sunucu adresi) tanımlı değilse
    mock istemci döner."""
    if provider == "openai" and settings.openai_api_key:
        openai_batcher = _openai_batcher.get()
        if openai_batcher is not None:
            from .openai_batch import OpenAIBatchClient

            return OpenAIBatchClient(openai_batcher, settings.openai_reasoning_effort)
        from .openai_client import OpenAIClient

        return OpenAIClient(settings.openai_api_key, settings.openai_reasoning_effort)
    if provider == "gemini" and settings.gemini_api_key:
        batcher = _gemini_batcher.get()
        if batcher is not None:
            from .gemini_batch import GeminiBatchClient

            return GeminiBatchClient(batcher)
        from .gemini_client import GeminiClient

        return GeminiClient(settings.gemini_api_key)
    if provider == "evren" and settings.evren_api_key:
        from .evren_client import EvrenClient

        thinking = frozenset(
            m.strip() for m in settings.evren_thinking_models.split(",") if m.strip()
        )
        return EvrenClient(
            settings.evren_api_key,
            settings.evren_base_url,
            settings.evren_max_tokens,
            thinking,
            max_concurrency=settings.evren_max_concurrency,
            busy_retries=settings.evren_busy_retries,
            max_per_model=settings.evren_max_per_model,
            timeout=settings.evren_timeout_seconds,
        )
    if provider == "alibaba" and settings.dashscope_api_key:
        from .alibaba_client import AlibabaClient

        thinking = frozenset(
            m.strip() for m in settings.alibaba_thinking_models.split(",") if m.strip()
        )
        return AlibabaClient(
            settings.dashscope_api_key,
            settings.alibaba_base_url,
            settings.alibaba_max_tokens,
            thinking,
        )
    if provider == "local" and settings.local_base_url:
        from .local_client import LocalClient

        thinking = frozenset(
            m.strip() for m in settings.local_thinking_models.split(",") if m.strip()
        )
        return LocalClient(
            settings.local_api_key,
            settings.local_base_url,
            settings.local_max_tokens,
            thinking,
            timeout=settings.local_timeout_seconds,
        )
    if provider == "anthropic" and settings.anthropic_api_key:
        from .anthropic_client import AnthropicClient

        return AnthropicClient(settings.anthropic_api_key, settings.anthropic_max_tokens)
    if provider not in PROVIDERS:
        raise ValueError(f"bilinmeyen LLM sağlayıcısı: {provider}")
    return MockLLMClient()


__all__ = [
    "PROVIDERS",
    "call_log_dir",
    "FoundSource",
    "LLMClient",
    "LLMError",
    "LLMResult",
    "LLMUsage",
    "MOCK_SEARCH_HOST",
    "MockLLMClient",
    "fake_instance",
    "llm_batch",
    "get_llm_client",
    "resolved_provider",
    "log_calls_to",
]
