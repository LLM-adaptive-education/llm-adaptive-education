"""Gemini istemcisi (google-genai, JSON Schema ile yapılandırılmış çıktı)."""

from google import genai
from google.genai import types
from pydantic import BaseModel, ValidationError

from .base import FoundSource, LLMClient, LLMError, LLMUsage


class GeminiClient(LLMClient):
    provider = "gemini"

    def __init__(self, api_key: str) -> None:
        self._client = genai.Client(api_key=api_key)

    async def aclose(self) -> None:
        await self._client.aio.aclose()

    async def _generate[T: BaseModel](
        self, *, system: str, user: str, output_type: type[T], model: str
    ) -> tuple[T, LLMUsage]:
        response = await self._client.aio.models.generate_content(
            model=model, contents=user, config=json_config(system, output_type)
        )
        return parse_response(response, output_type)

    async def _search(
        self, *, system: str, user: str, model: str
    ) -> tuple[list[FoundSource], LLMUsage]:
        """Google Search aracıyla arama. Gemini 2.5'te araç ile JSON şeması birlikte
        kullanılamaz (25 Kasım denemesi); bu yüzden metin cevabı kullanılmaz, kaynaklar
        cevabın kaynak listesinden (grounding metadata) alınır. Başlık genellikle alan adıdır."""
        response = await self._client.aio.models.generate_content(
            model=model,
            contents=user,
            config=types.GenerateContentConfig(
                system_instruction=system,
                tools=[types.Tool(google_search=types.GoogleSearch())],
            ),
        )
        meta = response.candidates[0].grounding_metadata if response.candidates else None
        found: list[FoundSource] = []
        seen: set[str] = set()
        for chunk in (meta.grounding_chunks or []) if meta else []:
            web = chunk.web
            if web and web.uri and web.uri not in seen:
                seen.add(web.uri)
                found.append(FoundSource(url=web.uri, title=web.title or web.uri))
        if not found:
            raise LLMError("Gemini araması kaynak döndürmedi")
        return found, _usage(response)


def json_config(system: str, output_type: type[BaseModel]) -> types.GenerateContentConfig:
    """Yapılandırılmış (JSON Schema) çıktı isteğinin ayarları; toplu istemci de kullanır."""
    return types.GenerateContentConfig(
        system_instruction=system,
        response_mime_type="application/json",
        response_json_schema=output_type.model_json_schema(),
    )


def parse_response[T: BaseModel](
    response: types.GenerateContentResponse, output_type: type[T]
) -> tuple[T, LLMUsage]:
    """Cevabı şemaya göre doğrular; toplu istemci de kullanır."""
    if not response.text:
        raise LLMError("Gemini boş yanıt döndürdü")
    try:
        parsed = output_type.model_validate_json(response.text)
    except ValidationError as e:
        raise LLMError(f"Gemini çıktısı şemaya uymuyor: {e}", raw=response.text) from e
    return parsed, _usage(response)


def _usage(response: types.GenerateContentResponse) -> LLMUsage:
    """Gemini düşünme token'larını cevap token'larından ayrı bildirir; ikisi de çıktı olarak
    ücretlendirilir, bu yüzden `output_tokens` ikisinin toplamıdır."""
    meta = response.usage_metadata
    thinking = getattr(meta, "thoughts_token_count", 0) or 0
    return LLMUsage(
        input_tokens=getattr(meta, "prompt_token_count", 0) or 0,
        output_tokens=(getattr(meta, "candidates_token_count", 0) or 0) + thinking,
        thinking_tokens=thinking,
        model_version=getattr(response, "model_version", None),
    )
