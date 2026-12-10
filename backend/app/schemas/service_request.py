
from pydantic import BaseModel, Field, ConfigDict
from typing import Literal
from datetime import datetime


class ServiceRequestCreate(BaseModel):

    room_number: str = Field(
        min_length=1,
        max_length=10
    )

    service_type: Literal[
        "Housekeeping",
        "Laundry",
        "Maintenance",
        "Room Service",
        "Airport Transfer",
        "Other"
    ]

    description: str = Field(
        min_length=3,
        max_length=500
    )

    confirmed: bool = False


class ServiceRequestResponse(BaseModel):

    tracking_id: str
    room_number: str
    service_type: str
    description: str
    status: str
    created_at: datetime

    model_config = ConfigDict(
        from_attributes=True
    )
