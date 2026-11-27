"""OpenAI istemcisi (Responses API, yapılandırılmış çıktı).

`reasoning_effort` verilirse (ör. "none") isteğe `reasoning.effort` olarak eklenir; boşsa
gönderilmez ve model kendi varsayılanını kullanır. Akıl yürütmeyen eski modeller (gpt-4.1,
gpt-4o-mini) bu alanı kabul etmez; onlarla boş bırakılır. Değerlendirmede GPT-6 modelleri
(Luna, Terra) diğer düşünmesiz modellerle aynı koşulda "none" ile çalıştırılır."""

from openai import AsyncOpenAI
from pydantic import BaseModel

from .base import LLMClient, LLMError, LLMUsage


class OpenAIClient(LLMClient):
    provider = "openai"

    def __init__(self, api_key: str, reasoning_effort: str = "") -> None:
        self._client = AsyncOpenAI(api_key=api_key)
        self._reasoning_effort = reasoning_effort

    async def aclose(self) -> None:
        await self._client.close()

    async def _generate[T: BaseModel](
        self, *, system: str, user: str, output_type: type[T], model: str
    ) -> tuple[T, LLMUsage]:
        extra = {"reasoning": {"effort": self._reasoning_effort}} if self._reasoning_effort else {}
        response = await self._client.responses.parse(
            model=model,
            instructions=system,
            input=user,
            text_format=output_type,
            **extra,
        )
        parsed = response.output_parsed
        if parsed is None:
            raise LLMError("OpenAI yapılandırılmış çıktı döndürmedi")
        usage = response.usage
        details = getattr(usage, "output_tokens_details", None)
        return parsed, LLMUsage(
            input_tokens=getattr(usage, "input_tokens", 0) or 0,
            output_tokens=getattr(usage, "output_tokens", 0) or 0,  # akıl yürütme dahil
            thinking_tokens=getattr(details, "reasoning_tokens", 0) or 0,
            model_version=getattr(response, "model", None),
        )
