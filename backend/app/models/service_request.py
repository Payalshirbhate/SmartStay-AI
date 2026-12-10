
from sqlalchemy import (
    Column, Integer, String,
    Text, DateTime, func
)
from app.database import Base


class ServiceRequest(Base):

    __tablename__ = "service_requests"

    id = Column(Integer, primary_key=True, index=True)

    tracking_id = Column(
        String(30),
        unique=True,
        nullable=False,
        index=True
    )

    room_number = Column(String(10), nullable=False)

    service_type = Column(String(50), nullable=False)

    description = Column(Text, nullable=False)

    status = Column(
        String(20),
        default="pending",
        nullable=False
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )
