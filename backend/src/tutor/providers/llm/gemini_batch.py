"""Gemini Batch API ile toplu çağrı (değerlendirme üretimi için).

Batch API aynı isteği yarı fiyatına işler; cevap dakikalar ile saatler arasında gelir. Uygulama
bunu kullanmaz: yalnızca `gemini_batch()` bloğu (`providers/llm/__init__.py`) içinde
`get_llm_client("gemini")` toplu istemci döndürür. Pipeline kodu değişmez: her `generate`
isteği kuyruğa girer; kuyruğa `idle` saniye yeni istek gelmeyince bekleyenler tek batch işi
olarak gönderilir ve iş bitince cevaplar sahiplerine dağıtılır. Şemaya uymayan cevabın yeniden
denemesi bir sonraki batch'e girer.

Çağrı kaydında `batch: true` yazılır; süre kuyruk ve batch beklemesini içerir, modelin hızını
göstermez. Web araması (Mod B) toplu yapılmaz, normal istekle gider.
"""

import asyncio
import logging
import time
from dataclasses import dataclass, field

from google import genai
from google.genai import types
from pydantic import BaseModel

from .base import LLMError, LLMUsage
from .gemini_client import GeminiClient, parse_response

log = logging.getLogger(__name__)

DONE_STATES = {
    types.JobState.JOB_STATE_SUCCEEDED,
    types.JobState.JOB_STATE_PARTIALLY_SUCCEEDED,
    types.JobState.JOB_STATE_FAILED,
    types.JobState.JOB_STATE_CANCELLED,
    types.JobState.JOB_STATE_EXPIRED,
}
OK_STATES = {types.JobState.JOB_STATE_SUCCEEDED, types.JobState.JOB_STATE_PARTIALLY_SUCCEEDED}


@dataclass
class _Pending:
    model: str
    request: types.InlinedRequest
    future: asyncio.Future[types.GenerateContentResponse]


@dataclass
class GeminiBatcher:
    """İstekleri toplayıp batch işi olarak gönderir. `jobs`: gönderilen işlerin adları (bir
    çalıştırma yarıda kesilirse işler Google tarafında sürer ve ücretlendirilir)."""

    api_key: str
    idle: float = 15.0
    poll: float = 30.0
    max_size: int = 500
    jobs: list[str] = field(default_factory=list)

    def __post_init__(self) -> None:
        self.client = genai.Client(api_key=self.api_key)
        self._pending: list[_Pending] = []
        self._last_added = 0.0
        self._flusher: asyncio.Task[None] | None = None
        self._running: set[asyncio.Task[None]] = set()

    async def submit(
        self, model: str, request: types.InlinedRequest
    ) -> types.GenerateContentResponse:
        future: asyncio.Future[types.GenerateContentResponse] = (
            asyncio.get_running_loop().create_future()
        )
        self._pending.append(_Pending(model, request, future))
        self._last_added = time.monotonic()
        if self._flusher is None or self._flusher.done():
            self._flusher = asyncio.create_task(self._flush_when_idle())
        return await future

    async def _flush_when_idle(self) -> None:
        while self._pending:
            wait = self.idle - (time.monotonic() - self._last_added)
            if wait > 0 and len(self._pending) < self.max_size:
                await asyncio.sleep(wait)
                continue
            taken, self._pending = self._pending[: self.max_size], self._pending[self.max_size :]
            by_model: dict[str, list[_Pending]] = {}
            for p in taken:
                by_model.setdefault(p.model, []).append(p)
            for model, items in by_model.items():
                task = asyncio.create_task(self._run(model, items))
                self._running.add(task)
                task.add_done_callback(self._running.discard)

    async def _run(self, model: str, items: list[_Pending]) -> None:
        try:
            job = await self.client.aio.batches.create(
                model=model,
                src=[p.request for p in items],
                config=types.CreateBatchJobConfig(display_name="tutor-eval"),
            )
            self.jobs.append(job.name or "")
            log.info("batch işi gönderildi: %s (%d istek)", job.name, len(items))
            while job.state not in DONE_STATES:
                await asyncio.sleep(self.poll)
                job = await self.client.aio.batches.get(name=job.name or "")
            if job.state not in OK_STATES:
                raise LLMError(f"batch işi {job.name} bitmedi: {job.state} {job.error}")
            responses = (job.dest.inlined_responses if job.dest else None) or []
            if len(responses) != len(items):
                raise LLMError(
                    f"batch işi {job.name}: {len(items)} isteğe {len(responses)} cevap geldi"
                )
            for p, r in zip(items, responses, strict=True):
                if p.future.done():
                    continue
                if r.error or r.response is None:
                    p.future.set_exception(LLMError(f"batch isteği başarısız: {r.error}"))
                else:
                    p.future.set_result(r.response)
        except Exception as e:  # işin bütün istekleri aynı hatayla biter
            error = e if isinstance(e, LLMError) else LLMError(f"{type(e).__name__}: {e}")
            for p in items:
                if not p.future.done():
                    p.future.set_exception(error)

    async def aclose(self) -> None:
        if self._flusher and not self._flusher.done():
            self._flusher.cancel()
        for task in list(self._running):
            task.cancel()
        for p in self._pending:
            if not p.future.done():
                p.future.cancel()
        await self.client.aio.aclose()


def batch_config(system: str, output_type: type[BaseModel]) -> types.GenerateContentConfig:
    """Batch isteğinin ayarları. Normal istekteki `response_json_schema` batch'te yok sayılıyor
    (26 Kasım denemesi: şemadaki alan adları yerine modelin seçtiği adlar geldi); batch şemayı
    yalnızca `response_schema` ile (SDK Pydantic modelini OpenAPI alt kümesine çevirir)
    uyguluyor. Şemanın ifadesi normal istektekinden biraz farklıdır; raporda belirtilir."""
    return types.GenerateContentConfig(
        system_instruction=system,
        response_mime_type="application/json",
        response_schema=output_type,
    )


class GeminiBatchClient(GeminiClient):
    """`generate` isteklerini ortak `GeminiBatcher`'a verir. Bağlantıyı batcher tutar;
    `aclose` bir şey yapmaz (batcher'ı `gemini_batch()` bloğu kapatır)."""

    batch = True

    def __init__(self, batcher: GeminiBatcher) -> None:
        self._batcher = batcher
        self._client = batcher.client

    async def aclose(self) -> None:
        pass

    async def _generate[T: BaseModel](
        self, *, system: str, user: str, output_type: type[T], model: str
    ) -> tuple[T, LLMUsage]:
        request = types.InlinedRequest(contents=user, config=batch_config(system, output_type))
        response = await self._batcher.submit(model, request)
        return parse_response(response, output_type)
