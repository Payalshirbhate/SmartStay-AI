
from datetime import date, timedelta
from app.database import SessionLocal
from app.models import Room, Reservation


def seed_data():

    db = SessionLocal()

    try:

        rooms = [
            ("101", "Standard", 2000, 2),
            ("102", "Standard", 2000, 2),
            ("201", "Deluxe", 3500, 3),
            ("202", "Deluxe", 3500, 3),
            ("301", "Executive Suite", 5500, 4),
            ("302", "Executive Suite", 5500, 4)
        ]

        for number, room_type, price, capacity in rooms:

            existing = db.query(Room).filter_by(
                room_number=number
            ).first()

            if not existing:

                room = Room(
                    room_number=number,
                    room_type=room_type,
                    price_per_night=price,
                    capacity=capacity,
                    is_active=True
                )

                db.add(room)

        db.flush()

        room = db.query(Room).filter_by(
            room_number="101"
        ).first()

        check_in = date.today()
        check_out = check_in + timedelta(days=3)

        existing_reservation = db.query(
            Reservation
        ).filter_by(
            room_id=room.id,
            check_in=check_in,
            check_out=check_out
        ).first()

        if not existing_reservation:

            reservation = Reservation(
                room_id=room.id,
                check_in=check_in,
                check_out=check_out,
                status="confirmed"
            )

            db.add(reservation)

        db.commit()

        print("Sample data inserted successfully!")
        print("Total rooms:", db.query(Room).count())
        print(
            "Total reservations:",
            db.query(Reservation).count()
        )

    except Exception:

        db.rollback()
        raise

    finally:

        db.close()


if __name__ == "__main__":
    seed_data()
