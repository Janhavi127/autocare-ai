
from app.database import SessionLocal
from app.models.service_slot import ServiceSlot


def check_service_slots(centre_id: int, service_date: str) -> str:
    """
    Find available service slots at a centre for a given date.
    Date format: YYYY-MM-DD.
    """

    db = SessionLocal()

    try:
        slots = db.query(ServiceSlot).filter(
            ServiceSlot.centre_id == centre_id,
            ServiceSlot.service_date == service_date,
            ServiceSlot.is_available.is_(True)
        ).order_by(ServiceSlot.start_time).all()

        if not slots:
            return (
                f"No available service slots found at centre "
                f"{centre_id} for {service_date}."
            )

        results = []

        for slot in slots:
            results.append(
                f"Slot ID: {slot.slot_id}\n"
                f"Date: {slot.service_date}\n"
                f"Start Time: {slot.start_time}\n"
                f"End Time: {slot.end_time}"
            )

        return "\n\n".join(results)

    finally:
        db.close()
