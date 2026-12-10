from datetime import date
from typing import Literal

from pydantic import BaseModel


class IntentResult(BaseModel):

    intent: Literal[
        "greeting",
        "hotel_information",
        "room_availability",
        "cost_estimation",
        "service_request",
        "track_request",
        "unknown"
    ]

    room_type: str | None = None

    check_in: date | None = None

    check_out: date | None = None

    guests: int | None = None

    room_count: int | None = None

    room_number: str | None = None

    service_type: str | None = None

    description: str | None = None

    tracking_id: str | None = None

    standalone_question: str | None = None