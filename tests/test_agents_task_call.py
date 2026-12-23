import json

import responses

from rymi import Rymi


@responses.activate
def test_place_task_call_sends_the_body_as_given(monkeypatch):
    monkeypatch.setenv("RYMI_API_KEY", "rymi_test_123")
    monkeypatch.delenv("RYMI_WORKSPACE", raising=False)
    responses.add(responses.POST, "https://api.rymi.live/v1/agents/a1/task-calls", json={"call_id": "c1", "status": "queued"})
    fields = [{"name": "ok", "description": "Confirmed?"}]
    out = Rymi().agents.place_task_call(
        "a1", to="+919812345678", on_behalf_of="Sharma Clinic", instructions="Confirm", return_fields=fields, require_notices=True,
    )
    assert out["call_id"] == "c1"
    assert json.loads(responses.calls[0].request.body) == {
        "to": "+919812345678", "on_behalf_of": "Sharma Clinic", "instructions": "Confirm", "return_fields": fields, "require_notices": True,
    }
