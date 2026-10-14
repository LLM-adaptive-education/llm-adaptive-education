import json

import httpx
import pytest

from tutor.api.main import app
from tutor.config import settings
from tutor.jobs import InProcessJobQueue


@pytest.fixture(autouse=True)
def fresh_queue(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "runs_dir", tmp_path)
    app.state.queue = InProcessJobQueue()


@pytest.fixture
async def client():
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as c:
        yield c


def parse_sse(text: str) -> list[dict]:
    events = []
    for block in text.strip().split("\n\n"):
        fields = dict(line.split(": ", 1) for line in block.splitlines())
        events.append(
            {"id": int(fields["id"]), "event": fields["event"], **json.loads(fields["data"])}
        )
    return events


async def test_demo_job_streams_events_until_done(client, tmp_path):
    job = (await client.post("/jobs/demo", params={"steps": 2, "delay_ms": 10})).json()
    resp = await client.get(f"/jobs/{job['id']}/events")
    events = parse_sse(resp.text)
    types = [e["event"] for e in events]
    assert types[0] == "status" and types[-1] == "done"
    assert types.count("progress") == 2 and "segment_ready" in types
    assert [e["id"] for e in events] == list(range(len(events)))
    saved = json.loads((tmp_path / job["id"] / "job.json").read_text())
    assert saved["status"] == "done"


async def test_reconnect_with_last_event_id_skips_seen_events(client):
    job = (await client.post("/jobs/demo", params={"steps": 2, "delay_ms": 10})).json()
    first = parse_sse((await client.get(f"/jobs/{job['id']}/events")).text)
    resumed = parse_sse(
        (await client.get(f"/jobs/{job['id']}/events", headers={"Last-Event-ID": "2"})).text
    )
    assert [e["id"] for e in resumed] == [e["id"] for e in first if e["id"] > 2]


async def test_failing_job_reports_error():
    queue = app.state.queue

    async def boom(ctx):
        ctx.emit("progress", "başladı")
        raise RuntimeError("bozuldu")

    job = queue.submit("test", boom)
    events = [e async for e in queue.subscribe(job.id)]
    assert events[-1].type == "error" and "bozuldu" in events[-1].message
    assert queue.get(job.id).status == "failed"


async def test_unknown_job_is_404(client):
    assert (await client.get("/jobs/yok")).status_code == 404
    assert (await client.get("/jobs/yok/events")).status_code == 404
