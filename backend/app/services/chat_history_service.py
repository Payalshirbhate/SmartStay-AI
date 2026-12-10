from datetime import datetime, timezone

from fastapi import HTTPException
from fastapi.encoders import jsonable_encoder
from sqlalchemy.orm import Session

from app.models.chat_session import ChatSession
from app.models.chat_message import ChatMessage


def generate_chat_title(message: str) -> str:
    title = " ".join(message.split())

    if len(title) > 50:
        return title[:47] + "..."

    return title or "New Chat"


def get_or_create_session(
    db: Session,
    session_id: str,
    client_id: str,
    message: str
):
    session = db.get(ChatSession, session_id)

    if session:
        if session.client_id != client_id:
            raise HTTPException(
                status_code=404,
                detail="Chat session not found."
            )

        return session

    session = ChatSession(
        id=session_id,
        client_id=client_id,
        title=generate_chat_title(message)
    )

    db.add(session)
    db.flush()

    return session


def save_chat_exchange(
    db: Session,
    session_id: str,
    client_id: str,
    user_message: str,
    assistant_response: dict
):
    try:
        session = get_or_create_session(
            db,
            session_id,
            client_id,
            user_message
        )

        user_chat = ChatMessage(
            session_id=session.id,
            role="user",
            content=user_message,
            response_data=None
        )

        assistant_chat = ChatMessage(
            session_id=session.id,
            role="assistant",
            content=assistant_response["answer"],
            response_data=jsonable_encoder(
                assistant_response
            )
        )

        db.add_all([user_chat, assistant_chat])

        session.updated_at = datetime.now(timezone.utc)

        db.commit()

    except Exception:
        db.rollback()
        raise


def get_chat_sessions(db: Session, client_id: str):
    return (
        db.query(ChatSession)
        .filter(ChatSession.client_id == client_id)
        .order_by(ChatSession.updated_at.desc())
        .all()
    )


def get_chat_session(
    db: Session,
    session_id: str,
    client_id: str
):
    session = (
        db.query(ChatSession)
        .filter(
            ChatSession.id == session_id,
            ChatSession.client_id == client_id
        )
        .first()
    )

    if not session:
        raise HTTPException(
            status_code=404,
            detail="Chat session not found."
        )

    return session


def delete_chat_session(
    db: Session,
    session_id: str,
    client_id: str
):
    session = get_chat_session(
        db,
        session_id,
        client_id
    )

    try:
        db.delete(session)
        db.commit()

    except Exception:
        db.rollback()
        raise

    return {
        "message": "Chat deleted successfully.",
        "session_id": session_id
    }    