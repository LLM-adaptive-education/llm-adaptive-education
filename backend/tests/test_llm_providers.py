import json

import pytest
from pydantic import BaseModel

from tutor.config import settings
from tutor.providers.llm import LLMError, MockLLMClient, fake_instance, get_llm_client
from tutor.providers.llm.evren_client import EvrenClient, extract_json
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


def test_evren_factory_needs_key(monkeypatch):
    assert isinstance(get_llm_client("evren"), MockLLMClient)
    monkeypatch.setattr(settings, "evren_api_key", "test-anahtari")
    assert isinstance(get_llm_client("evren"), EvrenClient)


def test_extract_json_strips_think_and_fence():
    raw = '<think>önce düşüneyim</think>\n```json\n{"a": 1}\n```'
    assert extract_json(raw) == '{"a": 1}'


def _fake_completion(content: str, finish_reason: str = "stop"):
    from types import SimpleNamespace as NS

    return NS(
        choices=[NS(message=NS(content=content), finish_reason=finish_reason)],
        usage=NS(prompt_tokens=12, completion_tokens=34),
    )


async def test_evren_client_parses_and_reports_errors(tmp_runs, monkeypatch):
    client = EvrenClient("k", "https://evren.invalid/v1", max_tokens=100)
    sent = {}
    replies = iter(
        [
            '<think>x</think>{"title": "t", "count": 1, "tags": [], "note": null}',
            '{"title": "eksik"',
            "",
        ]
    )

    async def create(**kwargs):
        sent.update(kwargs)
        content = next(replies)
        return _fake_completion(
            content, "length" if content.startswith('{"title": "eksik') else "stop"
        )

    monkeypatch.setattr(client._client.chat.completions, "create", create)
    result = await client.generate(prompt_id="p", system="s", user="u", output_type=Out, model="m")
    assert result.output.title == "t" and result.usage.output_tokens == 34
    assert sent["response_format"]["json_schema"]["name"] == "Out" and sent["max_tokens"] == 100
    assert sent["extra_body"]["chat_template_kwargs"] == {"enable_thinking": False}
    with pytest.raises(LLMError, match="kesildi"):
        await client.generate(prompt_id="p", system="s", user="u", output_type=Out, model="m")
    with pytest.raises(LLMError, match="boş yanıt"):
        await client.generate(prompt_id="p", system="s", user="u", output_type=Out, model="m")
    log = (tmp_runs / "llm_calls.jsonl").read_text().splitlines()
    assert len(log) == 3 and json.loads(log[0])["provider"] == "evren"
