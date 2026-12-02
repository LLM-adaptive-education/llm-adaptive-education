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


def test_local_provider_needs_base_url(monkeypatch):
    from tutor.providers.llm.local_client import LocalClient

    assert isinstance(get_llm_client("local"), MockLLMClient)
    monkeypatch.setattr(settings, "local_base_url", "http://localhost:8001/v1")
    client = get_llm_client("local")
    assert isinstance(client, LocalClient) and client.provider == "local"
    monkeypatch.setattr(settings, "local_timeout_seconds", 1200)
    assert get_llm_client("local")._client.timeout == 1200


async def test_log_calls_to_redirects_log_and_saves_payload(tmp_runs, tmp_path):
    from tutor.providers.llm import log_calls_to

    run_dir = tmp_path / "run_1"
    client = MockLLMClient({Out: lambda s, u: Out(title="t", count=1, tags=[], note=None)})
    with log_calls_to(run_dir):
        await client.generate(prompt_id="p@1", system="sis", user="kul", output_type=Out, model="m")
    assert not (tmp_runs / "llm_calls.jsonl").exists()
    record = json.loads((run_dir / "llm_calls.jsonl").read_text().strip())
    payload = json.loads((run_dir / "llm_payloads" / f"{record['call_id']}.json").read_text())
    assert payload["system"] == "sis" and payload["user"] == "kul"
    assert payload["output"]["title"] == "t" and payload["error"] is None


async def test_failed_call_payload_keeps_raw_answer(tmp_path):
    from tutor.providers.llm import LLMClient, log_calls_to

    class Broken(LLMClient):
        provider = "test"

        async def _generate(self, *, system, user, output_type, model):
            raise LLMError("şemaya uymuyor", raw='{"title": 1}')

    with log_calls_to(tmp_path), pytest.raises(LLMError):
        await Broken().generate(prompt_id="p@1", system="s", user="u", output_type=Out, model="m")
    payload = json.loads(next((tmp_path / "llm_payloads").iterdir()).read_text())
    assert payload["raw"] == '{"title": 1}' and payload["output"] is None


def test_gemini_usage_counts_thinking_as_output():
    from types import SimpleNamespace

    from tutor.providers.llm.gemini_client import _usage

    response = SimpleNamespace(
        usage_metadata=SimpleNamespace(
            prompt_token_count=100, candidates_token_count=40, thoughts_token_count=60
        ),
        model_version="gemini-2.5-flash-001",
    )
    usage = _usage(response)
    assert (usage.input_tokens, usage.output_tokens, usage.thinking_tokens) == (100, 100, 60)
    assert usage.model_version == "gemini-2.5-flash-001"


def test_use_routes_overrides_settings(monkeypatch):
    from tutor.pipeline.llm_step import resolve, route_for, use_routes

    monkeypatch.setattr(settings, "llm_strong", "gemini:gemini-2.5-flash")
    monkeypatch.setattr(settings, "llm_fast", "gemini:gemini-2.5-flash")
    with use_routes(strong="openai:gpt-4.1"):
        assert route_for("strong") == "openai:gpt-4.1"
        assert route_for("fast") == "gemini:gemini-2.5-flash"
        with use_routes(fast="evren:glm-5.3"):
            assert (route_for("strong"), route_for("fast")) == ("openai:gpt-4.1", "evren:glm-5.3")
        assert resolve("strong")[1] == "gpt-4.1"
    assert route_for("strong") == "gemini:gemini-2.5-flash"


async def test_generate_validated_closes_only_its_own_client(monkeypatch):
    from tutor.pipeline import llm_step
    from tutor.prompts import load_prompt
    from tutor.providers.llm import resolved_provider

    closed = []

    async def aclose(self):
        closed.append(self)

    monkeypatch.setattr(MockLLMClient, "aclose", aclose)
    responders = {Out: lambda s, u: Out(title="t", count=1, tags=[], note=None)}
    monkeypatch.setattr(llm_step, "resolve", lambda role: (MockLLMClient(responders), "m"))
    prompt = load_prompt("storyboard", "tr")
    args = dict(role="fast", prompt=prompt, variables={}, output_type=Out, build=lambda o: o)
    monkeypatch.setattr(prompt.__class__, "render_user", lambda self, **kw: "u")

    await llm_step.generate_validated(**args)
    assert len(closed) == 1  # kendi oluşturduğunu kapattı

    given = MockLLMClient(responders)
    await llm_step.generate_validated(**args, client=given)
    assert len(closed) == 1  # dışarıdan verilene dokunmadı

    assert resolved_provider("openai") == "mock"
    with pytest.raises(ValueError):
        resolved_provider("bilinmeyen")


class _FakeBatches:
    """Batch API taklidi: işi hemen bitmiş döndürür; 'bozuk' içeren istek hata alır."""

    def __init__(self):
        self.created: list[int] = []

    async def create(self, *, model, src, config):
        from google.genai import types

        self.created.append(len(src))
        responses = []
        for req in src:
            if "bozuk" in req.contents:
                responses.append(types.InlinedResponse(error=types.JobError(message="x")))
                continue
            text = json.dumps({"title": req.contents, "count": 1, "tags": [], "note": None})
            responses.append(
                types.InlinedResponse(
                    response=types.GenerateContentResponse(
                        candidates=[
                            types.Candidate(
                                content=types.Content(parts=[types.Part(text=text)], role="model")
                            )
                        ],
                        usage_metadata=types.GenerateContentResponseUsageMetadata(
                            prompt_token_count=10, candidates_token_count=5, thoughts_token_count=2
                        ),
                    )
                )
            )
        return types.BatchJob(
            name="batches/1",
            state=types.JobState.JOB_STATE_SUCCEEDED,
            dest=types.BatchJobDestination(inlined_responses=responses),
        )


async def test_gemini_batch_groups_requests_and_marks_log(tmp_runs, monkeypatch):
    import asyncio
    from types import SimpleNamespace

    from tutor.providers.llm import llm_batch
    from tutor.providers.llm.gemini_batch import GeminiBatchClient
    from tutor.providers.llm.gemini_client import GeminiClient

    monkeypatch.setattr(settings, "gemini_api_key", "test")
    fake = _FakeBatches()

    async def aclose():
        pass

    assert type(get_llm_client("gemini")) is GeminiClient  # blok dışında normal istemci
    async with llm_batch(idle=0.05, poll=0.01):
        client = get_llm_client("gemini")
        assert isinstance(client, GeminiBatchClient)
        client._batcher.client = SimpleNamespace(aio=SimpleNamespace(batches=fake, aclose=aclose))
        results = await asyncio.gather(
            *(
                client.generate(prompt_id="p", system="s", user=u, output_type=Out, model="m")
                for u in ("bir", "iki", "bozuk")
            ),
            return_exceptions=True,
        )
    assert fake.created == [3]  # üç istek tek batch işinde
    assert [r.output.title for r in results[:2]] == ["bir", "iki"]
    assert results[0].usage.output_tokens == 7 and results[0].usage.thinking_tokens == 2
    assert isinstance(results[2], LLMError)
    log = [json.loads(line) for line in (tmp_runs / "llm_calls.jsonl").read_text().splitlines()]
    assert len(log) == 3 and all(r["batch"] for r in log)


def test_gemini_batch_uses_response_schema():
    # Batch API response_json_schema'yı yok sayıyor (26 Kasım); şema response_schema ile verilir.
    from tutor.providers.llm.gemini_batch import batch_config

    config = batch_config("s", Out)
    assert config.response_schema is Out and config.response_json_schema is None


class _FakeOpenAIBatchAPI:
    """OpenAI Files + Batches taklidi: `hold` kapalıyken iş hemen biter; 'bozuk' içeren istek
    hata dosyasına, 'kirik' içeren istek şemaya uymayan cevapla döner. Durum `state` sözlüğünde
    (iki taklit aynı sözlüğü paylaşırsa OpenAI tarafında süren işleri görür)."""

    def __init__(self, state: dict | None = None, hold: bool = False, hold_new: bool = False):
        from types import SimpleNamespace

        self.hold = hold
        self.hold_new = hold_new  # yalnızca bu taklidin gönderdiği işler sürer
        self.mine: set[str] = set()
        self.jobs: dict = {} if state is None else state
        self.uploads: dict[str, list[dict]] = {}
        self.created: list[dict] = []
        self.files = SimpleNamespace(create=self._upload, content=self._content)
        self.batches = SimpleNamespace(create=self._create, retrieve=self._retrieve)

    async def _upload(self, *, file, purpose):
        from types import SimpleNamespace

        assert purpose == "batch"
        file_id = f"file-{len(self.uploads)}"
        self.uploads[file_id] = [json.loads(line) for line in file[1].decode().splitlines()]
        return SimpleNamespace(id=file_id)

    async def _content(self, file_id):
        from types import SimpleNamespace

        return SimpleNamespace(text=self.jobs[file_id])

    async def _create(self, *, input_file_id, endpoint, completion_window, metadata):
        from types import SimpleNamespace

        rows = self.uploads[input_file_id]
        self.created.append({"endpoint": endpoint, "rows": rows})
        out, err = [], []
        for row in rows:
            user = row["body"]["input"]
            if "bozuk" in user:
                err.append({"custom_id": row["custom_id"], "response": None,
                            "error": {"code": "x", "message": "x"}})  # fmt: skip
                continue
            data = {"title": user, "count": 1, "tags": [], "note": None}
            text = "{" if "kirik" in user else json.dumps(data)
            body = {
                "model": row["body"]["model"] + "-2026",
                "status": "completed",
                "output": [
                    {"type": "reasoning", "summary": []},
                    {"type": "message", "content": [{"type": "output_text", "text": text}]},
                ],
                "usage": {
                    "input_tokens": 10,
                    "output_tokens": 5,
                    "output_tokens_details": {"reasoning_tokens": 0},
                },  # fmt: skip
            }
            out.append({"custom_id": row["custom_id"], "error": None,
                        "response": {"status_code": 200, "body": body}})  # fmt: skip
        n = f"{id(self)}-{len(self.created)}"
        self.jobs[f"out-{n}"] = "\n".join(json.dumps(r) for r in out)
        self.jobs[f"err-{n}"] = "\n".join(json.dumps(r) for r in err)
        self.jobs[f"batch_{n}"] = SimpleNamespace(
            id=f"batch_{n}",
            status="completed",
            output_file_id=f"out-{n}",
            error_file_id=f"err-{n}" if err else None,
            errors=None,
        )
        self.mine.add(f"batch_{n}")
        return await self._retrieve(f"batch_{n}")

    async def _retrieve(self, batch_id):
        from types import SimpleNamespace

        job = self.jobs[batch_id]
        held = self.hold or (self.hold_new and batch_id in self.mine)
        return SimpleNamespace(id=batch_id, status="in_progress") if held else job

    async def close(self):
        pass


async def test_openai_batch_sends_parse_body_and_marks_log(tmp_runs, monkeypatch):
    import asyncio

    from openai.lib._parsing._responses import type_to_text_format_param

    from tutor.providers.llm import llm_batch
    from tutor.providers.llm.openai_batch import OpenAIBatchClient
    from tutor.providers.llm.openai_client import OpenAIClient

    monkeypatch.setattr(settings, "openai_api_key", "test")
    monkeypatch.setattr(settings, "openai_reasoning_effort", "none")
    fake = _FakeOpenAIBatchAPI()
    assert type(get_llm_client("openai")) is OpenAIClient  # blok dışında normal istemci
    async with llm_batch(idle=0.05, poll=0.01):
        client = get_llm_client("openai")
        assert isinstance(client, OpenAIBatchClient)
        client._batcher.client = fake
        results = await asyncio.gather(
            *(
                client.generate(prompt_id="p", system="s", user=u, output_type=Out, model="m")
                for u in ("bir", "iki", "bozuk", "kirik")
            ),
            return_exceptions=True,
        )
    assert len(fake.created) == 1  # dört istek tek batch işinde
    batch = fake.created[0]
    assert batch["endpoint"] == "/v1/responses"
    body = batch["rows"][0]["body"]
    # normal istekteki (responses.parse) gövdenin aynısı
    assert body["text"] == {"format": type_to_text_format_param(Out)}
    assert body["reasoning"] == {"effort": "none"} and body["instructions"] == "s"
    assert [r.output.title for r in results[:2]] == ["bir", "iki"]
    assert results[0].usage.output_tokens == 5 and results[0].usage.model_version == "m-2026"
    assert isinstance(results[2], LLMError) and isinstance(results[3], LLMError)
    log = [json.loads(line) for line in (tmp_runs / "llm_calls.jsonl").read_text().splitlines()]
    assert len(log) >= 4 and all(r["batch"] for r in log)


async def test_openai_batch_resumes_after_restart(tmp_runs, monkeypatch):
    # Süreç kapanır, iş OpenAI'de sürer; yeniden başlatınca aynı istek yeniden gönderilmez,
    # cevabı kayıttaki işten alınır. Kullanılan cevap tekrar kullanılmaz.
    import asyncio

    from tutor.providers.llm import llm_batch, log_calls_to

    monkeypatch.setattr(settings, "openai_api_key", "test")
    state = tmp_runs / "_batch" / "openai.json"
    remote: dict = {}  # OpenAI tarafı

    async def ask(fake, users, run_dir="r1"):
        async with llm_batch(idle=0.05, poll=0.01, openai_state=state):
            client = get_llm_client("openai")
            client._batcher.client = fake
            with log_calls_to(tmp_runs / run_dir):
                return await asyncio.gather(
                    *(
                        client.generate(
                            prompt_id="p", system="s", user=u, output_type=Out, model="m"
                        )
                        for u in users
                    ),
                    return_exceptions=True,
                )

    first = _FakeOpenAIBatchAPI(remote, hold=True)
    with pytest.raises(TimeoutError):  # süreç cevap gelmeden kapanır
        await asyncio.wait_for(ask(first, ["bir", "iki"]), 0.5)
    assert len(first.created) == 1 and state.exists()

    second = _FakeOpenAIBatchAPI(remote)  # iş bitti
    results = await ask(second, ["iki", "bir"])
    assert second.created == []  # yeniden gönderilmedi
    assert [r.output.title for r in results] == ["iki", "bir"]

    third = _FakeOpenAIBatchAPI(remote)
    again = await ask(third, ["bir"])  # cevap kullanıldı: yeni istek
    other = await ask(third, ["iki"], run_dir="r2")  # başka çalıştırmanın aynı isteği: yeni istek
    assert len(third.created) == 2 and again[0].output.title == "bir"
    assert other[0].output.title == "iki"


async def test_openai_batch_connection_error_does_not_resend(tmp_runs, monkeypatch):
    # İzlerken bağlantı koparsa iş başarısız sayılmaz: sorgu yeniden denenir, istek bir kez gider.
    import asyncio

    import httpx
    from openai import APIConnectionError

    from tutor.providers.llm import llm_batch

    monkeypatch.setattr(settings, "openai_api_key", "test")
    fake = _FakeOpenAIBatchAPI()
    real = fake._retrieve
    fails = {"n": 2}

    async def flaky(batch_id):
        if fails["n"]:
            fails["n"] -= 1
            raise APIConnectionError(request=httpx.Request("GET", "http://x"))
        return await real(batch_id)

    fake.batches.retrieve = flaky
    async with llm_batch(idle=0.05, poll=0.01):
        client = get_llm_client("openai")
        client._batcher.client = fake
        result = await asyncio.wait_for(
            client.generate(prompt_id="p", system="s", user="bir", output_type=Out, model="m"), 5
        )
    assert result.output.title == "bir" and len(fake.created) == 1 and fails["n"] == 0


async def test_openai_batch_no_wait_sends_then_collects(tmp_runs, monkeypatch):
    # Gönder ve çık: ilk çalıştırma isteği gönderir, beklemez; iş bitmeden yeniden çalıştırmak
    # yeni istek göndermez; iş bitince cevap alınır.
    import asyncio

    from tutor.providers.llm import llm_batch, log_calls_to

    monkeypatch.setattr(settings, "openai_api_key", "test")
    state = tmp_runs / "_batch" / "openai.json"
    remote: dict = {}

    async def run(fake):
        async with llm_batch(
            idle=0.05, poll=0.01, openai_state=state, openai_wait=False
        ) as batcher:
            batcher.client = fake
            with log_calls_to(tmp_runs / "r1"):
                call = asyncio.ensure_future(
                    get_llm_client("openai").generate(
                        prompt_id="p", system="s", user="bir", output_type=Out, model="m"
                    )
                )
                settled = asyncio.ensure_future(batcher.settled(quiet=0.2, check=0.02))
                await asyncio.wait({call, settled}, return_when=asyncio.FIRST_COMPLETED)
                settled.cancel()
                if not call.done():
                    call.cancel()
                    return None, batcher
                return call.result(), batcher

    first = _FakeOpenAIBatchAPI(remote, hold=True)
    result, batcher = await run(first)
    assert result is None and len(first.created) == 1 and batcher.sent == 1
    assert batcher.waiting() == 1

    still = _FakeOpenAIBatchAPI(remote, hold=True)  # iş sürüyor
    result, batcher = await run(still)
    assert result is None and still.created == [] and batcher.waiting() == 1

    done = _FakeOpenAIBatchAPI(remote)  # iş bitti
    result, batcher = await run(done)
    assert result.output.title == "bir" and done.created == [] and batcher.waiting() == 0


def test_alibaba_provider_sends_top_level_thinking_flag(monkeypatch):
    from tutor.providers.llm.alibaba_client import AlibabaClient

    assert isinstance(get_llm_client("alibaba"), MockLLMClient)
    monkeypatch.setattr(settings, "dashscope_api_key", "test")
    monkeypatch.setattr(settings, "alibaba_thinking_models", "qwen3.8-max")
    client = get_llm_client("alibaba")
    assert isinstance(client, AlibabaClient) and client.provider == "alibaba"
    # DashScope düşünmeyi üst düzey alanla alır; EVREN/vLLM sohbet şablonu parametresiyle.
    assert client._extra_body("qwen3.8-flash") == {"enable_thinking": False}
    assert client._extra_body("qwen3.8-max") == {"enable_thinking": True}
    evren = EvrenClient("k", "http://x", 10)
    assert evren._extra_body("m") == {"chat_template_kwargs": {"enable_thinking": False}}


async def test_evren_waits_on_busy_and_limits_concurrency(monkeypatch):
    import asyncio

    import httpx
    from openai import RateLimitError

    from tutor.providers.llm import evren_client

    monkeypatch.setattr(evren_client, "_retry_after", lambda e, attempt: 0.01)
    client = EvrenClient("k", "http://x", 10, max_concurrency=3, busy_retries=2, max_per_model=2)
    state = {"active": 0, "peak": 0, "calls": 0}
    ok = json.dumps({"title": "t", "count": 1, "tags": [], "note": None})

    async def create(**kwargs):
        state["calls"] += 1
        first = state["calls"] == 1
        state["active"] += 1
        state["peak"] = max(state["peak"], state["active"])
        await asyncio.sleep(0.02)
        state["active"] -= 1
        if first:  # ilk istek yoğunluk hatası alır, beklenip yeniden denenir
            response = httpx.Response(429, request=httpx.Request("POST", "http://x"))
            raise RateLimitError("yoğun", response=response, body=None)
        message = type("M", (), {"content": ok})()
        choice = type("C", (), {"message": message, "finish_reason": "stop"})()
        usage = type("U", (), {"prompt_tokens": 1, "completion_tokens": 1})()
        return type("R", (), {"choices": [choice], "usage": usage, "model": "m"})()

    monkeypatch.setattr(client._client.chat.completions, "create", create)
    results = await asyncio.gather(
        *(
            client.generate(prompt_id="p", system="s", user="u", output_type=Out, model="m")
            for _ in range(4)
        )
    )
    assert state["peak"] <= 2 and state["calls"] == 5
    assert all(r.output.title == "t" for r in results)
    assert max(r.usage.wait_ms for r in results) > 0


async def test_openai_reasoning_effort_sent_only_when_set(monkeypatch):
    from tutor.providers.llm.openai_client import OpenAIClient

    sent: list[dict] = []

    async def parse(**kwargs):
        sent.append(kwargs)
        usage = type("U", (), {"input_tokens": 1, "output_tokens": 1})()
        out = Out(title="t", count=1, tags=[], note=None)
        return type("R", (), {"output_parsed": out, "usage": usage, "model": "m"})()

    for effort in ("none", ""):
        client = OpenAIClient("k", effort)
        monkeypatch.setattr(client._client.responses, "parse", parse)
        await client.generate(prompt_id="p", system="s", user="u", output_type=Out, model="m")
    assert sent[0]["reasoning"] == {"effort": "none"}
    assert "reasoning" not in sent[1]  # eski modeller bu alanı kabul etmez
