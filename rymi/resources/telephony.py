from typing import Any, Dict, Optional
from rymi.client import RymiClient

class TelephonyResource:
    """Inspect and manage the connected telephony carrier.

    Most teams connect a carrier once from the dashboard; ``connect`` /
    ``disconnect`` exist for programmatic provisioning and require carrier
    credentials.
    """

    def __init__(self, client: RymiClient):
        self.client = client

    def status(self) -> Dict[str, Any]:
        """Report whether a carrier is connected, and which provider/account."""
        return self.client.get("/telephony/status")

    def numbers(self) -> Dict[str, Any]:
        """List numbers available on the connected telephony carrier account."""
        return self.client.get("/telephony/numbers")

    def connect(
        self,
        provider: str,
        auth_id: Optional[str] = None,
        auth_token: Optional[str] = None,
        api_key: Optional[str] = None,
        api_secret: Optional[str] = None,
        signature_secret: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Connect a telephony carrier. Requires that carrier's credentials."""
        payload: Dict[str, Any] = {"provider": provider}
        for key, value in (
            ("auth_id", auth_id),
            ("auth_token", auth_token),
            ("api_key", api_key),
            ("api_secret", api_secret),
            ("signature_secret", signature_secret),
        ):
            if value is not None:
                payload[key] = value
        return self.client.post("/telephony/connect", json=payload)

    def disconnect(self) -> Dict[str, Any]:
        """Disconnect the currently connected carrier."""
        return self.client.post("/telephony/disconnect")

    def line(self) -> Dict[str, Any]:
        """Get the workspace's phone line from Rymi: status, KYC items still missing,
        call limits, and the release date when rental is unpaid."""
        return self.client.get("/telephony/line")

    def request_line(
        self,
        country: str,
        handoff: Optional[str] = None,
        financial_services: Optional[bool] = None,
    ) -> Dict[str, Any]:
        """Start or resume a phone line from Rymi for ``"IN"`` or ``"US"``.

        ``handoff`` is ``"studio"`` (default), ``"whatsapp"`` or ``"both"``. Returns the
        Studio onboarding URL in ``studio_url``.

        ``financial_services`` (India only) is the answer to "Is your business a bank,
        NBFC, insurer or other financial service?". ``True`` is refused with
        ``financial_services``: Indian rules put those businesses on 160-series numbers,
        which Rymi doesn't offer. An India line can't activate until it is answered.
        """
        payload: Dict[str, Any] = {"country": country}
        if handoff is not None:
            payload["handoff"] = handoff
        if financial_services is not None:
            payload["financial_services"] = financial_services
        return self.client.post("/telephony/line/request", json=payload)

    def accept_line_terms(self) -> Dict[str, Any]:
        """Accept the current phone line terms for the workspace's line."""
        return self.client.post("/telephony/line/accept-terms", json={})

    def submit_line_kyc(
        self,
        fields: Optional[Dict[str, str]] = None,
        document: Optional[Dict[str, str]] = None,
        submit: Optional[bool] = None,
    ) -> Dict[str, Any]:
        """Update India KYC for the line, optionally upload one document and submit.

        ``document`` is ``{"filename", "mime_type", "content_base64"}`` (PDF, JPEG or
        PNG). With ``submit=True`` Rymi files the application once nothing is missing.
        """
        payload: Dict[str, Any] = {}
        if fields is not None:
            payload["fields"] = fields
        if document is not None:
            payload["document"] = document
        if submit is not None:
            payload["submit"] = submit
        return self.client.post("/telephony/line/kyc", json=payload)

    def activate_line(self, agent_id: str) -> Dict[str, Any]:
        """Buy the line's number, attach it to a published agent and charge the first
        month from credits.

        India lines whose KYC is still in review return ``{"waiting_for_kyc": True}``
        and activate once verification is approved.
        """
        payload: Dict[str, Any] = {"agent_id": agent_id}
        return self.client.post("/telephony/line/activate", json=payload)

    def release_line(self) -> Dict[str, Any]:
        """Release the line's number back to the carrier and stop its monthly rental.
        Final: the same number can't be recovered. A line still setting up is cancelled.
        """
        return self.client.post("/telephony/line/release", json={})
