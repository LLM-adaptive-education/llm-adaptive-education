"""Şemaların ortak tipleri."""

from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field

# Kısa, okunur kimlikler: "c_fotosentez", "seg_01", "q_pre_03" gibi.
Id = Annotated[str, Field(min_length=1, max_length=64, pattern=r"^[a-z0-9_\-]+$")]

# ISO 639-1 dil kodu. İlk sürüm "tr"; yeni diller şemayı değiştirmeden eklenebilir.
Language = Annotated[str, Field(pattern=r"^[a-z]{2}$")]


class Strict(BaseModel):
    """Bütün sözleşme modellerinin tabanı: şemada olmayan alan kabul edilmez.

    Serileştirme şemasında varsayılan değerli alanlar da zorunlu görünür, çünkü sunucunun
    gönderdiği JSON'da her zaman bulunurlar. Böylece TypeScript tipleri kesin olur
    (ör. `type: "image"` ayırt edici alanı opsiyonel çıkmaz)."""

    model_config = ConfigDict(extra="forbid", json_schema_serialization_defaults_required=True)


class SourceRef(Strict):
    """İçeriğin dayandığı kaynak parçası. `external=True` ise içerik dış bilgiden gelir."""

    chunk_id: Id | None = None
    external: bool = False
