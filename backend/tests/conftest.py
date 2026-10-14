import json
from pathlib import Path

import pytest

from tutor.config import REPO_ROOT

EXAMPLES = REPO_ROOT / "shared" / "examples"


def load_example(name: str) -> dict:
    return json.loads((EXAMPLES / f"{name}.example.json").read_text(encoding="utf-8"))


@pytest.fixture
def example():
    return load_example


@pytest.fixture
def examples_dir() -> Path:
    return EXAMPLES
