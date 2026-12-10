from sqlalchemy.orm import Session
from app.models.chat_message import ChatMessage


def get_recent_messages(
    db: Session,
    session_id: str,
    limit: int = 6
):
    messages = (
        db.query(ChatMessage)
        .filter(
            ChatMessage.session_id == session_id
        )
        .order_by(ChatMessage.id.desc())
        .limit(limit)
        .all()
    )

    messages.reverse()

    return [
        {
            "role": message.role,
            "content": message.content
        }
        for message in messages
    ]


def format_chat_history(messages: list) -> str:

    if not messages:
        return "No previous conversation."

    history = []

    for message in messages:

        role = (
            "Guest"
            if message["role"] == "user"
            else "Assistant"
        )

        history.append(
            f"{role}: {message['content'][:1000]}"
        )

    return "\n".join(history)