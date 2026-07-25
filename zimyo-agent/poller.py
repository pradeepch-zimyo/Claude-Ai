import logging
from datetime import datetime, timedelta, timezone

from config import Config
from reply_templates import render_first_reply
from state_store import StateStore
from zimyo_client import ZimyoClient

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("zimyo-agent")


def is_new_unanswered(ticket: dict, config: Config) -> bool:
    status = str(ticket.get(config.field_status, "")).lower()
    reply_count = ticket.get(config.field_reply_count, 0) or 0
    return status in config.new_ticket_statuses and int(reply_count) == 0


def run_once(config: Config = Config) -> int:
    client = ZimyoClient(config)
    state = StateStore(config.state_file_path)

    since = datetime.now(timezone.utc) - timedelta(hours=config.initial_lookback_hours)
    tickets = client.list_tickets(since_iso=since.isoformat())

    replied = 0
    for ticket in tickets:
        ticket_id = ticket.get(config.field_ticket_id)
        if ticket_id is None:
            log.warning("Skipping ticket with no id field: %s", ticket)
            continue
        if state.is_processed(ticket_id):
            continue
        if not is_new_unanswered(ticket, config):
            continue

        message = render_first_reply(ticket, config)
        try:
            client.reply_to_ticket(ticket_id, message)
            state.mark_processed(ticket_id)
            replied += 1
            log.info("Auto-replied to ticket %s", ticket_id)
        except Exception:
            log.exception("Failed to reply to ticket %s", ticket_id)

    log.info("Run complete: %d ticket(s) auto-replied to", replied)
    return replied


if __name__ == "__main__":
    run_once()
