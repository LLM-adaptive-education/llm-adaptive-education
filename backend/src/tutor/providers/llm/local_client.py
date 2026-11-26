"""Yerel ya da kendi sunucumuzdaki açık ağırlıklı modeller (vLLM, Ollama vb.).

Bu sunucular OpenAI uyumlu Chat Completions ucu sunar; istek ve cevap EVREN ile aynıdır, bu
yüzden `EvrenClient` aynen kullanılır. Yapılandırılmış çıktı `response_format: json_schema`
ile istenir (vLLM bunu şema zorlamalı çözümlemeyle uygular). Düşünme modu yalnızca
`LOCAL_THINKING_MODELS` listesindeki modellerde açıktır; düşünme şablonu olmayan modeller
`chat_template_kwargs` alanını yok sayar."""

from .evren_client import EvrenClient


class LocalClient(EvrenClient):
    provider = "local"
    label = "Yerel model"
