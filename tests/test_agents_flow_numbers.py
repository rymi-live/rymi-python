# packages/python/tests/test_agents_flow_numbers.py
import responses

from rymi import Rymi

URL = "https://api.rymi.live/v1/agents/a1/flow-numbers"


@responses.activate
def test_flow_numbers_sends_only_the_dates_it_was_given(monkeypatch):
    monkeypatch.setenv("RYMI_API_KEY", "rymi_test_123")
    monkeypatch.delenv("RYMI_WORKSPACE", raising=False)
    responses.add(responses.GET, URL, json={"flows": [], "passed_on": []})
    assert Rymi().agents.flow_numbers("a1")["flows"] == []
    Rymi().agents.flow_numbers("a1", from_date="2027-01-01")
    assert [dict(c.request.params) for c in responses.calls] == [{}, {"from": "2027-01-01"}]
