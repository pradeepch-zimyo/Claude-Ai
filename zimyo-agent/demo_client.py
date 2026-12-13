from datetime import datetime, timedelta, timezone


class DemoClient:
    """Stand-in for ZimyoClient used when DEMO_MODE=1. Serves sample tickets
    and swallows replies so the agent and UI can be exercised without Zimyo access."""

    def __init__(self, config):
        self.config = config

    def list_tickets(self, since_iso: str) -> list:
        c = self.config
        now = datetime.now(timezone.utc)

        def ticket(i, subject, customer, status, replies, minutes_ago):
            return {
                c.field_ticket_id: 1000 + i,
                c.field_subject: subject,
                c.field_customer_name: customer,
                c.field_status: status,
                c.field_reply_count: replies,
                c.field_created_at: (now - timedelta(minutes=minutes_ago)).isoformat(),
            }

        return [
            ticket(1, "Cannot log in to payroll portal", "Aarav Sharma", "new", 0, 5),
            ticket(2, "Leave balance shows incorrect days", "Priya Nair", "open", 0, 22),
            ticket(3, "Request for salary slip of March", "Rohan Gupta", "new", 0, 41),
            ticket(4, "Attendance regularisation not approved", "Sneha Iyer", "open", 2, 95),
            ticket(5, "Reimbursement query", "Vikram Singh", "closed", 3, 180),
        ]

    def reply_to_ticket(self, ticket_id, message: str) -> None:
        return None
