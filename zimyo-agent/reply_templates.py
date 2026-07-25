DEFAULT_FIRST_REPLY_TEMPLATE = """Hi {customer_name},

Thanks for reaching out! We've received your ticket #{ticket_id} ("{subject}") \
and a member of our support team will follow up with you shortly.

If you have any additional details that could help us resolve this faster, \
feel free to reply to this ticket.

- Support Team
"""


def render_first_reply(ticket: dict, config) -> str:
    return DEFAULT_FIRST_REPLY_TEMPLATE.format(
        customer_name=ticket.get(config.field_customer_name) or "there",
        ticket_id=ticket.get(config.field_ticket_id),
        subject=ticket.get(config.field_subject) or "your request",
    )
