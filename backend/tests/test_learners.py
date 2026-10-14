import httpx
import pytest

from tutor.api.main import app
from tutor.config import settings


@pytest.fixture(autouse=True)
def tmp_runs(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "runs_dir", tmp_path)


@pytest.fixture
async def client():
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as c:
        yield c


async def test_create_get_update_learner(client, example):
    body = example("learner_profile")
    for key in ("learner_id", "language"):
        body.pop(key)
    created = (await client.post("/learners", json=body)).json()
    assert created["learner_id"].startswith("lr_") and created["language"] == "tr"
    got = (await client.get(f"/learners/{created['learner_id']}")).json()
    assert got == created
    body["pace"] = "fast_summary"
    updated = (await client.put(f"/learners/{created['learner_id']}", json=body)).json()
    assert updated["pace"] == "fast_summary" and updated["learner_id"] == created["learner_id"]


async def test_invalid_profile_and_unknown_learner(client, example):
    body = example("learner_profile")
    body.pop("learner_id"), body.pop("language")
    body["tone"] = "kaba"
    assert (await client.post("/learners", json=body)).status_code == 422
    assert (await client.get("/learners/lr_yok")).status_code == 404
    assert (await client.get("/learners/..%2Fx")).status_code == 404
