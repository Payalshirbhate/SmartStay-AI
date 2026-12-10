
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db

from app.schemas.service_request import (
    ServiceRequestCreate,
    ServiceRequestResponse
)

from app.services.guest_service import (
    create_service_request,
    track_service_request
)


router = APIRouter(
    prefix="/api/service-requests",
    tags=["Service Requests"]
)


@router.post(
    "",
    response_model=ServiceRequestResponse,
    status_code=201
)
def create_request(
    data: ServiceRequestCreate,
    db: Session = Depends(get_db)
):

    return create_service_request(db, data)


@router.get(
    "/{tracking_id}",
    response_model=ServiceRequestResponse
)
def track_request(
    tracking_id: str,
    db: Session = Depends(get_db)
):

    return track_service_request(
        db,
        tracking_id
    )
