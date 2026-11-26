"""EVREN (SSYZ) istemcisi: yurt içinde barındırılan açık ağırlıklı modeller, OpenAI uyumlu API.

Chat Completions + `response_format: json_schema` kullanılır; dönen metin Pydantic ile
doğrulanır. Düşünme modu varsayılan olarak kapatılır (`chat_template_kwargs.enable_thinking`);
yalnızca `thinking_models` listesindeki modellerde açık kalır. Akıl yürüten modeller
`max_tokens` bütçesini düşünme ve cevap arasında paylaştığı için bütçe geniş tutulur; cevaba
karışan `<think>` bloğu atılır.
Kota bitince 429, servis meşgulse 503 döner; ikisi de `LLMError` olarak yükselir."""

import re

from openai import AsyncOpenAI
from pydantic import BaseModel, ValidationError

from .base import LLMClient, LLMError, LLMUsage

_THINK = re.compile(r"<think>.*?</think>", re.S)
_FENCE = re.compile(r"^```(?:json)?\s*|\s*```$")


def extract_json(text: str) -> str:
    """Model cevabından JSON gövdesini ayıklar (düşünme bloğu ve kod çiti temizlenir)."""
    text = _THINK.sub("", text).strip()
    return _FENCE.sub("", text).strip()


class EvrenClient(LLMClient):
    provider = "evren"
    label = "EVREN"  # hata mesajlarında

    def __init__(
        self,
        api_key: str,
        base_url: str,
        max_tokens: int,
        thinking_models: frozenset[str] = frozenset(),
    ) -> None:
        self._client = AsyncOpenAI(api_key=api_key, base_url=base_url, timeout=600)
        self._max_tokens = max_tokens
        self._thinking_models = thinking_models

    async def aclose(self) -> None:
        await self._client.close()

    def _extra_body(self, model: str) -> dict:
        """Düşünme ayarı; vLLM tabanlı sunucular sohbet şablonu parametresiyle alır."""
        return {"chat_template_kwargs": {"enable_thinking": model in self._thinking_models}}

    async def _generate[T: BaseModel](
        self, *, system: str, user: str, output_type: type[T], model: str
    ) -> tuple[T, LLMUsage]:
        response = await self._client.chat.completions.create(
            model=model,
            messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
            response_format={
                "type": "json_schema",
                "json_schema": {
                    "name": output_type.__name__,
                    "schema": output_type.model_json_schema(),
                    "strict": True,
                },
            },
            max_tokens=self._max_tokens,
            extra_body=self._extra_body(model),
        )
        choice = response.choices[0]
        content = choice.message.content or ""
        if not content.strip():
            raise LLMError(
                f"{self.label} boş yanıt döndürdü (finish_reason={choice.finish_reason}); "
                "max_tokens düşünmeye yetmemiş olabilir"
            )
        try:
            parsed = output_type.model_validate_json(extract_json(content))
        except ValidationError as e:
            cut = " (yanıt max_tokens'ta kesildi)" if choice.finish_reason == "length" else ""
            raise LLMError(f"{self.label} çıktısı şemaya uymuyor{cut}: {e}", raw=content) from e
        usage = response.usage
        details = getattr(usage, "completion_tokens_details", None)
        return parsed, LLMUsage(
            input_tokens=getattr(usage, "prompt_tokens", 0) or 0,
            output_tokens=getattr(usage, "completion_tokens", 0) or 0,  # düşünme dahil
            thinking_tokens=getattr(details, "reasoning_tokens", 0) or 0,
            model_version=getattr(response, "model", None),
        )
