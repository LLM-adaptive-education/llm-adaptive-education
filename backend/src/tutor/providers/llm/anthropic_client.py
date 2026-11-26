"""Anthropic (Claude) istemcisi: Messages API, Pydantic modeliyle yapılandırılmış çıktı.

Konu paketi gibi uzun çıktılar (10 bin tokenın üstü) HTTP zaman aşımına takılmasın diye akışla
(stream) istenir; cevap tamamlanınca bütün mesaj alınır. Ret (`refusal`) için başka modele
geçilmez: değerlendirmede çıktının hangi modelden geldiği belli olmalı."""

from anthropic import AsyncAnthropic
from pydantic import BaseModel, ValidationError

from .base import LLMClient, LLMError, LLMUsage


class AnthropicClient(LLMClient):
    provider = "anthropic"

    def __init__(self, api_key: str, max_tokens: int) -> None:
        self._client = AsyncAnthropic(api_key=api_key)
        self._max_tokens = max_tokens

    async def aclose(self) -> None:
        await self._client.close()

    async def _generate[T: BaseModel](
        self, *, system: str, user: str, output_type: type[T], model: str
    ) -> tuple[T, LLMUsage]:
        async with self._client.messages.stream(
            model=model,
            max_tokens=self._max_tokens,
            system=system,
            messages=[{"role": "user", "content": user}],
            output_format=output_type,
        ) as stream:
            message = await stream.get_final_message()
        if message.stop_reason == "refusal":
            category = message.stop_details.category if message.stop_details else None
            raise LLMError(f"Claude isteği reddetti (kategori: {category})")
        if message.stop_reason == "max_tokens":
            raise LLMError(f"Claude çıktısı {self._max_tokens} token sınırında kesildi")
        text = next((b.text for b in message.content if b.type == "text"), "")
        if not text:
            raise LLMError("Claude boş yanıt döndürdü")
        try:
            parsed = output_type.model_validate_json(text)
        except ValidationError as e:
            raise LLMError(f"Claude çıktısı şemaya uymuyor: {e}", raw=text) from e
        return parsed, LLMUsage(
            input_tokens=message.usage.input_tokens,
            output_tokens=message.usage.output_tokens,  # düşünme dahil; ayrı sayı bildirilmiyor
            model_version=message.model,
        )
