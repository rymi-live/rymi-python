# packages/python/tests/test_agents_clone.py
import json

import pytest
import responses

from rymi import Rymi

API = "https://api.rymi.live/v1"


@pytest.fixture(autouse=True)
def _env(monkeypatch):
    monkeypatch.setenv("RYMI_API_KEY", "rymi_test_123")
    monkeypatch.delenv("RYMI_WORKSPACE", raising=False)


@responses.activate
def test_clone_in_place_sends_empty_body():
    responses.add(responses.POST, f"{API}/agents/a1/clone", json={"status": "created", "id": "a2", "workspace_id": "w1"}, status=201)
    out = Rymi().agents.clone("a1")
    assert json.loads(responses.calls[0].request.body) == {}
    assert out["id"] == "a2"


@responses.activate
def test_clone_into_another_workspace_sends_workspace_id():
    responses.add(responses.POST, f"{API}/agents/a1/clone", json={"status": "created", "id": "a2", "workspace_id": "c1"}, status=201)
    out = Rymi().agents.clone("a1", workspace_id="c1")
    assert json.loads(responses.calls[0].request.body) == {"workspace_id": "c1"}
    assert out["workspace_id"] == "c1"
