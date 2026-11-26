"""OpenAI istemcisi (Responses API, yapılandırılmış çıktı)."""

from openai import AsyncOpenAI
from pydantic import BaseModel

from .base import LLMClient, LLMError, LLMUsage


class OpenAIClient(LLMClient):
    provider = "openai"

    def __init__(self, api_key: str) -> None:
        self._client = AsyncOpenAI(api_key=api_key)

    async def aclose(self) -> None:
        await self._client.close()

    async def _generate[T: BaseModel](
        self, *, system: str, user: str, output_type: type[T], model: str
    ) -> tuple[T, LLMUsage]:
        response = await self._client.responses.parse(
            model=model,
            instructions=system,
            input=user,
            text_format=output_type,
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
