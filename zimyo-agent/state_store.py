import json
import os


class StateStore:
    """Tracks which ticket IDs have already received the auto-reply, so
    reruns (e.g. an hourly poll) never send a duplicate reply."""

    def __init__(self, path: str):
        self.path = path
        os.makedirs(os.path.dirname(self.path) or ".", exist_ok=True)
        self._processed_ids = self._load()

    def _load(self) -> set:
        if not os.path.exists(self.path):
            return set()
        with open(self.path, "r") as f:
            return set(json.load(f).get("processed_ticket_ids", []))

    def is_processed(self, ticket_id) -> bool:
        return str(ticket_id) in self._processed_ids

    def mark_processed(self, ticket_id) -> None:
        self._processed_ids.add(str(ticket_id))
        self._save()

    def _save(self) -> None:
        with open(self.path, "w") as f:
            json.dump({"processed_ticket_ids": sorted(self._processed_ids)}, f, indent=2)
