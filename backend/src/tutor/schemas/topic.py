"""Agent 1'in konu bilgisi çıktısı: `TopicKnowledge`.

Tek bir serbest konu anlatımıdır (`konu_bilgisi.md`). Ders hazırlayan agent'lar ham kaynağı
görmez; gereken her bilgi buradadır (P8, P9). Kodun kavram bazında ihtiyaç duyduğu bilgi
(ad, tanım, kaynaklar, ön koşullar) kavram haritasındadır. md dosyasını kod yazar
(`pipeline/topic/markdown.py`)."""

from pydantic import Field

from .common import Language, Strict


class TopicKnowledge(Strict):
    topic: str
    language: Language
    strict_sources: bool = False
    text: str = Field(min_length=1, description="Konu anlatımı; bütün kavramları adıyla anlatır.")
