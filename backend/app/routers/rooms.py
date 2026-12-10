
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import date
from pydantic import ValidationError

from app.database import get_db
from app.schemas.room import RoomSearch

from app.services.room_service import (
    check_availability,
    estimate_cost
)


router = APIRouter(
    prefix="/api/rooms",
    tags=["Rooms"]
)


@router.get("/availability")
def get_availability(
    room_type: str,
    check_in: date,
    check_out: date,
    guests: int = 1,
    db: Session = Depends(get_db)
):

    try:
        data = RoomSearch(
            room_type=room_type,
            check_in=check_in,
            check_out=check_out,
            guests=guests
        )

    except ValidationError as e:
        raise HTTPException(
            status_code=422,
            detail=e.errors(include_context=False)
        )

    return check_availability(db, data)


@router.post("/estimate")
def get_estimate(
    data: RoomSearch,
    db: Session = Depends(get_db)
):

    return estimate_cost(db, data)
