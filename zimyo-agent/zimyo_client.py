import requests

from config import Config


class ZimyoClient:
    """
    Thin wrapper around the Zimyo Service Desk API.

    NOTE: `list_new_tickets` and `reply_to_ticket` are written against
    plausible REST conventions (Bearer auth, JSON body) but the exact
    request/response shape has NOT been verified against Zimyo's real
    API docs. Once you have those docs, check:
      - auth scheme (Bearer token vs API key header vs OAuth)
      - the actual list endpoint's query params (pagination, filters)
      - the actual reply endpoint's request body field names
    and adjust this file accordingly.
    """

    def __init__(self, config: Config = Config):
        self.config = config
        self.session = requests.Session()
        self.session.headers.update(
            {
                "Authorization": f"Bearer {config.api_key}",
                "Accept": "application/json",
                "Content-Type": "application/json",
            }
        )

    def _url(self, path: str) -> str:
        return f"{self.config.api_base_url.rstrip('/')}/{path.lstrip('/')}"

    def list_tickets(self, since_iso: str) -> list:
        resp = self.session.get(
            self._url(self.config.tickets_list_path),
            params={"created_after": since_iso},
            timeout=30,
        )
        resp.raise_for_status()
        data = resp.json()
        return data.get("data", data) if isinstance(data, dict) else data

    def reply_to_ticket(self, ticket_id, message: str) -> None:
        path = self.config.ticket_reply_path.format(ticket_id=ticket_id)
        resp = self.session.post(
            self._url(path),
            json={"message": message, "is_public": True},
            timeout=30,
        )
        resp.raise_for_status()
