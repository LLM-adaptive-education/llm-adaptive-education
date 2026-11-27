"""EVREN (SSYZ) istemcisi: yurt içinde barındırılan açık ağırlıklı modeller, OpenAI uyumlu API.

Chat Completions + `response_format: json_schema` kullanılır; dönen metin Pydantic ile
doğrulanır. Düşünme modu varsayılan olarak kapatılır (`chat_template_kwargs.enable_thinking`);
yalnızca `thinking_models` listesindeki modellerde açık kalır. Akıl yürüten modeller
`max_tokens` bütçesini düşünme ve cevap arasında paylaştığı için bütçe geniş tutulur; cevaba
karışan `<think>` bloğu atılır.
Yoğunlukta hesap bütün modellerde toplam en fazla 4, yoğun bir modelde en fazla 2 eşzamanlı
istek açabilir (aşılırsa 429 `fair_share_limit_exceeded`); model doluysa 503
`model_capacity_exhausted` döner (27 Kasım değerlendirme üretimi). Bu yüzden istemci eşzamanlı
isteği toplamda `max_concurrency`, model başına `max_per_model` ile sınırlar (sınırlar bütün
istemci örneklerinde ortaktır) ve 429/503'te EVREN'in bildirdiği `resets_at` zamanına kadar
bekleyip en fazla `busy_retries` kez yeniden dener. Bekleme süresi `LLMUsage.wait_ms`'e yazılır;
hız ölçümünde çıkarılır. Denemeler bitince hata `LLMError` olarak yükselir."""

import asyncio
import re
import time
from collections.abc import AsyncIterator
from contextlib import AsyncExitStack, asynccontextmanager
from datetime import UTC, datetime

from openai import AsyncOpenAI, InternalServerError, RateLimitError
from pydantic import BaseModel, ValidationError

from .base import LLMClient, LLMError, LLMUsage

_THINK = re.compile(r"<think>.*?</think>", re.S)
_FENCE = re.compile(r"^```(?:json)?\s*|\s*```$")


# (sağlayıcı, model ya da "" = toplam, event loop) → sınır
_slots: dict[tuple[str, str, int], asyncio.Semaphore] = {}


def _retry_after(error: Exception, attempt: int) -> float:
    """429/503'ten sonra beklenecek saniye: EVREN `resets_at` bildiriyorsa ona kadar, yoksa
    artan bekleme; 5–120 sn arasında."""
    wait = 15.0 * (attempt + 1)
    body = getattr(error, "body", None)
    info = body.get("evren") if isinstance(body, dict) else None
    if isinstance(info, dict) and info.get("resets_at"):
        try:
            reset = datetime.fromisoformat(info["resets_at"].replace("Z", "+00:00"))
            wait = (reset - datetime.now(UTC)).total_seconds() + 1
        except ValueError:
            pass
    return min(max(wait, 5.0), 120.0)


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
        max_concurrency: int = 0,
        busy_retries: int = 0,
        max_per_model: int = 0,
        timeout: float = 600,
    ) -> None:
        self._client = AsyncOpenAI(api_key=api_key, base_url=base_url, timeout=timeout)
        self._max_tokens = max_tokens
        self._thinking_models = thinking_models
        self._max_concurrency = max_concurrency  # 0: sınır yok
        self._max_per_model = max_per_model  # 0: sınır yok
        self._busy_retries = busy_retries

    def _sem(self, model: str, limit: int) -> asyncio.Semaphore:
        key = (self.provider, model, id(asyncio.get_running_loop()))
        return _slots.setdefault(key, asyncio.Semaphore(limit))

    @asynccontextmanager
    async def _slot(self, model: str) -> AsyncIterator[None]:
        """Önce modelin, sonra toplam sınırın sırası (model sırası beklenirken toplam sınırdan
        yer tutulmaz)."""
        async with AsyncExitStack() as stack:
            if self._max_per_model:
                await stack.enter_async_context(self._sem(model, self._max_per_model))
            if self._max_concurrency:
                await stack.enter_async_context(self._sem("", self._max_concurrency))
            yield

    async def _create(self, **kwargs):
        """İstek; sınır doluysa sıra bekler, 429/503'te bekleyip yeniden dener. Dönüş: cevap ve
        sırada/beklemede geçen milisaniye."""
        waited = 0.0
        for attempt in range(self._busy_retries + 1):
            queued = time.perf_counter()
            async with self._slot(kwargs["model"]):
                waited += time.perf_counter() - queued
                try:
                    return await self._client.chat.completions.create(**kwargs), int(waited * 1000)
                except (RateLimitError, InternalServerError) as e:
                    busy = getattr(e, "status_code", None) in (429, 503)
                    if not busy or attempt == self._busy_retries:
                        raise
                    pause = _retry_after(e, attempt)
            await asyncio.sleep(pause)
            waited += pause
        raise AssertionError("ulaşılmaz")

    async def aclose(self) -> None:
        await self._client.close()

    def _extra_body(self, model: str) -> dict:
        """Düşünme ayarı; vLLM tabanlı sunucular sohbet şablonu parametresiyle alır."""
        return {"chat_template_kwargs": {"enable_thinking": model in self._thinking_models}}

    async def _generate[T: BaseModel](
        self, *, system: str, user: str, output_type: type[T], model: str
    ) -> tuple[T, LLMUsage]:
        response, wait_ms = await self._create(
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
            wait_ms=wait_ms,
        )
