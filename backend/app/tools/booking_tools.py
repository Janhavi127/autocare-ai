
from sqlalchemy import update
from sqlalchemy.exc import IntegrityError

from app.database import SessionLocal
from app.models.customer import Customer
from app.models.vehicle import Vehicle
from app.models.service_centre import ServiceCentre
from app.models.service_slot import ServiceSlot
from app.models.appointment import Appointment


def book_vehicle_service(
    customer_id: int,
    vehicle_id: int,
    centre_id: int,
    slot_id: int,
    service_category: str,
    issue_description: str
) -> str:
    """
    Book a vehicle service appointment after validating customer,
    vehicle ownership, service centre and slot availability.
    """

    db = SessionLocal()

    try:
        customer = db.query(Customer).filter(
            Customer.customer_id == customer_id
        ).first()

        if not customer:
            return "Booking failed: Customer not found."

        vehicle = db.query(Vehicle).filter(
            Vehicle.vehicle_id == vehicle_id,
            Vehicle.customer_id == customer_id
        ).first()

        if not vehicle:
            return "Booking failed: Vehicle not found for this customer."

        centre = db.query(ServiceCentre).filter(
            ServiceCentre.centre_id == centre_id
        ).first()

        if not centre:
            return "Booking failed: Service centre not found."

        slot = db.query(ServiceSlot).filter(
            ServiceSlot.slot_id == slot_id,
            ServiceSlot.centre_id == centre_id
        ).first()

        if not slot:
            return "Booking failed: Service slot not found."

        if not service_category.strip():
            return "Booking failed: Service category is required."

        if not issue_description.strip():
            return "Booking failed: Issue description is required."

        result = db.execute(
            update(ServiceSlot)
            .where(
                ServiceSlot.slot_id == slot_id,
                ServiceSlot.centre_id == centre_id,
                ServiceSlot.is_available.is_(True)
            )
            .values(is_available=False)
        )

        if result.rowcount != 1:
            db.rollback()
            return "Booking failed: This service slot is no longer available."

        appointment = Appointment(
            customer_id=customer_id,
            vehicle_id=vehicle_id,
            centre_id=centre_id,
            slot_id=slot_id,
            service_category=service_category.strip(),
            issue_description=issue_description.strip()[:500],
            booking_status="confirmed"
        )

        db.add(appointment)
        db.commit()
        db.refresh(appointment)

        return (
            "Service booked successfully!\n"
            f"Appointment ID: {appointment.appointment_id}\n"
            f"Customer ID: {customer_id}\n"
            f"Vehicle: {vehicle.brand} {vehicle.model}\n"
            f"Service Centre: {centre.centre_name}\n"
            f"Date: {slot.service_date}\n"
            f"Time: {slot.start_time} - {slot.end_time}\n"
            f"Service: {appointment.service_category}\n"
            f"Status: {appointment.booking_status}"
        )

    except IntegrityError:
        db.rollback()
        return "Booking failed: This slot already has an active appointment."

    except Exception:
        db.rollback()
        return "Booking failed due to an unexpected database error."

    finally:
        db.close()
