
from sqlalchemy import Column, Integer, String, Numeric, Boolean
from app.database import Base


class Room(Base):

    __tablename__ = "rooms"

    id = Column(Integer, primary_key=True, index=True)

    room_number = Column(
        String(10), unique=True, nullable=False
    )

    room_type = Column(String(50), nullable=False)

    price_per_night = Column(
        Numeric(10, 2), nullable=False
    )

    capacity = Column(Integer, nullable=False)

    is_active = Column(
        Boolean, default=True, nullable=False
    )
