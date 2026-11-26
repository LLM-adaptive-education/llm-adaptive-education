"""Alibaba Cloud Model Studio (DashScope, uluslararası/Singapur): Qwen API modelleri.

OpenAI uyumlu Chat Completions ucu; istek ve cevap EVREN ile aynıdır, bu yüzden `EvrenClient`
kullanılır. Fark düşünme ayarıdır: DashScope bunu sohbet şablonu parametresiyle değil
üst düzey `enable_thinking` alanıyla alır. Düşünme yalnızca `ALIBABA_THINKING_MODELS`
listesindeki modellerde açıktır.

26 Kasım denemesi: `response_format: json_schema` yalnızca `qwen3.8` ailesinde (flash, max)
gerçekten uygulanıyor; `qwen3.5-flash/plus` şemayı modele iletmiyor (alan adlarını model
uyduruyor, mesajda "json" kelimesi de şart), `qwen3.5-27b` tutarsız. Bu yüzden değerlendirmede
yalnızca `qwen3.8` modelleri kullanılır."""

from .evren_client import EvrenClient


class AlibabaClient(EvrenClient):
    provider = "alibaba"
    label = "Alibaba"

    def _extra_body(self, model: str) -> dict:
        return {"enable_thinking": model in self._thinking_models}
