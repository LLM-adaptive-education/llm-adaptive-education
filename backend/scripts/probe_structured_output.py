"""Faz 0 denemesi: sağlayıcıların (OpenAI, Gemini, EVREN) yapılandırılmış çıktı modunda hangi
şema özelliklerini kabul ettiğini ölçer. Sonuç LLM'e giden şemaların "ortak alt kümesini" belirler.

Kullanım (backend klasöründen):
    uv run python scripts/probe_structured_output.py [--openai-model M] [--gemini-model M]
        [--evren-models M1,M2,...]

Anahtarı tanımlı olmayan sağlayıcı atlanır. Rapor: runs/probe_structured_output.json
"""

import argparse
import asyncio
import json
from typing import Annotated, Literal

from pydantic import BaseModel, Field

from tutor.config import settings
from tutor.providers.llm import LLMError, get_llm_client

# --- Varyant 1: sade (kısıt yok, varsayılan yok) -------------------------------------


class TextObj(BaseModel):
    type: Literal["text"]
    region: Literal["title", "body", "work", "aside"]
    text: str


class ImageObj(BaseModel):
    type: Literal["image"]
    image_prompt: str
    alt: str


class StepBasic(BaseModel):
    action: Literal["create", "highlight", "wait"]
    object: Annotated[TextObj | ImageObj, Field(discriminator="type")] | None
    target: str | None
    spoken: str


class SceneBasic(BaseModel):
    kind: Literal["concept", "worked_example"]
    steps: list[StepBasic]


class ProbeBasic(BaseModel):
    scenes: list[SceneBasic]
    interest_theme_used: str | None


# --- Varyant 2: kısıtlı (uzunluk, desen, liste boyu) ---------------------------------


class StepConstrained(BaseModel):
    action: Literal["create", "highlight", "wait"]
    object: Annotated[TextObj | ImageObj, Field(discriminator="type")] | None
    target: Annotated[str, Field(pattern=r"^[a-z0-9_]+$")] | None
    spoken: Annotated[str, Field(min_length=1, max_length=400)]


class ProbeConstrained(BaseModel):
    scenes: Annotated[list[StepConstrained], Field(min_length=1, max_length=8)]
    interest_theme_used: str | None


# --- Varyant 3: varsayılan değerli alanlar --------------------------------------------


class ProbeDefaults(BaseModel):
    scenes: list[SceneBasic]
    interest_theme_used: str | None = None
    bullet: bool = False


VARIANTS = {"basic": ProbeBasic, "constrained": ProbeConstrained, "defaults": ProbeDefaults}

SYSTEM = (
    "Sen bir ders içeriği yazarı gibi davranıyorsun. Yalnızca istenen JSON şemasına uyan "
    "çıktı üret. Seslendirme metni (spoken) düz Türkçe olsun."
)
USER = (
    "Konu: Klorofil. 1 sahnelik, 3 adımlı çok kısa bir ders parçası yaz. İlk adımda bir "
    "görsel oluştur (image), sonra bir metin oluştur (text), sonra onu vurgula (highlight). "
    "Öğrencinin ilgi alanı futbol; uyuyorsa örnekte kullan."
)


async def probe(provider: str, model: str) -> list[dict]:
    client = get_llm_client(provider)
    rows = []
    for name, output_type in VARIANTS.items():
        row = {"provider": provider, "model": model, "variant": name}
        try:
            result = await client.generate(
                prompt_id=f"probe_{name}",
                system=SYSTEM,
                user=USER,
                output_type=output_type,
                model=model,
            )
            row |= {
                "ok": True,
                "latency_ms": result.latency_ms,
                "tokens": [result.usage.input_tokens, result.usage.output_tokens],
                "output": result.output.model_dump(),
            }
        except LLMError as e:
            row |= {"ok": False, "error": str(e)[:500]}
        rows.append(row)
        print(
            f"{provider:7} {model:24} {name:12} {'OK ' if row['ok'] else 'HATA'} "
            f"{row.get('latency_ms', '')} {row.get('error', '')[:120]}"
        )
    return rows


async def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--openai-model", default=settings.openai_default_model)
    ap.add_argument("--gemini-model", default=settings.gemini_default_model)
    ap.add_argument("--evren-models", default=settings.evren_default_model)
    args = ap.parse_args()
    targets = []
    if settings.openai_api_key:
        targets.append(("openai", args.openai_model))
    if settings.gemini_api_key:
        targets.append(("gemini", args.gemini_model))
    if settings.evren_api_key:
        targets += [("evren", m.strip()) for m in args.evren_models.split(",") if m.strip()]
    if not targets:
        print(
            "Tanımlı API anahtarı yok (.env). "
            "OPENAI_API_KEY, GEMINI_API_KEY ya da EVREN_API_KEY ekleyin."
        )
        return
    rows = [r for p, m in targets for r in await probe(p, m)]
    out = settings.runs_dir / "probe_structured_output.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"rapor: {out}")


if __name__ == "__main__":
    asyncio.run(main())
