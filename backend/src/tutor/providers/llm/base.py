"""LLM sağlayıcıları için ortak arayüz.

Her çağrı yapılandırılmış çıktı ister ve sonucu Pydantic modeliyle doğrular. Çağrılar
`runs/llm_calls.jsonl` dosyasına loglanır (sağlayıcı, model, cevabı veren model sürümü, prompt,
token, süre). `log_calls_to()` bloğu içinde kayıt başka bir klasöre yazılır ve modele giden
prompt ile cevap da `llm_payloads/` altına saklanır (değerlendirme çalıştırmaları için).
"""

import json
import time
import uuid
from abc import ABC, abstractmethod
from collections.abc import Iterator
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from pathlib import Path

from pydantic import BaseModel

from tutor.config import settings


class LLMError(Exception):
    """Sağlayıcı hatası ya da şemaya uymayan çıktı. `raw`: varsa modelin ham cevabı."""

    def __init__(self, message: str, raw: str | None = None) -> None:
        super().__init__(message)
        self.raw = raw


@dataclass
class LLMUsage:
    """Çağrının token sayıları ve cevabı veren model.

    `output_tokens` ücretlendirilen bütün çıktıdır (düşünme dahil); `thinking_tokens` bunun
    düşünmeye giden kısmıdır (sağlayıcı bildirmiyorsa 0). `model_version` sağlayıcının cevapta
    bildirdiği model adı/sürümü; istenen takma ad zamanla başka sürüme dönebilir."""

    input_tokens: int = 0
    output_tokens: int = 0
    thinking_tokens: int = 0
    model_version: str | None = None
    wait_ms: int = (
        0  # sağlayıcı sınırı yüzünden sırada/beklemede geçen süre (hız ölçümünde çıkarılır)
    )


@dataclass
class _CallLog:
    dir: Path
    payloads: bool


_call_log: ContextVar[_CallLog | None] = ContextVar("llm_call_log", default=None)


def call_log_dir() -> Path:
    """Çağrı kayıtlarının o an yazıldığı klasör (`log_calls_to` bloğu yoksa `runs/`)."""
    target = _call_log.get()
    return target.dir if target else settings.runs_dir


@contextmanager
def log_calls_to(directory: Path, *, payloads: bool = True) -> Iterator[None]:
    """Blok içindeki çağrıları `directory/llm_calls.jsonl` dosyasına yazar; `payloads` açıksa
    her çağrının prompt'u ve cevabı `directory/llm_payloads/<call_id>.json` olarak saklanır.
    Blok içinde başlatılan asyncio görevleri de bu ayarı devralır."""
    token = _call_log.set(_CallLog(directory, payloads))
    try:
        yield
    finally:
        _call_log.reset(token)


@dataclass
class FoundSource:
    """Web aramasında bulunan kaynak. `url` sağlayıcının kaynak listesinden gelir; modelin
    yazdığı metinden alınmaz (Mimari kararlar 8, web araması istisnası). Yönlendirme bağlantısı
    olabilir; gerçek adres sayfa indirilirken bulunur."""

    url: str
    title: str
    reason: str | None = None


@dataclass
class LLMResult[T: BaseModel]:
    output: T
    provider: str
    model: str
    usage: LLMUsage
    latency_ms: int


class LLMClient(ABC):
    provider: str = ""
    batch: bool = False  # toplu (Batch API) istemci; kayıtta `batch: true`, süre hız değildir

    async def generate[T: BaseModel](
        self,
        *,
        prompt_id: str,
        system: str,
        user: str,
        output_type: type[T],
        model: str,
    ) -> LLMResult[T]:
        """`output_type` şemasına uyan bir çıktı üretir.

        `prompt_id` loglama içindir (ör. "topic_package@3fa1c2d9")."""
        started = time.perf_counter()
        error: str | None = None
        raw: str | None = None
        try:
            output, usage = await self._generate(
                system=system, user=user, output_type=output_type, model=model
            )
        except LLMError as e:
            error, raw = str(e), e.raw
            raise
        except Exception as e:  # sağlayıcı SDK hataları tek tipe çevrilir
            error = f"{type(e).__name__}: {e}"
            raise LLMError(error) from e
        finally:
            latency_ms = int((time.perf_counter() - started) * 1000)
            out = locals().get("output")
            self._log(
                prompt_id,
                model,
                latency_ms,
                locals().get("usage"),
                error,
                payload={
                    "system": system,
                    "user": user,
                    "output": out.model_dump(mode="json") if out is not None else None,
                    "raw": raw,
                },
            )
        return LLMResult(output, self.provider, model, usage, latency_ms)

    async def search(
        self, *, prompt_id: str, system: str, user: str, model: str
    ) -> list[FoundSource]:
        """Sağlayıcının yerleşik web arama aracıyla kaynak bulur (Mod B). Desteklemeyen
        sağlayıcıda `LLMError`."""
        started = time.perf_counter()
        error: str | None = None
        try:
            found, usage = await self._search(system=system, user=user, model=model)
        except LLMError as e:
            error = str(e)
            raise
        except Exception as e:  # sağlayıcı SDK hataları tek tipe çevrilir
            error = f"{type(e).__name__}: {e}"
            raise LLMError(error) from e
        finally:
            latency_ms = int((time.perf_counter() - started) * 1000)
            self._log(prompt_id, model, latency_ms, locals().get("usage"), error)
        return found

    async def aclose(self) -> None:  # noqa: B027 - bilerek boş; alt sınıflar ezer
        """Sağlayıcının HTTP bağlantılarını kapatır. İstemciyi oluşturan, işi bitince çağırır;
        çağrılmazsa bağlantılar event loop kapandıktan sonra çöp toplayıcıda kapanmaya çalışır
        ve "Event loop is closed" hatası verir. Bağlantı tutmayan istemcide (mock) bir şey
        yapmaz."""

    async def _search(
        self, *, system: str, user: str, model: str
    ) -> tuple[list[FoundSource], LLMUsage]:
        raise LLMError(f"{self.provider} sağlayıcısı web aramasını desteklemiyor")

    @abstractmethod
    async def _generate[T: BaseModel](
        self, *, system: str, user: str, output_type: type[T], model: str
    ) -> tuple[T, LLMUsage]: ...

    def _log(
        self,
        prompt_id: str,
        model: str,
        latency_ms: int,
        usage: LLMUsage | None,
        error: str | None,
        payload: dict | None = None,
    ) -> None:
        target = _call_log.get()
        call_id = uuid.uuid4().hex[:12]
        record = {
            "call_id": call_id,
            "at": datetime.now(UTC).isoformat(),
            "provider": self.provider,
            "model": model,
            "prompt_id": prompt_id,
            "latency_ms": latency_ms,
            "usage": asdict(usage) if usage else None,
            "error": error,
        }
        if self.batch:
            record["batch"] = True
        folder = target.dir if target else settings.runs_dir
        folder.mkdir(parents=True, exist_ok=True)
        with (folder / "llm_calls.jsonl").open("a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
        if target and target.payloads and payload is not None:
            payload_dir = folder / "llm_payloads"
            payload_dir.mkdir(exist_ok=True)
            (payload_dir / f"{call_id}.json").write_text(
                json.dumps({**record, **payload}, ensure_ascii=False, indent=2), encoding="utf-8"
            )
