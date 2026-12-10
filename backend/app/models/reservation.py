
from sqlalchemy import (
    Column, Integer, String, Date,
    ForeignKey, CheckConstraint
)
from app.database import Base


class Reservation(Base):

    __tablename__ = "reservations"

    id = Column(Integer, primary_key=True, index=True)

    room_id = Column(
        Integer,
        ForeignKey("rooms.id"),
        nullable=False
    )

    check_in = Column(Date, nullable=False)

    check_out = Column(Date, nullable=False)

    status = Column(
        String(20),
        default="confirmed",
        nullable=False
    )

    __table_args__ = (
        CheckConstraint(
            "check_out > check_in",
            name="valid_reservation_dates"
        ),
    )
