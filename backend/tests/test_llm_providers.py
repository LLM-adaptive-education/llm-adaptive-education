import json

import pytest
from pydantic import BaseModel

from tutor.config import settings
from tutor.providers.llm import LLMError, MockLLMClient, fake_instance, get_llm_client
from tutor.schemas import ConceptMap


class Out(BaseModel):
    title: str
    count: int
    tags: list[str]
    note: str | None


@pytest.fixture(autouse=True)
def tmp_runs(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "runs_dir", tmp_path)
    return tmp_path


def test_without_keys_factory_returns_mock(monkeypatch):
    monkeypatch.setattr(settings, "openai_api_key", "")
    monkeypatch.setattr(settings, "gemini_api_key", "")
    assert isinstance(get_llm_client("openai"), MockLLMClient)
    assert isinstance(get_llm_client("gemini"), MockLLMClient)
    with pytest.raises(ValueError):
        get_llm_client("bilinmeyen")


def test_fake_instance_builds_valid_model():
    out = fake_instance(Out)
    assert isinstance(out, Out) and out.tags and out.note is None


async def test_mock_uses_responder_and_logs(tmp_runs):
    client = MockLLMClient({Out: lambda s, u: Out(title=u, count=2, tags=[], note=None)})
    result = await client.generate(
        prompt_id="test@v1", system="sistem", user="merhaba", output_type=Out, model="m"
    )
    assert result.output.title == "merhaba" and result.provider == "mock"
    log = [json.loads(line) for line in (tmp_runs / "llm_calls.jsonl").read_text().splitlines()]
    assert log[-1]["prompt_id"] == "test@v1" and log[-1]["error"] is None


async def test_wrong_responder_type_raises_and_logs_error(tmp_runs):
    client = MockLLMClient({Out: lambda s, u: ConceptMap.model_construct()})
    with pytest.raises(LLMError):
        await client.generate(prompt_id="x", system="", user="", output_type=Out, model="m")
    log = [json.loads(line) for line in (tmp_runs / "llm_calls.jsonl").read_text().splitlines()]
    assert log[-1]["error"]
