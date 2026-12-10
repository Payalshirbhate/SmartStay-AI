from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from openai import OpenAIError

from app.database import get_db
from app.models.chat_session import ChatSession

from app.schemas.chat import ChatRequest, ChatResponse

from app.services.chat_service import process_chat
from app.services.chat_history_service import save_chat_exchange


router = APIRouter(
    prefix="/api",
    tags=["Chat"]
)


@router.post("/chat", response_model=ChatResponse)
def chat(
    request: ChatRequest,
    db: Session = Depends(get_db)
):
    # Verify session ownership before processing
    existing_session = db.get(
        ChatSession,
        request.session_id
    )

    if (
        existing_session
        and existing_session.client_id != request.client_id
    ):
        raise HTTPException(
            status_code=404,
            detail="Chat session not found."
        )

    try:
        # Existing chatbot functionality
        result = process_chat(
            db,
            request.message,
            request.session_id
        )

        response = ChatResponse(**result)

    except OpenAIError:
        raise HTTPException(
            status_code=503,
            detail="Local AI model is unavailable."
        )

    except HTTPException as error:
        db.rollback()

        response = ChatResponse(
            answer=str(error.detail),
            intent="error"
        )

    # Save user message and assistant response
    save_chat_exchange(
        db=db,
        session_id=request.session_id,
        client_id=request.client_id,
        user_message=request.message,
        assistant_response=response.model_dump(
            mode="json"
        )
    )

    return response