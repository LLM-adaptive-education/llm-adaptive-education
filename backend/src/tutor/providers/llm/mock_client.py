"""Anahtarsız geliştirme ve testler için sahte LLM istemcisi.

Bir çıktı tipi için `responders` içinde fonksiyon verilmişse o kullanılır; verilmemişse
şemadan en basit geçerli örnek üretilmeye çalışılır (`fake_instance`)."""

import asyncio
import types as pytypes
from collections.abc import Callable
from typing import Any, Literal, Union, get_args, get_origin

from pydantic import BaseModel

from tutor.config import settings

from .base import FoundSource, LLMClient, LLMError, LLMUsage

MOCK_SEARCH_HOST = "https://mock.invalid"
"""Mock aramanın döndürdüğü adresler; `.invalid` alan adı gerçek ağda çözülemez."""

Responder = Callable[[str, str], BaseModel]


class MockLLMClient(LLMClient):
    provider = "mock"

    def __init__(self, responders: dict[type[BaseModel], Responder] | None = None) -> None:
        self.responders = responders or {}
        self.calls: list[dict[str, Any]] = []

    async def _generate[T: BaseModel](
        self, *, system: str, user: str, output_type: type[T], model: str
    ) -> tuple[T, LLMUsage]:
        self.calls.append({"system": system, "user": user, "output_type": output_type})
        if settings.mock_llm_delay_seconds:
            await asyncio.sleep(settings.mock_llm_delay_seconds)
        responder = self.responders.get(output_type)
        result = responder(system, user) if responder else fake_instance(output_type)
        if not isinstance(result, output_type):
            raise LLMError(f"mock yanıtı {output_type.__name__} değil")
        return result, LLMUsage(len(system.split()) + len(user.split()), 0)

    async def _search(
        self, *, system: str, user: str, model: str
    ) -> tuple[list[FoundSource], LLMUsage]:
        """Üç sahte kaynak; sayfalarını `MockWebFetcher` üretir."""
        self.calls.append({"system": system, "user": user, "output_type": None})
        if settings.mock_llm_delay_seconds:
            await asyncio.sleep(settings.mock_llm_delay_seconds)
        found = [
            FoundSource(url=f"{MOCK_SEARCH_HOST}/kaynak-{n}", title=f"mock.invalid ({n})")
            for n in range(1, 4)
        ]
        return found, LLMUsage(len(system.split()) + len(user.split()), 0)


def fake_instance[T: BaseModel](model: type[T]) -> T:
    """Modelin alanlarından en basit değerleri seçerek bir örnek üretir."""
    values = {
        name: _fake_value(field.annotation)
        for name, field in model.model_fields.items()
        if field.is_required()
    }
    return model.model_validate(values)


def _fake_value(tp: Any) -> Any:
    origin = get_origin(tp)
    if origin is Literal:
        return get_args(tp)[0]
    if origin in (Union, pytypes.UnionType):
        args = [a for a in get_args(tp) if a is not type(None)]
        return _fake_value(args[0]) if len(args) == len(get_args(tp)) else None
    if origin is list:
        return [_fake_value(get_args(tp)[0])]
    if origin is dict:
        return {}
    if get_origin(tp) is not None and hasattr(tp, "__metadata__"):
        return _fake_value(get_args(tp)[0])
    if isinstance(tp, type) and issubclass(tp, BaseModel):
        return fake_instance(tp).model_dump()
    return {str: "örnek", int: 1, float: 1.0, bool: False}.get(tp, None)
