"""Uygulama ayarları. Değerler ortam değişkenlerinden ya da `.env` dosyasından okunur."""

from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

REPO_ROOT = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=REPO_ROOT / ".env", extra="ignore")

    default_language: str = "tr"
    runs_dir: Path = REPO_ROOT / "runs"

    # Sağlayıcı anahtarları. Boş bırakılırsa ilgili istemci mock modunda çalışır.
    openai_api_key: str = ""
    gemini_api_key: str = ""
    evren_api_key: str = ""
    anthropic_api_key: str = ""
    dashscope_api_key: str = ""  # Alibaba Cloud Model Studio (Qwen API), "alibaba:" sağlayıcısı

    # Varsayılan modeller. Hangi prompt'un hangi modeli kullanacağı ileride ayrı bir
    # yapılandırmayla belirlenecek; şimdilik deneme script'leri bunları kullanır.
    openai_default_model: str = "gpt-5-mini"
    # Akıl yürütme seviyesi ("none", "low", …); boşsa gönderilmez (eski modeller kabul etmez).
    openai_reasoning_effort: str = ""
    gemini_default_model: str = "gemini-2.5-flash"
    anthropic_default_model: str = "claude-sonnet-5-5"
    # Claude'da düşünme (varsayılan açık) ve cevap aynı token bütçesinden harcanır; konu paketi
    # cevabı tek başına 12 bin tokenı bulabildiği için bütçe geniş tutulur (akışla istenir).
    anthropic_max_tokens: int = 64000

    # EVREN (SSYZ): OpenAI uyumlu uç. Akıl yürüten modeller düşünme ve cevabı aynı token
    # bütçesinden harcar; uzun yapılandırılmış çıktılar için bütçe geniş tutulur.
    evren_base_url: str = "https://evren-llmapi.ssyz.org.tr/v1"
    evren_default_model: str = "glm-5.3"
    evren_max_tokens: int = 16384
    # Düşünme modu. İlk ölçümde (26 Ekim) düşünme çağrıları 5–15 kat yavaşlattı ve bazı
    # modellerde (qwen, gemma) çıktıyı max_tokens'a kadar uzatıp bozdu; varsayılan kapalı.
    # Virgülle ayrılmış listedeki modellerde açık kalır (ör. "glm-5.3").
    evren_thinking_models: str = ""
    # Yoğunlukta hesap başına toplam 4 eşzamanlı istek (27 Kasım); aşılırsa 429. 429/503'te
    # EVREN'in bildirdiği süre kadar beklenip en fazla `evren_busy_retries` kez yeniden denenir.
    evren_max_concurrency: int = 4
    evren_max_per_model: int = 2  # yoğun bir modelde hesap başına sınır
    # İstek zaman aşımı (sn). Yoğunlukta uzun bir Agent 1 cevabı 600 sn'yi aşabiliyor (27 Kasım).
    evren_timeout_seconds: float = 1200
    evren_busy_retries: int = 8

    # Alibaba Cloud Model Studio, uluslararası (Singapur) uç. Düşünme varsayılan kapalı;
    # listedeki modellerde açık. Yeni hesaba model başına 1M token ücretsiz kota (90 gün).
    alibaba_base_url: str = "https://dashscope-intl.aliyuncs.com/compatible-mode/v1"
    alibaba_max_tokens: int = 32768  # Agent 1 cevabı düşünmesiz ~15K token olabiliyor
    alibaba_thinking_models: str = ""

    # Yerel/kendi sunucumuzdaki modeller (vLLM, Ollama): OpenAI uyumlu uç, ör.
    # "http://localhost:8001/v1". Boşsa "local:" sağlayıcısı mock'a düşer. Çoğu sunucu anahtar
    # istemez; istemci boş anahtar kabul etmediği için yer tutucu verilir. `local_max_tokens`
    # modelin bağlam penceresine sığmalı (girdi + çıktı). `local_timeout_seconds`: istek başına
    # zaman aşımı (yavaş donanımda uzun cevaplar için artırılır).
    local_base_url: str = ""
    local_api_key: str = "local"
    local_max_tokens: int = 8192
    local_thinking_models: str = ""
    local_timeout_seconds: float = 600

    # Prompt → model yönlendirmesi ("sağlayıcı:model"). Güçlü model ders başına bir kez
    # (kavram haritası + testler), hızlı model çok sayıda çağrıda (segment yazıcı, kontroller).
    llm_strong: str = "gemini:gemini-2.5-flash"
    llm_fast: str = "gemini:gemini-2.5-flash"
    # Mod B web araştırması: yerleşik arama aracı olan bir sağlayıcı (Mimari kararlar 8).
    llm_research: str = "gemini:gemini-2.5-flash"
    research_max_sources: int = 5  # derse girecek en fazla sayfa
    research_min_chars: int = 500  # bundan kısa metin çıkan sayfa atlanır
    research_fetch_timeout_seconds: float = 15.0
    research_max_page_bytes: int = 5 * 1024 * 1024
    llm_max_attempts: int = 3
    # Mock LLM her çağrıda bu kadar bekler; arayüzdeki bekleme ekranlarını API'siz görmek için.
    mock_llm_delay_seconds: float = 0

    # Medya sağlayıcıları. TTS: "mock", "evren" ya da "openai" (anahtar yoksa mock). Görsel: henüz
    # mock. Ses sağlayıcı ve avatara göre `providers/tts/voices.json` dosyasından seçilir;
    # `tts_voice` doluysa dosyayı ezer ve her avatar o sesle konuşur.
    tts_provider: str = "mock"
    tts_voice: str = ""
    evren_tts_model: str = "voxcpm2"
    openai_tts_model: str = "gpt-4o-mini-tts"
    # Ses tonu talimatı (yalnızca gpt-4o-mini-tts gibi talimat alan modeller); boşsa gönderilmez.
    openai_tts_instructions: str = ""
    image_provider: str = "mock"

    # Konuşma hızı: seslendirme süresini kelime sayısından hesaplamak için.
    # EVREN voxcpm2 ile ölçüldü (26 Ekim, örnek ders cümleleri; bkz. docs/tts_arastirmasi.md).
    words_per_second: float = 2.2


settings = Settings()
