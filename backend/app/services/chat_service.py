from app.services.memory_service import (
    get_recent_messages,
    format_chat_history
)
from sqlalchemy.orm import Session
from fastapi import HTTPException
from pydantic import ValidationError
from fastapi.encoders import jsonable_encoder

from app.services.intent_service import detect_intent
from app.rag.rag_service import generate_rag_response

from app.schemas.room import RoomSearch
from app.schemas.service_request import ServiceRequestCreate

from app.services.room_service import (
    check_availability,
    estimate_cost
)

from app.services.guest_service import (
    create_service_request,
    track_service_request
)


# Temporary session memory for the prototype
pending_requests = {}


def process_chat(
    db: Session,
    message: str,
    session_id: str
):

    normalized = message.strip().lower()

        # Handle greetings without calling the LLM

    if normalized.rstrip("!.?") in [
        "hi",
        "hello",
        "hey",
        "good morning",
        "good afternoon",
        "good evening"
    ]:

        pending_requests.pop(session_id, None)

        return {
            "answer": (
                "Hello! Welcome to SmartStay Hotel. "
                "I can help you with room availability, "
                "stay cost estimates, hotel facilities "
                "and guest services. "
                "How may I assist you today?"
            ),
            "intent": "greeting"
        }

    # 1. Handle explicit confirmation

    if normalized in [
        "yes", "confirm", "yes confirm", "yes, confirm"
    ]:

        pending = pending_requests.get(session_id)

        if not pending:
            return {
                "answer": "There is no pending request to confirm.",
                "intent": "service_request"
            }

        data = ServiceRequestCreate(
            **pending,
            confirmed=True
        )

        request = create_service_request(db, data)

        pending_requests.pop(session_id, None)

        return {
            "answer": (
                "Your service request has been created. "
                f"Tracking ID: {request.tracking_id}. "
                f"Status: {request.status}."
            ),
            "intent": "service_request",
            "data": {
                "tracking_id": request.tracking_id,
                "status": request.status,
                "room_number": request.room_number
            }
        }

    # 2. Handle cancellation

    if normalized in ["no", "cancel", "cancel request"]:

        if session_id in pending_requests:

            pending_requests.pop(session_id)

            return {
                "answer": "Your pending request was cancelled.",
                "intent": "service_request"
            }

    # Any other message invalidates an old confirmation
    pending_requests.pop(session_id, None)

    # 3. Detect the guest's intention

        # 3. Retrieve conversation memory

    recent_messages = get_recent_messages(
        db,
        session_id,
        limit=6
    )

    history = format_chat_history(
        recent_messages
    )

    print("\nConversation History:")
    print(history)

    # Detect intent using conversation context

    intent = detect_intent(
        message,
        history=history
    )

    if intent is None:
        return {
            "answer": (
                "I could not understand your request. "
                "Please rephrase your question."
            ),
            "intent": "unknown"
        }

    print("Detected intent:", intent.intent)

    # 4. Hotel information - RAG

    if intent.intent == "hotel_information":

        question = (
            intent.standalone_question
            or message
        )

        print("RAG search question:", question)

        result = generate_rag_response(
            question
        )

        return {
            **result,
            "intent": "hotel_information"
        }

    # 5. Room availability and cost estimation

    if intent.intent in [
        "room_availability",
        "cost_estimation"
    ]:

        if not all([
            intent.room_type,
            intent.check_in,
            intent.check_out
        ]):

            return {
                "answer": (
                    "Please provide the room type, "
                    "check-in date, checkout date "
                    "and number of guests."
                ),
                "intent": intent.intent
            }

        try:

            data = RoomSearch(
                room_type=intent.room_type,
                check_in=intent.check_in,
                check_out=intent.check_out,
                guests=(
                    intent.guests
                    if intent.guests is not None
                    else 1
                )
            )

        except ValidationError:

            return {
                "answer": (
                    "Please check the room type, "
                    "dates and guest count."
                ),
                "intent": intent.intent
            }

        if intent.intent == "room_availability":

            result = check_availability(db, data)

            if result["available"]:

                answer = (
                    f"{result['available_count']} "
                    f"{data.room_type} room(s) are available "
                    f"from {data.check_in} to {data.check_out} "
                    f"for {data.guests} guest(s)."
                )

            else:

                answer = (
                    "No matching rooms are available "
                    "for the selected dates."
                )

        else:

            result = estimate_cost(db, data)

            if result["available"]:

                answer = (
                    f"The estimated cost for a "
                    f"{data.room_type} room for "
                    f"{result['nights']} nights is "
                    f"INR {result['estimated_total']:,.2f}. "
                    "Taxes and additional services are excluded."
                )

            else:

                answer = (
                    "No rooms are available "
                    "for the selected dates."
                )

        return {
            "answer": answer,
            "intent": intent.intent,
            "data": jsonable_encoder(result)
        }

    # 6. Prepare a service request

    if intent.intent == "service_request":

        if not all([
            intent.room_number,
            intent.service_type,
            intent.description
        ]):

            return {
                "answer": (
                    "Please provide your room number "
                    "and the service you require "
                    "in the same message."
                ),
                "intent": "service_request"
            }

        try:

            data = ServiceRequestCreate(
                room_number=intent.room_number,
                service_type=intent.service_type,
                description=intent.description,
                confirmed=False
            )

        except ValidationError:

            return {
                "answer": "Please provide valid service details.",
                "intent": "service_request"
            }

        pending_requests[session_id] = data.model_dump(
            exclude={"confirmed"}
        )

        return {
            "answer": (
                f"Room: {data.room_number}. "
                f"Service: {data.service_type}. "
                f"Request: {data.description}. "
                "Please type Confirm to create this request "
                "or Cancel to discard it."
            ),
            "intent": "service_request",
            "requires_confirmation": True
        }

    # 7. Track a service request

    if intent.intent == "track_request":

        if not intent.tracking_id:

            return {
                "answer": "Please provide your tracking ID.",
                "intent": "track_request"
            }

        request = track_service_request(
            db,
            intent.tracking_id
        )

        return {
            "answer": (
                f"Your request {request.tracking_id} "
                f"is currently {request.status}. "
                f"Service: {request.service_type}."
            ),
            "intent": "track_request",
            "data": {
                "tracking_id": request.tracking_id,
                "status": request.status
            }
        }

    return {
        "answer": "Please rephrase your hotel-related question.",
        "intent": "unknown"
    }
