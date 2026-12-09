"""OpenAI Batch API ile toplu çağrı (değerlendirme üretimi için).

Gemini'deki gibi (`gemini_batch.py`): aynı istek yarı fiyatına işlenir, cevap dakikalar ile
saatler arasında gelir; uygulama kullanmaz. `llm_batch()` bloğu (`providers/llm/__init__.py`)
içinde `get_llm_client("openai")` toplu istemci döndürür. Her `generate` isteği kuyruğa girer;
kuyruğa `idle` saniye yeni istek gelmeyince bekleyenler model başına bir JSONL dosyası olarak
yüklenir ve `/v1/responses` uç noktasına tek batch işi olarak gönderilir (OpenAI bir dosyada
tek model kabul eder). İş bitince çıktı dosyası okunur, cevaplar sahiplerine dağıtılır.
Şemaya uymayan cevabın yeniden denemesi bir sonraki batch'e girer.

Süreç kapanırsa (bilgisayar kapandı) batch işleri OpenAI'de sürer. `state_path` verilirse
gönderilen her işin kimliği ve isteklerinin anahtarı (çağrı kaydı klasörü + istek gövdesinin
özeti) bu dosyaya yazılır. Yeniden başlatınca dosyadaki işler sorgulanır: aynı anahtarlı istek
yeniden gönderilmez, cevabı o işten alınır (iş bitmemişse bitmesi beklenir). Kullanılan her
cevap dosyada işaretlenir; böylece şemaya uymayan bir cevap yeniden denemede tekrar
kullanılmaz, yeni istek gider.

`wait=False` (gönder ve çık): kayıttaki işlerin durumu bir kez sorulur; bitmişlerin cevapları
dağıtılır, bitmemişlerin istekleri beklemede kalır, yeni istekler gönderilir ama izlenmez.
Çağıran `settled()` ile her şey gönderilip ortalık durulunca süreci bitirir; sonraki
çalıştırma kalan cevapları alır. Böylece arka planda izleyen bir süreç gerekmez.

Bağlantı kopması gibi geçici hatalar işin başarısız olduğu anlamına gelmez: izlerken sorgu
yeniden denenir, istek yeniden gönderilmez (1 Aralık'ta bir bağlantı hatası bütün istekleri
ikinci kez göndermişti).

İsteğin gövdesi normal istekteki (`responses.parse`) ile aynıdır: SDK'nın Pydantic modelinden
ürettiği katı JSON şeması (`text.format`) ve varsa `reasoning.effort`. Gemini'deki şema farkı
burada yoktur.
"""

import asyncio
import hashlib
import json
import logging
import time
import uuid
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from openai import (
    APIConnectionError,
    APITimeoutError,
    AsyncOpenAI,
    InternalServerError,
    RateLimitError,
)
from openai.lib._parsing._responses import type_to_text_format_param
from pydantic import BaseModel, ValidationError

from .base import LLMError, LLMUsage, call_log_dir
from .openai_client import OpenAIClient

log = logging.getLogger(__name__)

ENDPOINT = "/v1/responses"
DONE_STATES = {"completed", "failed", "expired", "cancelled"}
# işin başarısız olduğunu göstermeyen hatalar: sorgu yeniden denenir
TRANSIENT = (APIConnectionError, APITimeoutError, InternalServerError, RateLimitError)

Row = dict[str, Any] | LLMError  # çıktı/hata dosyasının satırı ya da işin hatası


def request_key(body: dict[str, Any]) -> str:
    """İsteğin anahtarı: aynı çalıştırmanın (çağrı kaydı klasörü) aynı isteği."""
    data = json.dumps({"dir": str(call_log_dir()), "body": body}, sort_keys=True)
    return hashlib.sha256(data.encode("utf-8")).hexdigest()


def row_body(row: Row) -> dict[str, Any]:
    """Satırdan cevabın gövdesi; başarısızsa `LLMError`."""
    if isinstance(row, LLMError):
        raise row
    response = row.get("response") or {}
    if row.get("error") or response.get("status_code") != 200:
        error = row.get("error") or (response.get("body") or {}).get("error")
        raise LLMError(f"OpenAI batch isteği başarısız: {error}")
    return response["body"]


@dataclass
class _Pending:
    custom_id: str
    key: str
    model: str
    body: dict[str, Any]
    future: asyncio.Future[Row]


@dataclass
class OpenAIBatcher:
    """İstekleri toplayıp batch işi olarak gönderir. `jobs`: bu süreçte gönderilen işlerin
    kimlikleri. `state_path`: süreç kapanınca cevapları geri almak için işlerin kaydı.
    `wait`: False ise işler izlenmez (gönder ve çık, modül açıklaması)."""

    api_key: str
    idle: float = 15.0
    poll: float = 30.0
    max_size: int = 1000
    state_path: Path | None = None
    wait: bool = True
    jobs: list[str] = field(default_factory=list)

    def __post_init__(self) -> None:
        self.client = AsyncOpenAI(api_key=self.api_key)
        self._pending: list[_Pending] = []
        self._last_added = 0.0
        self._flusher: asyncio.Task[None] | None = None
        self._running: set[asyncio.Task[None]] = set()
        self._state: dict[str, Any] = {"batches": {}, "used": []}
        if self.state_path and self.state_path.exists():
            self._state = json.loads(self.state_path.read_text(encoding="utf-8"))
        self._used: set[str] = set(self._state["used"])
        # önceki süreçten kalan işler: anahtar → hazır satırlar / henüz gelmemiş satır sayısı
        self._ready: dict[str, list[tuple[str, Row]]] = {}
        self._expected: dict[str, int] = {}
        self._waiters: dict[str, list[asyncio.Future[tuple[str, Row]]]] = {}
        self._restored: asyncio.Task[None] | None = None
        self._sending = 0
        self._last_activity = time.monotonic()
        self._used_ok: dict[str, str] = {}  # bu süreçte kullanılan başarılı cevap → çağrı klasörü
        self.sent = 0  # bu süreçte gönderilen istek sayısı
        self.received = 0  # bu süreçte kullanılan cevap sayısı

    def _save(self) -> None:
        if not self.state_path:
            return
        self._state["used"] = sorted(self._used)
        self.state_path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.state_path.with_suffix(".tmp")
        tmp.write_text(json.dumps(self._state, indent=1), encoding="utf-8")
        tmp.replace(self.state_path)

    def _use(self, custom_id: str) -> None:
        self._used.add(custom_id)
        self.received += 1
        self._last_activity = time.monotonic()
        self._save()

    def release(self, finished: Callable[[str], bool]) -> int:
        """Gönder ve çık: bitmeyen çalıştırmaların (`finished(klasör)` False) kullandığı başarılı
        cevapları kullanılmamış sayar; çalıştırma sonra baştan kurulunca aynı istekler yeniden
        gönderilmez, cevaplar kayıttan alınır. Dönüş: geri alınan cevap sayısı."""
        back = [cid for cid, d in self._used_ok.items() if not finished(d)]
        for cid in back:
            self._used.discard(cid)
            del self._used_ok[cid]
        if back:
            self._save()
        return len(back)

    def waiting(self) -> int:
        """Gönderilmiş, cevabı henüz gelmemiş istek sayısı (kayıttakiler dahil)."""
        own = sum(
            1
            for info in self._state["batches"].values()
            for cid in info["ids"]
            if cid not in self._used
        )
        ready = sum(len(rows) for rows in self._ready.values())
        return own - ready

    async def settled(self, quiet: float = 60.0, check: float = 5.0) -> None:
        """Kuyruk boş, gönderim sürmüyor ve `quiet` saniyedir yeni istek ya da cevap yoksa
        döner (gönder ve çık modunda çalıştırmayı bitirmek için)."""
        while True:
            await asyncio.sleep(check)
            idle = time.monotonic() - self._last_activity
            restored = self._restored is not None and self._restored.done()
            if restored and not self._pending and not self._sending and idle >= quiet:
                return

    async def _restore(self) -> None:
        """Kayıttaki işlerin kullanılmamış istekleri beklenen satır olarak sayılır; işler
        arka planda izlenir."""
        for batch_id, info in self._state["batches"].items():
            ids = {cid: key for cid, key in info["ids"].items() if cid not in self._used}
            if not ids:
                continue
            for key in ids.values():
                self._expected[key] = self._expected.get(key, 0) + 1
            log.info("OpenAI batch işi kayıttan: %s (%d istek)", batch_id, len(ids))
            if self.wait:
                self._spawn(self._watch(batch_id, ids))
            else:
                await self._check_once(batch_id, ids)

    async def _check_once(self, batch_id: str, ids: dict[str, str]) -> None:
        """Gönder ve çık: iş bitmişse satırları dağıtır; bitmemişse (ya da sorgu geçici bir
        hatayla başarısızsa) istekler beklemede kalır."""
        try:
            job = await self.client.batches.retrieve(batch_id)
            if job.status not in DONE_STATES:
                return
            rows, missing = await self._rows(batch_id, job)
        except TRANSIENT as e:
            log.warning("OpenAI batch işi %s sorgulanamadı: %s", batch_id, e)
            return
        self._deliver(ids, rows, missing)

    def _spawn(self, coro) -> None:
        task = asyncio.create_task(coro)
        self._running.add(task)
        task.add_done_callback(self._running.discard)

    async def submit(self, model: str, body: dict[str, Any]) -> dict[str, Any]:
        """İsteği kuyruğa koyar (kayıtta aynı istek varsa onun cevabını bekler); dönüş: cevabın
        gövdesi (Responses API nesnesi, sözlük)."""
        self._last_activity = time.monotonic()
        if self._restored is None:
            self._restored = asyncio.create_task(self._restore())
        await self._restored
        key = request_key(body)
        if self._ready.get(key):
            custom_id, row = self._ready[key].pop(0)
        elif self._expected.get(key, 0) > 0:
            self._expected[key] -= 1
            waiter: asyncio.Future[tuple[str, Row]] = asyncio.get_running_loop().create_future()
            self._waiters.setdefault(key, []).append(waiter)
            custom_id, row = await waiter
        else:
            custom_id = uuid.uuid4().hex
            future: asyncio.Future[Row] = asyncio.get_running_loop().create_future()
            self._pending.append(_Pending(custom_id, key, model, body, future))
            self._last_added = time.monotonic()
            if self._flusher is None or self._flusher.done():
                self._flusher = asyncio.create_task(self._flush_when_idle())
            row = await future
        self._use(custom_id)
        if not isinstance(row, LLMError) and not row.get("error"):
            self._used_ok[custom_id] = str(call_log_dir())
        return row_body(row)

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
                self._sending += 1
                self._spawn(self._send(items))

    async def _send(self, items: list[_Pending]) -> None:
        try:
            await self._upload(items)
        finally:
            self._sending -= 1
            self._last_activity = time.monotonic()

    async def _upload(self, items: list[_Pending]) -> None:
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
        except Exception as e:  # gönderilemedi: bütün istekler aynı hatayla biter
            error = e if isinstance(e, LLMError) else LLMError(f"{type(e).__name__}: {e}")
            for p in items:
                if not p.future.done():
                    p.future.set_exception(error)
            return
        self.jobs.append(job.id)
        self._state["batches"][job.id] = {
            "model": items[0].model,
            "ids": {p.custom_id: p.key for p in items},
        }
        self._save()
        self.sent += len(items)
        log.info("OpenAI batch işi gönderildi: %s (%d istek)", job.id, len(items))
        if self.wait:
            self._spawn(self._watch(job.id, {p.custom_id: p.key for p in items}, items))

    async def _retrying(self, call):
        """Geçici hatada (bağlantı kopması vb.) `poll` saniye sonra yeniden sorar."""
        while True:
            try:
                return await call()
            except TRANSIENT as e:
                log.warning("OpenAI batch sorgusu başarısız, yeniden denenecek: %s", e)
                await asyncio.sleep(self.poll)

    async def _rows(self, batch_id: str, job) -> tuple[dict[str, Row], LLMError]:
        """Bitmiş işin çıktı ve hata dosyalarındaki satırlar; eksik satırlar için hata."""
        rows: dict[str, Row] = {}
        for file_id in (job.output_file_id, job.error_file_id):
            if file_id:
                content = await self._retrying(lambda f=file_id: self.client.files.content(f))
                for line in content.text.splitlines():
                    if line.strip():
                        row = json.loads(line)
                        rows[row["custom_id"]] = row
        return rows, LLMError(f"OpenAI batch işi {batch_id} ({job.status}): cevap yok {job.errors}")

    async def _watch(
        self, batch_id: str, ids: dict[str, str], items: list[_Pending] | None = None
    ) -> None:
        """İş bitene kadar bekler, satırları dağıtır: bu süreçte gönderilen istekler kendi
        future'larına, kayıttan gelenler anahtarlarını bekleyenlere ya da hazır listesine."""
        rows: dict[str, Row] = {}
        try:
            job = await self._retrying(lambda: self.client.batches.retrieve(batch_id))
            while job.status not in DONE_STATES:
                await asyncio.sleep(self.poll)
                job = await self._retrying(lambda: self.client.batches.retrieve(batch_id))
            rows, missing = await self._rows(batch_id, job)
        except Exception as e:  # kalıcı hata (ör. iş bulunamadı)
            missing = e if isinstance(e, LLMError) else LLMError(f"{type(e).__name__}: {e}")
        self._deliver(ids, rows, missing, items)

    def _deliver(
        self,
        ids: dict[str, str],
        rows: dict[str, Row],
        missing: LLMError,
        items: list[_Pending] | None = None,
    ) -> None:
        self._last_activity = time.monotonic()
        own = {p.custom_id: p for p in items or []}
        for custom_id, key in ids.items():
            row = rows.get(custom_id, missing)
            if custom_id in own:
                if not own[custom_id].future.done():
                    own[custom_id].future.set_result(row)
            elif self._waiters.get(key):
                self._waiters[key].pop(0).set_result((custom_id, row))
            else:
                self._expected[key] -= 1
                self._ready.setdefault(key, []).append((custom_id, row))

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
