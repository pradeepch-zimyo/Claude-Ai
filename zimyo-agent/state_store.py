import json
import os
from datetime import datetime, timezone

MAX_RUNS = 50


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


class StateStore:
    """Tracks which tickets already received the auto-reply (so reruns never
    double-reply) plus a history of replies sent and polling runs."""

    def __init__(self, path: str):
        self.path = path
        os.makedirs(os.path.dirname(self.path) or ".", exist_ok=True)
        data = self._load()
        self._processed_ids = set(data.get("processed_ticket_ids", []))
        self.replies = data.get("replies", [])
        self.runs = data.get("runs", [])

    def _load(self) -> dict:
        if not os.path.exists(self.path):
            return {}
        with open(self.path, "r") as f:
            return json.load(f)

    def is_processed(self, ticket_id) -> bool:
        return str(ticket_id) in self._processed_ids

    def record_reply(self, ticket_id, subject, customer_name, message) -> None:
        self._processed_ids.add(str(ticket_id))
        self.replies.append(
            {
                "ticket_id": str(ticket_id),
                "subject": subject,
                "customer_name": customer_name,
                "message": message,
                "replied_at": _now(),
            }
        )
        self._save()

    def record_run(self, started_at: str, replied: int, error: str = None) -> None:
        self.runs.append(
            {"started_at": started_at, "finished_at": _now(), "replied": replied, "error": error}
        )
        self.runs = self.runs[-MAX_RUNS:]
        self._save()

    def _save(self) -> None:
        with open(self.path, "w") as f:
            json.dump(
                {
                    "processed_ticket_ids": sorted(self._processed_ids),
                    "replies": self.replies,
                    "runs": self.runs,
                },
                f,
                indent=2,
            )
