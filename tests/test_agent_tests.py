import responses

from rymi import Rymi

API = "https://api.rymi.live/v1"


@responses.activate
def test_agents_test_starts_a_run_and_waits_for_it(monkeypatch):
    monkeypatch.setenv("RYMI_API_KEY", "rymi_test")
    monkeypatch.setattr("rymi.resources.agents.time.sleep", lambda _s: None)
    responses.add(responses.POST, f"{API}/agents/a1/test", json={"run_id": "r1", "status": "running"}, status=202)
    responses.add(responses.GET, f"{API}/agents/a1/test/r1", json={"run_id": "r1", "status": "running"})
    responses.add(responses.GET, f"{API}/agents/a1/test/r1", json={"run_id": "r1", "status": "completed", "failed": 1})
    assert Rymi().agents.test("a1")["failed"] == 1
    assert len(responses.calls) == 3
