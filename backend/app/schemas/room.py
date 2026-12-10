
from datetime import date
from pydantic import BaseModel, Field, model_validator
from typing import Literal


class RoomSearch(BaseModel):

    room_type: Literal[
        "Standard",
        "Deluxe",
        "Executive Suite"
    ]

    check_in: date
    check_out: date

    guests: int = Field(default=1, ge=1, le=4)

    @model_validator(mode="after")
    def validate_dates(self):

        if self.check_in < date.today():
            raise ValueError(
                "Check-in cannot be in the past."
            )

        if self.check_out <= self.check_in:
            raise ValueError(
                "Checkout must be after check-in."
            )

        return self
