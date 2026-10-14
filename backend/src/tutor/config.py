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

    # Konuşma hızı: seslendirme süresini kelime sayısından hesaplamak için.
    # Seçilen TTS sağlayıcısına göre ölçülüp güncellenecek (bkz. docs/tts_arastirmasi.md).
    words_per_second: float = 2.5


settings = Settings()
