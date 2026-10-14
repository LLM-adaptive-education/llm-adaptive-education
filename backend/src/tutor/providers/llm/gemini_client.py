"""Gemini istemcisi (google-genai, JSON Schema ile yapılandırılmış çıktı)."""

from google import genai
from google.genai import types
from pydantic import BaseModel, ValidationError

from .base import LLMClient, LLMError, LLMUsage


class GeminiClient(LLMClient):
    provider = "gemini"

    def __init__(self, api_key: str) -> None:
        self._client = genai.Client(api_key=api_key)

    async def _generate[T: BaseModel](
        self, *, system: str, user: str, output_type: type[T], model: str
    ) -> tuple[T, LLMUsage]:
        response = await self._client.aio.models.generate_content(
            model=model,
            contents=user,
            config=types.GenerateContentConfig(
                system_instruction=system,
                response_mime_type="application/json",
                response_json_schema=output_type.model_json_schema(),
            ),
        )
        if not response.text:
            raise LLMError("Gemini boş yanıt döndürdü")
        try:
            parsed = output_type.model_validate_json(response.text)
        except ValidationError as e:
            raise LLMError(f"Gemini çıktısı şemaya uymuyor: {e}") from e
        meta = response.usage_metadata
        return parsed, LLMUsage(
            input_tokens=getattr(meta, "prompt_token_count", 0) or 0,
            output_tokens=getattr(meta, "candidates_token_count", 0) or 0,
        )
