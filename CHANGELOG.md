# rymi (Python)

## Unreleased

- `agents.flow_numbers(agent_id, from_date=..., to_date=...)` returns exact counts of what an agent's flows did on its calls.

## 1.21.0 - 2026-12-29

- `calls.end(call_id)` now disconnects everyone on the call and hangs up the phone.
- `agents.place_task_call(agent_id, to=..., on_behalf_of=..., instructions=..., return_fields=[...])` places one call through an agent with task calls enabled. `require_notices=True` refuses it unless the greeting says an AI is calling and for whom, and a recorded call plays the recording notice. `test=True` with no `from_number` calls a phone you confirmed from a shared Rymi test number.

## 1.20.0 - 2026-12-24

- Knowledge sources can be shared by agents of a workspace: `agents.list_workspace_knowledge_sources`, `link_knowledge_source`, `unlink_knowledge_source`, `replace_knowledge_source` and `delete_workspace_knowledge_source`. `delete_knowledge_source` now keeps a source other agents use.
- `agents.create` with a `system_prompt` and no `advanced["prompt_mode"]` makes a `raw` agent that follows the text word for word. `persona` and `playbook` fields alone are written out as one `raw` prompt, which field updates rewrite until someone edits it. Send `"builder"` for the old behaviour.

## 1.19.0 - 2026-12-20

- `agents.clone(agent_id, workspace_id=...)` copies an agent into another workspace of the same account. The result carries `workspace_id`, where the copy landed.
- `numbers.register` takes `sip_trunk_id` to add a number on your own SIP trunk.
- `agents.test(agent_id)` tests the saved agent in text and returns a pass/fail list. Also `start_test`, `get_test_run`, `list_tests`, `add_test_from_call` and `delete_test`.

## 1.18.0 - 2026-12-14

- `keys.create_publishable` takes `allowed_origins`, and `keys.update_publishable(key_id, allowed_origins=[...])` changes the websites a publishable key works on.
- `campaigns.results(campaign_id)` returns one row per person: contact details, latest outcome, call summary and the answers captured on the call.
- `telephony.request_line` takes `financial_services` (India: is the business a bank, NBFC, insurer or other financial service). A yes is refused with a 403.

## 1.17.0

- `rymi.agents.managed_sku_voices(managed_sku_id, language=None)` lists the voices a managed agent on that SKU can switch to. `managed_skus()` no longer returns each SKU's models, fallbacks or default voice, and `agents.get` / `agents.list` leave a managed agent's models out.

## 1.16.0

- `rymi.agents.managed_skus()` lists the managed SKUs the workspace can use, and `rymi.agents.apply_managed_sku(agent_id, managed_sku_id)` moves an existing agent onto one.

## 1.15.0

- `rymi.telephony.release_line()` releases your Rymi number and stops its rental.
- `rymi.telephony.activate_line(agent_id)` buys your Rymi line's number, attaches it to a published agent and charges the first month from credits.

## 1.14.0

- `rymi.agents.publish(agent_id, environment=None, label=None)`: validate the saved draft and make it live (`POST /v1/agents/:id/publish`). Returns `published=False` with `blockers` when the agent isn't ready.
- `contacts.get / update / delete` and the consent call quote the contact id in the path, so an id like `../agents/<id>` can no longer re-target the request.

## 1.13.0

- `rymi.bug_reports.create / list / retrieve`: report a bug and follow its review status (`pending_review` → `approved` → `fixed`).

## 1.12.0

- `billing.list_plans()`, `billing.get_plan()`, `billing.cancel_plan()` and `billing.downgrade_plan(plan_id)` for monthly plans. `list_plans`, `cancel_plan` and `downgrade_plan` return 404 until monthly plans go on sale.

## 1.11.0

- Phone line from Rymi: `telephony.line()`, `telephony.request_line(country, handoff=)`, `telephony.accept_line_terms()` and `telephony.submit_line_kyc(fields=, document=, submit=)`.
- `agents.pending_publish(agent_id)` returns the latest held edit for an agent on a phone line from Rymi.
- `contacts.record_consent(phone, source=, consent_text=)` records voice consent by phone number and appends a `consent_events` audit row.

## 1.10.0

- `phone_confirmation.request_code(phone)` sends a WhatsApp code to a shared-test-line destination. `phone_confirmation.status` also reports a code that is waiting. A person types the code at `entry_url`; no secret key can submit one.

## 1.9.0

- `phone_confirmation.start(phone)` and `phone_confirmation.status(phone)` start and check WhatsApp confirmation for a shared-test-line destination. `start` does not confirm the number.
- API errors use the response `message` when the body has one, and `error` otherwise.

## 1.8.0

- `calls.create` takes `test=True`. Rymi stores the call as a test (`metadata.source` `mcp_test`), caps it at 5 minutes, and dials from the shared test number when you omit `from_number`. The destination must be a number you confirmed on WhatsApp. Publishable keys cannot use it.

## 1.7.1

- `calls.add_participants` documents adding one or more participants to a live call.

## 1.7.0

- **Breaking:** a workspace's `role` and a workspace member's `role` are no longer `owner`. Workspace roles are `admin`, `editor`, `client` and `viewer`; a workspace's `role` is `None` for a Billing member with no workspace role.
- **Breaking:** `billing.set_auto_recharge`, `set_alerts` and `set_country` return `403` for every API key. Top up and change billing in Studio.
- Accounts and scoped keys: `accounts.list`, `get`, `update`, `list_members`, `add_member`, `update_member`, `remove_member`, and `workspaces`; `keys.create(kind=, scopes=, label=)` and `keys.self()`.
- `workspaces.create(name, account=...)` creates the workspace in that account. `accounts.update_member` returns `{"member": {"user_id", "role"}}`, with no `email`.

## 1.6.0

- `workspaces.delete(workspace_id)` deletes an empty workspace. Owner only, never your first workspace (`400` `cannot_delete_primary`); `409` `workspace_not_empty` lists the `blockers`.

## 1.5.0

- `Rymi(workspace=…)`, the `RYMI_WORKSPACE` environment variable, and `with_workspace(id)` send `Rymi-Workspace` on every request.
- New `workspaces` resource: `list`, `create` (including `parent` for a client workspace), `update`, `usage`, `list_members`, `add_member`, `remove_member`.
- Compliance settings: `compliance.get_settings`, `update_settings`, and `preview_settings`. `update_settings(operating_country=None)` clears the country.
- `billing.set_country` sets the billing country. Locked after the first paid invoice (`409` `billing_country_locked`).

## 1.4.0

- `campaigns.intake.get / set / rotate / disable` for a campaign's lead-intake URL.
- `agents.get_share_link / set_share_link / regenerate_share_link` for an agent's public share link.
- New `tool_secrets` resource (`list`, `set(name, value, host)`, `delete`) for API-tool header secrets referenced as `{{secrets.NAME}}`, matching the Node SDK.

## 1.3.0

- Removed the four-tier role pricing from cost estimation. `billing.estimate()`
  now takes `stt_model` / `llm_model` / `tts_model` / `duration_seconds` instead
  of a `tier`, matching the two-track pricing model (managed SKUs vs custom
  agents at component cost + $0.02/min). The old `tier` argument was already
  ignored by the server.
- Removed the `agent_role` parameter from `agents.preview_stack()`. The
  stack-preview endpoint resolves stacks from languages and provider config; the
  `agent_role` argument was unused.
