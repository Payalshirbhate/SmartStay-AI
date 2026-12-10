
from sqlalchemy.orm import Session
from app.models import Room, Reservation
from app.schemas.room import RoomSearch


def check_availability(db: Session, data: RoomSearch):

    booked_rooms = db.query(
        Reservation.room_id
    ).filter(
        Reservation.status == "confirmed",
        Reservation.check_in < data.check_out,
        Reservation.check_out > data.check_in
    )

    available_rooms = db.query(Room).filter(
        Room.room_type == data.room_type,
        Room.is_active.is_(True),
        Room.capacity >= data.guests,
        ~Room.id.in_(booked_rooms.statement)
    ).order_by(Room.price_per_night, Room.id).all()

    return {
        "room_type": data.room_type,
        "check_in": data.check_in,
        "check_out": data.check_out,
        "guests": data.guests,
        "available": len(available_rooms) > 0,
        "available_count": len(available_rooms),
        "rooms": [
            {
                "room_number": room.room_number,
                "room_type": room.room_type,
                "price_per_night": float(
                    room.price_per_night
                ),
                "capacity": room.capacity
            }
            for room in available_rooms
        ]
    }


def estimate_cost(db: Session, data: RoomSearch):

    availability = check_availability(db, data)

    if not availability["available"]:
        return {
            "available": False,
            "message": "No rooms available for selected dates."
        }

    room = availability["rooms"][0]

    nights = (data.check_out - data.check_in).days

    price = room["price_per_night"]

    total = round(price * nights, 2)

    return {
        "available": True,
        "room_type": data.room_type,
        "check_in": data.check_in,
        "check_out": data.check_out,
        "nights": nights,
        "guests": data.guests,
        "price_per_night": price,
        "estimated_total": total,
        "currency": "INR",
        "note": "Estimate excludes taxes and additional services."
    }
