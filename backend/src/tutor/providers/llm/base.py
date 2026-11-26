"""LLM sağlayıcıları için ortak arayüz.

Her çağrı yapılandırılmış çıktı ister ve sonucu Pydantic modeliyle doğrular. Çağrılar
`runs/llm_calls.jsonl` dosyasına loglanır (sağlayıcı, model, prompt, token, süre).
"""

import json
import time
from abc import ABC, abstractmethod
from dataclasses import asdict, dataclass
from datetime import UTC, datetime

from pydantic import BaseModel

from tutor.config import settings


class LLMError(Exception):
    """Sağlayıcı hatası ya da şemaya uymayan çıktı."""


@dataclass
class LLMUsage:
    input_tokens: int = 0
    output_tokens: int = 0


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
        try:
            output, usage = await self._generate(
                system=system, user=user, output_type=output_type, model=model
            )
        except LLMError as e:
            error = str(e)
            raise
        except Exception as e:  # sağlayıcı SDK hataları tek tipe çevrilir
            error = f"{type(e).__name__}: {e}"
            raise LLMError(error) from e
        finally:
            latency_ms = int((time.perf_counter() - started) * 1000)
            self._log(prompt_id, model, latency_ms, locals().get("usage"), error)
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

    async def _search(
        self, *, system: str, user: str, model: str
    ) -> tuple[list[FoundSource], LLMUsage]:
        raise LLMError(f"{self.provider} sağlayıcısı web aramasını desteklemiyor")

    @abstractmethod
    async def _generate[T: BaseModel](
        self, *, system: str, user: str, output_type: type[T], model: str
    ) -> tuple[T, LLMUsage]: ...

    def _log(
        self, prompt_id: str, model: str, latency_ms: int, usage: LLMUsage | None, error: str | None
    ) -> None:
        record = {
            "at": datetime.now(UTC).isoformat(),
            "provider": self.provider,
            "model": model,
            "prompt_id": prompt_id,
            "latency_ms": latency_ms,
            "usage": asdict(usage) if usage else None,
            "error": error,
        }
        path = settings.runs_dir / "llm_calls.jsonl"
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
