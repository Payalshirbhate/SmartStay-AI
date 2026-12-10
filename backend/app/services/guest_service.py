
from uuid import uuid4

from sqlalchemy.orm import Session
from fastapi import HTTPException

from app.models import Room, ServiceRequest
from app.schemas.service_request import ServiceRequestCreate


def create_service_request(
    db: Session,
    data: ServiceRequestCreate
):

    if not data.confirmed:
        raise HTTPException(
            status_code=400,
            detail="Please confirm the service request."
        )

    room = db.query(Room).filter(
        Room.room_number == data.room_number,
        Room.is_active.is_(True)
    ).first()

    if not room:
        raise HTTPException(
            status_code=404,
            detail="Room not found."
        )

    tracking_id = (
        f"SR-{uuid4().hex[:12].upper()}"
    )

    request = ServiceRequest(
        tracking_id=tracking_id,
        room_number=data.room_number,
        service_type=data.service_type,
        description=data.description,
        status="pending"
    )

    try:

        db.add(request)
        db.commit()
        db.refresh(request)

    except Exception:

        db.rollback()
        raise

    return request


def track_service_request(
    db: Session,
    tracking_id: str
):

    request = db.query(ServiceRequest).filter(
        ServiceRequest.tracking_id ==
        tracking_id.strip().upper()
    ).first()

    if not request:
        raise HTTPException(
            status_code=404,
            detail="Service request not found."
        )

    return request
