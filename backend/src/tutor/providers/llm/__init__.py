"""LLM sağlayıcı katmanı. Pipeline LLM'e yalnızca bu paket üzerinden gider."""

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

PROVIDERS = ("openai", "gemini", "evren", "anthropic", "local", "mock")


def get_llm_client(provider: str) -> LLMClient:
    """Sağlayıcı istemcisini döndürür. Anahtar (yerel modelde sunucu adresi) tanımlı değilse
    mock istemci döner."""
    if provider == "openai" and settings.openai_api_key:
        from .openai_client import OpenAIClient

        return OpenAIClient(settings.openai_api_key)
    if provider == "gemini" and settings.gemini_api_key:
        from .gemini_client import GeminiClient

        return GeminiClient(settings.gemini_api_key)
    if provider == "evren" and settings.evren_api_key:
        from .evren_client import EvrenClient

        thinking = frozenset(
            m.strip() for m in settings.evren_thinking_models.split(",") if m.strip()
        )
        return EvrenClient(
            settings.evren_api_key, settings.evren_base_url, settings.evren_max_tokens, thinking
        )
    if provider == "local" and settings.local_base_url:
        from .local_client import LocalClient

        thinking = frozenset(
            m.strip() for m in settings.local_thinking_models.split(",") if m.strip()
        )
        return LocalClient(
            settings.local_api_key, settings.local_base_url, settings.local_max_tokens, thinking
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
    "get_llm_client",
    "log_calls_to",
]
