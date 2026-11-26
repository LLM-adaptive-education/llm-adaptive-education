import json
from pathlib import Path

import pytest

from tutor.config import REPO_ROOT, settings

EXAMPLES = REPO_ROOT / "shared" / "examples"


def load_example(name: str) -> dict:
    return json.loads((EXAMPLES / f"{name}.example.json").read_text(encoding="utf-8"))


@pytest.fixture
def example():
    return load_example


@pytest.fixture
def examples_dir() -> Path:
    return EXAMPLES


@pytest.fixture(autouse=True)
def no_real_api_keys(monkeypatch):
    """Testler gerçek API çağırmaz: `.env`'deki anahtarlar ve yerel model adresi boşaltılır."""
    for name in (
        "openai_api_key",
        "gemini_api_key",
        "evren_api_key",
        "anthropic_api_key",
        "dashscope_api_key",
    ):
        monkeypatch.setattr(settings, name, "")
    monkeypatch.setattr(settings, "local_base_url", "")


@pytest.fixture(autouse=True)
def isolated_runs_dir(tmp_path, monkeypatch):
    """Testler çağrı kayıtlarını ve uyarıları gerçek `runs/` klasörüne yazmaz."""
    monkeypatch.setattr(settings, "runs_dir", tmp_path / "runs")
