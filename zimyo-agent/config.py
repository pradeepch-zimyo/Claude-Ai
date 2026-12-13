import os

from dotenv import load_dotenv

load_dotenv()

DEMO_MODE = os.environ.get("DEMO_MODE") == "1"


def _required(name):
    value = os.environ.get(name)
    if DEMO_MODE and (not value or value.startswith("REPLACE_WITH")):
        return "demo"
    if not value or value.startswith("REPLACE_WITH"):
        raise RuntimeError(
            f"Missing or placeholder value for required env var '{name}'. "
            f"Copy .env.example to .env and fill in your real Zimyo API details."
        )
    return value


class Config:
    demo_mode = DEMO_MODE
    api_base_url = _required("ZIMYO_API_BASE_URL")
    api_key = _required("ZIMYO_API_KEY")

    tickets_list_path = os.environ.get("ZIMYO_TICKETS_LIST_PATH", "/servicedesk/tickets")
    ticket_reply_path = os.environ.get(
        "ZIMYO_TICKET_REPLY_PATH", "/servicedesk/tickets/{ticket_id}/reply"
    )

    field_ticket_id = os.environ.get("ZIMYO_FIELD_TICKET_ID", "id")
    field_status = os.environ.get("ZIMYO_FIELD_STATUS", "status")
    field_reply_count = os.environ.get("ZIMYO_FIELD_REPLY_COUNT", "reply_count")
    field_created_at = os.environ.get("ZIMYO_FIELD_CREATED_AT", "created_at")
    field_subject = os.environ.get("ZIMYO_FIELD_SUBJECT", "subject")
    field_customer_name = os.environ.get("ZIMYO_FIELD_CUSTOMER_NAME", "customer_name")

    new_ticket_statuses = [
        s.strip().lower()
        for s in os.environ.get("ZIMYO_NEW_TICKET_STATUSES", "new,open").split(",")
        if s.strip()
    ]

    state_file_path = os.environ.get("STATE_FILE_PATH", "./state/processed_tickets.json")
    initial_lookback_hours = int(os.environ.get("INITIAL_LOOKBACK_HOURS", "24"))
