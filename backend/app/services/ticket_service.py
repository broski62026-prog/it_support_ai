from collections.abc import Sequence

from sqlalchemy.orm import Session

from app.models.message import Message
from app.models.ticket import Ticket


def create_ticket_preview(issue_description: str, max_length: int = 140) -> str:
    preview = " ".join(issue_description.split())
    if len(preview) <= max_length:
        return preview

    return f"{preview[: max_length - 3].rstrip()}..."


def find_unresolved_message_pair(
    messages: Sequence[Message],
    issue_description: str,
) -> tuple[Message, Message] | None:
    pending_query = None
    matching_pair = None

    for message in messages:
        if message.sender == "user":
            pending_query = (
                message if message.content == issue_description else None
            )
        elif message.sender == "assistant":
            if pending_query is not None:
                matching_pair = (pending_query, message)
            pending_query = None
        else:
            pending_query = None

    return matching_pair


def get_unresolved_ai_response(db: Session, ticket: Ticket) -> str | None:
    if ticket.created_at is None:
        return None

    messages = (
        db.query(Message)
        .filter(
            Message.conversation_id == ticket.conversation_id,
            Message.created_at <= ticket.created_at,
        )
        .order_by(Message.id.asc())
        .all()
    )
    matching_pair = find_unresolved_message_pair(
        messages,
        ticket.issue_description,
    )

    return matching_pair[1].content if matching_pair else None


def create_support_ticket(
    db,
    user_id: int,
    conversation_id: int,
    issue_description: str,
):
    ticket = Ticket(
        user_id=user_id,
        conversation_id=conversation_id,
        issue_description=issue_description,
        priority="medium",
        status="open",
    )

    db.add(ticket)
    db.commit()
    db.refresh(ticket)

    return ticket