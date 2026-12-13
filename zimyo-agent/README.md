# Zimyo Service Desk Auto-Reply Agent

Automatically sends a first acknowledgement reply to customers as soon as a
new ticket is raised on Zimyo Service Desk.

## How it works

1. `poller.py` polls the Zimyo tickets API for tickets created since the
   last run (or the last `INITIAL_LOOKBACK_HOURS` hours on first run).
2. For each ticket that is new/open **and has zero replies yet**, it sends
   an acknowledgement message (`reply_templates.py`) via the Zimyo reply API.
3. Every ticket it replies to is recorded in `state/processed_tickets.json`
   so it's never replied to twice, even if the poll runs again.

## Status: not yet live

This repo has the full polling/reply logic, but the Zimyo-specific parts are
placeholders because we don't yet have Zimyo's API documentation:

- `zimyo_client.py` guesses at a REST convention (Bearer token, `/servicedesk/tickets`
  list endpoint, `/servicedesk/tickets/{id}/reply` reply endpoint). **Verify these
  against the real Zimyo API docs** — ask Zimyo support or your account admin for:
  - API base URL and authentication method (API key header vs Bearer token vs OAuth)
  - The ticket list endpoint (path, filters, pagination, response shape)
  - The ticket reply/comment endpoint (path, request body fields)
- Field names in `.env.example` (`ZIMYO_FIELD_*`) assume common names like
  `id`, `status`, `reply_count` — confirm the real response JSON and update them.

## Setup

```bash
cd zimyo-agent
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# edit .env with your real Zimyo API base URL, key, and endpoint paths
```

Test a single run manually before scheduling anything:

```bash
python3 poller.py
```

Check the log output and `state/processed_tickets.json` to confirm it picked
up a test ticket and replied correctly before relying on it for real customers.

## Dashboard (web UI)

A small Flask API (`api.py`) and a Vite + React dashboard (`ui/`) show replies sent,
run history and the reply template, with a "Run now" button.

```bash
# terminal 1 - API on :8000 (DEMO_MODE=1 uses sample tickets, no Zimyo access needed)
DEMO_MODE=1 python3 api.py

# terminal 2 - UI on :5173
cd ui && npm install && npm run dev
```

Open http://localhost:5173/. Drop `DEMO_MODE=1` once `.env` has real Zimyo details.

## Going live

Once a manual run behaves correctly, this can be scheduled to run every hour
(e.g. via a cron job on your own server, or a scheduled Claude Routine).
Ask to have this wired up once `.env` is filled in and a test run succeeds.
