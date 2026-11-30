"""OpenAI Batch API ile toplu çağrı (değerlendirme üretimi için).

Gemini'deki gibi (`gemini_batch.py`): aynı istek yarı fiyatına işlenir, cevap dakikalar ile
saatler arasında gelir; uygulama kullanmaz. `llm_batch()` bloğu (`providers/llm/__init__.py`)
içinde `get_llm_client("openai")` toplu istemci döndürür. Her `generate` isteği kuyruğa girer;
kuyruğa `idle` saniye yeni istek gelmeyince bekleyenler model başına bir JSONL dosyası olarak
yüklenir ve `/v1/responses` uç noktasına tek batch işi olarak gönderilir (OpenAI bir dosyada
tek model kabul eder). İş bitince çıktı dosyası okunur, cevaplar `custom_id` ile sahiplerine
dağıtılır. Şemaya uymayan cevabın yeniden denemesi bir sonraki batch'e girer.

İsteğin gövdesi normal istekteki (`responses.parse`) ile aynıdır: SDK'nın Pydantic modelinden
ürettiği katı JSON şeması (`text.format`) ve varsa `reasoning.effort`. Gemini'deki şema farkı
burada yoktur.
"""

import asyncio
import json
import logging
import time
import uuid
from dataclasses import dataclass, field
from typing import Any

from openai import AsyncOpenAI
from openai.lib._parsing._responses import type_to_text_format_param
from pydantic import BaseModel, ValidationError

from .base import LLMError, LLMUsage
from .openai_client import OpenAIClient

log = logging.getLogger(__name__)

ENDPOINT = "/v1/responses"
DONE_STATES = {"completed", "failed", "expired", "cancelled"}


@dataclass
class _Pending:
    custom_id: str
    model: str
    body: dict[str, Any]
    future: asyncio.Future[dict[str, Any]]


@dataclass
class OpenAIBatcher:
    """İstekleri toplayıp batch işi olarak gönderir. `jobs`: gönderilen işlerin kimlikleri
    (bir çalıştırma yarıda kesilirse işler OpenAI tarafında sürer ve ücretlendirilir)."""

    api_key: str
    idle: float = 15.0
    poll: float = 30.0
    max_size: int = 1000
    jobs: list[str] = field(default_factory=list)

    def __post_init__(self) -> None:
        self.client = AsyncOpenAI(api_key=self.api_key)
        self._pending: list[_Pending] = []
        self._last_added = 0.0
        self._flusher: asyncio.Task[None] | None = None
        self._running: set[asyncio.Task[None]] = set()

    async def submit(self, model: str, body: dict[str, Any]) -> dict[str, Any]:
        """İsteği kuyruğa koyar; dönüş: cevabın gövdesi (Responses API nesnesi, sözlük)."""
        future: asyncio.Future[dict[str, Any]] = asyncio.get_running_loop().create_future()
        self._pending.append(_Pending(uuid.uuid4().hex, model, body, future))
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
            for items in by_model.values():
                task = asyncio.create_task(self._run(items))
                self._running.add(task)
                task.add_done_callback(self._running.discard)

    async def _run(self, items: list[_Pending]) -> None:
        try:
            lines = [
                json.dumps(
                    {"custom_id": p.custom_id, "method": "POST", "url": ENDPOINT, "body": p.body},
                    ensure_ascii=False,
                )
                for p in items
            ]
            data = ("\n".join(lines) + "\n").encode("utf-8")
            upload = await self.client.files.create(
                file=("tutor-eval.jsonl", data), purpose="batch"
            )
            job = await self.client.batches.create(
                input_file_id=upload.id,
                endpoint=ENDPOINT,
                completion_window="24h",
                metadata={"source": "tutor-eval"},
            )
            self.jobs.append(job.id)
            log.info("OpenAI batch işi gönderildi: %s (%d istek)", job.id, len(items))
            while job.status not in DONE_STATES:
                await asyncio.sleep(self.poll)
                job = await self.client.batches.retrieve(job.id)
            results: dict[str, dict[str, Any]] = {}
            for file_id in (job.output_file_id, job.error_file_id):
                if file_id:
                    content = await self.client.files.content(file_id)
                    for line in content.text.splitlines():
                        if line.strip():
                            row = json.loads(line)
                            results[row["custom_id"]] = row
            for p in items:
                if p.future.done():
                    continue
                row = results.get(p.custom_id)
                response = (row or {}).get("response") or {}
                if row is None:
                    message = f"OpenAI batch işi {job.id} ({job.status}): cevap yok {job.errors}"
                    p.future.set_exception(LLMError(message))
                elif row.get("error") or response.get("status_code") != 200:
                    error = row.get("error") or (response.get("body") or {}).get("error")
                    p.future.set_exception(LLMError(f"OpenAI batch isteği başarısız: {error}"))
                else:
                    p.future.set_result(response["body"])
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
        await self.client.close()


def request_body(
    *, system: str, user: str, output_type: type[BaseModel], model: str, reasoning_effort: str
) -> dict[str, Any]:
    """`responses.parse` ile gönderilen gövdenin aynısı."""
    body: dict[str, Any] = {
        "model": model,
        "instructions": system,
        "input": user,
        "text": {"format": type_to_text_format_param(output_type)},
    }
    if reasoning_effort:
        body["reasoning"] = {"effort": reasoning_effort}
    return body


def parse_body[T: BaseModel](body: dict[str, Any], output_type: type[T]) -> tuple[T, LLMUsage]:
    """Batch cevabının gövdesinden (Responses nesnesi) çıktı ve kullanım."""
    texts = [
        c.get("text", "")
        for item in body.get("output") or []
        if item.get("type") == "message"
        for c in item.get("content") or []
        if c.get("type") == "output_text"
    ]
    if not texts:
        raise LLMError(f"OpenAI yapılandırılmış çıktı döndürmedi (status={body.get('status')})")
    raw = "".join(texts)
    try:
        parsed = output_type.model_validate_json(raw)
    except ValidationError as e:
        raise LLMError(f"OpenAI çıktısı şemaya uymuyor: {e}", raw=raw) from e
    usage = body.get("usage") or {}
    details = usage.get("output_tokens_details") or {}
    return parsed, LLMUsage(
        input_tokens=usage.get("input_tokens", 0) or 0,
        output_tokens=usage.get("output_tokens", 0) or 0,  # akıl yürütme dahil
        thinking_tokens=details.get("reasoning_tokens", 0) or 0,
        model_version=body.get("model"),
    )


class OpenAIBatchClient(OpenAIClient):
    """`generate` isteklerini ortak `OpenAIBatcher`'a verir. Bağlantıyı batcher tutar;
    `aclose` bir şey yapmaz (batcher'ı `llm_batch()` bloğu kapatır)."""

    batch = True

    def __init__(self, batcher: OpenAIBatcher, reasoning_effort: str = "") -> None:
        self._batcher = batcher
        self._client = batcher.client
        self._reasoning_effort = reasoning_effort

    async def aclose(self) -> None:
        pass

    async def _generate[T: BaseModel](
        self, *, system: str, user: str, output_type: type[T], model: str
    ) -> tuple[T, LLMUsage]:
        body = request_body(
            system=system,
            user=user,
            output_type=output_type,
            model=model,
            reasoning_effort=self._reasoning_effort,
        )
        return parse_body(await self._batcher.submit(model, body), output_type)
