from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.chat_message import ChatMessage

from app.schemas.chat_history import (
    ChatSessionResponse,
    ChatSessionDetailResponse,
    ChatMessageResponse
)

from app.services.chat_history_service import (
    get_chat_sessions,
    get_chat_session,
    delete_chat_session
)

from app.services.chat_service import pending_requests


router = APIRouter(
    prefix="/api/chats",
    tags=["Chat History"]
)


@router.get(
    "",
    response_model=list[ChatSessionResponse]
)
def list_chats(
    client_id: str = Query(
        min_length=1,
        max_length=100
    ),
    db: Session = Depends(get_db)
):
    return get_chat_sessions(db, client_id)


@router.get(
    "/{session_id}",
    response_model=ChatSessionDetailResponse
)
def get_chat(
    session_id: str,
    client_id: str = Query(
        min_length=1,
        max_length=100
    ),
    db: Session = Depends(get_db)
):
    session = get_chat_session(
        db,
        session_id,
        client_id
    )

    messages = (
        db.query(ChatMessage)
        .filter(ChatMessage.session_id == session.id)
        .order_by(ChatMessage.id.asc())
        .all()
    )

    return ChatSessionDetailResponse(
        id=session.id,
        title=session.title,
        created_at=session.created_at,
        updated_at=session.updated_at,
        messages=[
            ChatMessageResponse.model_validate(message)
            for message in messages
        ]
    )


@router.delete("/{session_id}")
def delete_chat(
    session_id: str,
    client_id: str = Query(
        min_length=1,
        max_length=100
    ),
    db: Session = Depends(get_db)
):
    result = delete_chat_session(
        db,
        session_id,
        client_id
    )

    pending_requests.pop(session_id, None)

    return result