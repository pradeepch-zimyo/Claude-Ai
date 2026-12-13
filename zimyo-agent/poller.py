import logging
from datetime import datetime, timedelta, timezone

from config import Config
from reply_templates import render_first_reply
from state_store import StateStore

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("zimyo-agent")


def build_client(config: Config):
    if config.demo_mode:
        from demo_client import DemoClient

        return DemoClient(config)
    from zimyo_client import ZimyoClient

    return ZimyoClient(config)


def is_new_unanswered(ticket: dict, config: Config) -> bool:
    status = str(ticket.get(config.field_status, "")).lower()
    reply_count = ticket.get(config.field_reply_count, 0) or 0
    return status in config.new_ticket_statuses and int(reply_count) == 0


def run_once(config: Config = Config, client=None) -> int:
    client = client or build_client(config)
    state = StateStore(config.state_file_path)
    started_at = datetime.now(timezone.utc).isoformat()

    try:
        since = datetime.now(timezone.utc) - timedelta(hours=config.initial_lookback_hours)
        tickets = client.list_tickets(since_iso=since.isoformat())
    except Exception as exc:
        state.record_run(started_at, 0, error=str(exc))
        raise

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
            state.record_reply(
                ticket_id,
                ticket.get(config.field_subject),
                ticket.get(config.field_customer_name),
                message,
            )
            replied += 1
            log.info("Auto-replied to ticket %s", ticket_id)
        except Exception:
            log.exception("Failed to reply to ticket %s", ticket_id)

    state.record_run(started_at, replied)
    log.info("Run complete: %d ticket(s) auto-replied to", replied)
    return replied


if __name__ == "__main__":
    run_once()
