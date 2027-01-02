import time
from typing import Any, Dict, List, Optional
from urllib.parse import quote
from rymi.client import RymiClient

class AgentsResource:
    """Manage AI Agents."""
    
    def __init__(self, client: RymiClient):
        self.client = client
        
    def list(self, **params: Any) -> Dict[str, Any]:
        """Retrieve a list of all your AI Agents."""
        return self.client.get("/agents", params=params or None)
        
    def retrieve(self, agent_id: str) -> Dict[str, Any]:
        """Retrieve a single AI Agent by its unique ID."""
        return self.client.get(f"/agents/{agent_id}")
        
    def create(self, name: str, system_prompt: Optional[str] = None, voice: Optional[str] = None, language: Optional[str] = None, **kwargs: Any) -> Dict[str, Any]:
        """Create a new AI Agent. It follows ``system_prompt`` word for word."""
        prompt = kwargs.pop("prompt", None)
        payload = {"name": name}
        if system_prompt or prompt:
            payload["system_prompt"] = system_prompt or prompt
        if voice:
            payload["voice"] = voice
        if language:
            payload["language"] = language
        payload.update(kwargs)
            
        return self.client.post("/agents", json=payload)
        
    def update(self, agent_id: str, name: Optional[str] = None, system_prompt: Optional[str] = None, voice: Optional[str] = None, language: Optional[str] = None, **kwargs: Any) -> Dict[str, Any]:
        """Update an existing AI Agent."""
        prompt = kwargs.pop("prompt", None)
        payload = {}
        if name: payload["name"] = name
        if system_prompt or prompt: payload["system_prompt"] = system_prompt or prompt
        if voice: payload["voice"] = voice
        if language: payload["language"] = language
        payload.update(kwargs)
            
        return self.client.put(f"/agents/{agent_id}", json=payload)
        
    def delete(self, agent_id: str) -> Dict[str, Any]:
        """Delete an AI Agent permanently."""
        return self.client.delete(f"/agents/{agent_id}")

    def llm_options(self) -> Dict[str, Any]:
        """Retrieve model and voice catalog options."""
        return self.client.get("/agents/llm-options")

    def managed_skus(self) -> Dict[str, Any]:
        """List the managed SKUs this workspace can use: what each is for, its languages and price per minute."""
        return self.client.get("/managed-skus")

    def managed_sku_voices(self, managed_sku_id: str, language: Optional[str] = None) -> Dict[str, Any]:
        """List the voices a managed agent on this SKU can switch to, optionally for one language ("hi-IN" or "hi")."""
        params = {"language": language} if language else None
        return self.client.get(f"/managed-skus/{quote(managed_sku_id, safe='')}/voices", params=params)

    def apply_managed_sku(self, agent_id: str, managed_sku_id: str, language: Optional[str] = None) -> Dict[str, Any]:
        """Move an existing agent onto a managed SKU. Keeps its prompt, persona, playbook and tools."""
        body: Dict[str, Any] = {"managed_sku_id": managed_sku_id}
        if language:
            body["language"] = language
        return self.client.post(f"/agents/{agent_id}/apply-managed-sku", json=body)

    def generate(self, prompt: str, options: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Generate a structured agent draft from a plain-English brief."""
        payload: Dict[str, Any] = {"prompt": prompt}
        if options:
            payload["options"] = options
        return self.client.post("/agents/generate", json=payload)

    def list_calls(self, agent_id: str, limit: int = 50, offset: int = 0, status: Optional[str] = None) -> Dict[str, Any]:
        """List calls made with a specific agent."""
        params: Dict[str, Any] = {"limit": limit, "offset": offset}
        if status:
            params["status"] = status
        return self.client.get(f"/agents/{agent_id}/calls", params=params)

    def flow_numbers(self, agent_id: str, from_date: Optional[str] = None, to_date: Optional[str] = None) -> Dict[str, Any]:
        """Exact counts of what this agent's flows did on its calls, and where calls were passed.

        ``from_date`` and ``to_date`` are ISO 8601. The last 30 days if left out, at most 90.
        """
        params = {k: v for k, v in (("from", from_date), ("to", to_date)) if v}
        return self.client.get(f"/agents/{agent_id}/flow-numbers", params=params)

    def clone(self, agent_id: str, workspace_id: Optional[str] = None) -> Dict[str, Any]:
        """Duplicate an existing agent. The copy gets ' (Copy)' appended to its name.

        Pass ``workspace_id`` to copy it into another workspace of the same account
        (you need Admin or Editor there). ``workspace_id`` in the result is where it landed.
        """
        payload: Dict[str, Any] = {"workspace_id": workspace_id} if workspace_id else {}
        return self.client.post(f"/agents/{agent_id}/clone", json=payload)

    def place_task_call(
        self,
        agent_id: str,
        *,
        to: str,
        on_behalf_of: str,
        instructions: str,
        return_fields: List[Dict[str, Any]],
        **kwargs: Any,
    ) -> Dict[str, Any]:
        """Call one number through an agent with ``features.task_calls_enabled``. Places a real, billable call.

        Optional: ``opening_line``, ``from_number``, ``require_notices`` (refuse the call unless its
        greeting says an AI is calling and for whom, and a recorded call plays the recording notice)
        and ``test`` (with no ``from_number``, dial from a shared Rymi test number to a phone this
        account has confirmed).
        """
        payload = {"to": to, "on_behalf_of": on_behalf_of, "instructions": instructions, "return_fields": return_fields, **kwargs}
        return self.client.post(f"/agents/{agent_id}/task-calls", json=payload)

    def validate_publish(self, agent_id: Optional[str] = None, **kwargs: Any) -> Dict[str, Any]:
        """Check whether an agent is ready to go live without persisting changes."""
        payload: Dict[str, Any] = {}
        if agent_id:
            payload["agent_id"] = agent_id
        payload.update(kwargs)
        return self.client.post("/agents/validate-publish", json=payload)

    def publish(self, agent_id: str, environment: Optional[str] = None, label: Optional[str] = None) -> Dict[str, Any]:
        """Validate the saved draft and make it the live version.

        Returns HTTP 200 with ``published=False`` and ``blockers`` when the agent isn't
        ready, so check ``blockers`` rather than waiting for an exception.
        ``environment`` is ``"production"`` (default) or ``"staging"``.
        """
        payload: Dict[str, Any] = {}
        if environment:
            payload["environment"] = environment
        if label is not None:
            payload["label"] = label
        return self.client.post(f"/agents/{quote(agent_id, safe='')}/publish", json=payload)

    def apply_changes(self, current_config: Dict[str, Any], changes: list, mode: str = "edit", lenient: bool = False) -> Dict[str, Any]:
        """Validate and resolve a flat key/value change-set. Does NOT persist — follow up with update()."""
        return self.client.post("/agents/apply-changes", json={
            "currentConfig": current_config,
            "changes": changes,
            "mode": mode,
            "lenient": lenient,
        })

    def enrich_company(self, company_name: str, website_url: str) -> Dict[str, Any]:
        """Auto-generate a company description from a website URL using AI + Google Search."""
        return self.client.post("/agents/enrich-company", json={
            "companyName": company_name,
            "websiteUrl": website_url,
        })

    def preview_stack(
        self,
        supported_languages: List[str],
        language: Optional[str] = None,
        current_provider_config: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Resolve the model stack (STT/LLM/TTS), blockers, and warnings for a set of
        supported languages without saving."""
        payload: Dict[str, Any] = {"supported_languages": supported_languages}
        if language is not None:
            payload["language"] = language
        if current_provider_config is not None:
            payload["current_provider_config"] = current_provider_config
        return self.client.post("/agents/stack-preview", json=payload)

    def pending_publish(self, agent_id: str) -> Dict[str, Any]:
        """Get the latest held edit for an agent on a phone line from Rymi.

        ``pending_publish`` is ``None`` when nothing is held; otherwise its ``status``
        is ``pending``, ``approved``, ``rejected`` or ``stale``.
        """
        return self.client.get(f"/agents/{agent_id}/pending-publish")

    def list_knowledge_sources(self, agent_id: str) -> Dict[str, Any]:
        """List the knowledge sources (RAG context) attached to an agent."""
        return self.client.get(f"/agents/{agent_id}/knowledge-sources")

    def add_knowledge_source(
        self,
        agent_id: str,
        kind: str,
        title: str,
        text: Optional[str] = None,
        url: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Add a knowledge source from raw text (kind='text') or a URL (kind='url')."""
        payload: Dict[str, Any] = {"kind": kind, "title": title}
        if text is not None:
            payload["text"] = text
        if url is not None:
            payload["url"] = url
        return self.client.post(f"/agents/{agent_id}/knowledge-sources", json=payload)

    def list_workspace_knowledge_sources(self) -> Dict[str, Any]:
        """Every knowledge source in the workspace, with the agents using each one."""
        return self.client.get("/knowledge-sources")

    def link_knowledge_source(self, agent_id: str, source_id: str) -> Dict[str, Any]:
        """Use a source the workspace already has in this agent too."""
        return self.client.post(f"/agents/{agent_id}/knowledge-sources/{source_id}/link", json={})

    def unlink_knowledge_source(self, agent_id: str, source_id: str) -> Dict[str, Any]:
        """Stop using a source in this agent. The source stays in the workspace."""
        return self.client.delete(f"/agents/{agent_id}/knowledge-sources/{source_id}/link")

    def replace_knowledge_source(
        self,
        source_id: str,
        kind: str,
        title: Optional[str] = None,
        text: Optional[str] = None,
        url: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Replace a source's text or link, for every agent using it, live calls included."""
        payload: Dict[str, Any] = {"kind": kind}
        if title is not None:
            payload["title"] = title
        if text is not None:
            payload["text"] = text
        if url is not None:
            payload["url"] = url
        return self.client.put(f"/knowledge-sources/{source_id}", json=payload)

    def delete_workspace_knowledge_source(self, source_id: str) -> Dict[str, Any]:
        """Delete a source for every agent in the workspace."""
        return self.client.delete(f"/knowledge-sources/{source_id}")

    def delete_knowledge_source(self, agent_id: str, source_id: str) -> Dict[str, Any]:
        """Remove a source from an agent. It is deleted when no other agent uses it."""
        return self.client.delete(f"/agents/{agent_id}/knowledge-sources/{source_id}")

    def list_changes(self, agent_id: str, since: Optional[str] = None) -> Dict[str, Any]:
        """List recorded configuration changes for an agent (optionally since an ISO timestamp)."""
        params = {"since": since} if since else None
        return self.client.get(f"/agents/{agent_id}/changes", params=params)

    def undo_change(self, agent_id: str, change_id: str) -> Dict[str, Any]:
        """Undo a single recorded configuration change, reverting that field to its previous value."""
        return self.client.post(f"/agents/{agent_id}/changes/{change_id}/undo", json={})

    def test(self, agent_id: str, new_tests: bool = False, timeout: float = 300) -> Dict[str, Any]:
        """Test the saved agent: Rymi chats with it as a few callers and returns a pass/fail list.

        Starts a run, waits for it (about a minute) and returns it. Costs credits: see
        ``list_tests()["price_credits"]``. If it is still running after ``timeout`` seconds the run
        comes back with status "running"; read it later with ``get_test_run``.
        """
        run_id = self.start_test(agent_id, new_tests=new_tests)["run_id"]
        deadline = time.monotonic() + timeout
        while True:
            run = self.get_test_run(agent_id, run_id)
            if run["status"] != "running" or time.monotonic() >= deadline:
                return run
            time.sleep(2)

    def start_test(self, agent_id: str, new_tests: bool = False) -> Dict[str, Any]:
        """Start a test run without waiting for it. ``new_tests`` rewrites Rymi's own tests first."""
        return self.client.post(f"/agents/{agent_id}/test", json={"new_tests": True} if new_tests else {})

    def get_test_run(self, agent_id: str, run_id: str) -> Dict[str, Any]:
        """Read a test run: running, completed or failed, with the pass/fail list."""
        return self.client.get(f"/agents/{agent_id}/test/{run_id}")

    def list_tests(self, agent_id: str) -> Dict[str, Any]:
        """The agent's tests, what a run costs, and the last run."""
        return self.client.get(f"/agents/{agent_id}/tests")

    def add_test_from_call(self, agent_id: str, call_id: str, expected: str) -> Dict[str, Any]:
        """Turn a call into a test. ``expected`` is one line on what should have happened."""
        return self.client.post(f"/agents/{agent_id}/tests", json={"call_id": call_id, "expected": expected})

    def delete_test(self, agent_id: str, test_id: str) -> Dict[str, Any]:
        """Remove a test."""
        return self.client.delete(f"/agents/{agent_id}/tests/{test_id}")

    def run_evals(self, agent_id: str, mode: Optional[str] = None) -> Dict[str, Any]:
        """Run the evaluation suite for an agent. mode='synthetic' (default) or 'live'."""
        path = f"/agents/{agent_id}/evals/run"
        if mode:
            path += f"?mode={mode}"
        return self.client.post(path, json={})

    def list_eval_runs(self, agent_id: str) -> Dict[str, Any]:
        """List previous evaluation runs for an agent."""
        return self.client.get(f"/agents/{agent_id}/evals/runs")

    def get_eval_run(self, agent_id: str, run_id: str) -> Dict[str, Any]:
        """Retrieve a single evaluation run, including per-scenario scores."""
        return self.client.get(f"/agents/{agent_id}/evals/runs/{run_id}")

    def get_share_link(self, agent_id: str) -> Dict[str, Any]:
        """Get the agent's public share link (``link`` is None if it has none)."""
        res = self.client.get(f"/agents/{agent_id}/testers")
        return {"link_feature": res.get("link_feature"), "link": res.get("link")}

    def set_share_link(self, agent_id: str, **settings: Any) -> Dict[str, Any]:
        """Create or update the public share link: enabled, minutes_limit, max_call_seconds, max_concurrent, calls_per_ip_hour."""
        return self.client.put(f"/agents/{agent_id}/share-link", json=settings)

    def regenerate_share_link(self, agent_id: str) -> Dict[str, Any]:
        """Issue a new share URL. The old one stops working immediately."""
        return self.client.post(f"/agents/{agent_id}/share-link/regenerate", json={})
