
from sqlalchemy import update
from sqlalchemy.exc import IntegrityError

from app.database import SessionLocal
from app.models.appointment import Appointment
from app.models.service_slot import ServiceSlot


def reschedule_booking(
    appointment_id: int,
    new_slot_id: int
) -> str:
    """Reschedule an existing appointment to an available slot."""

    db = SessionLocal()

    try:
        appointment = db.query(Appointment).filter(
            Appointment.appointment_id == appointment_id
        ).first()

        if not appointment:
            return "Rescheduling failed: Appointment not found."

        if appointment.booking_status == "cancelled":
            return "Rescheduling failed: Appointment is already cancelled."

        old_slot_id = appointment.slot_id

        if new_slot_id == old_slot_id:
            return "This appointment is already booked in the selected slot."

        new_slot = db.query(ServiceSlot).filter(
            ServiceSlot.slot_id == new_slot_id,
            ServiceSlot.centre_id == appointment.centre_id
        ).first()

        if not new_slot:
            return "Rescheduling failed: New slot not found at this centre."

        result = db.execute(
            update(ServiceSlot)
            .where(
                ServiceSlot.slot_id == new_slot_id,
                ServiceSlot.centre_id == appointment.centre_id,
                ServiceSlot.is_available.is_(True)
            )
            .values(is_available=False)
        )

        if result.rowcount != 1:
            db.rollback()
            return "Rescheduling failed: New slot is unavailable."

        db.execute(
            update(ServiceSlot)
            .where(ServiceSlot.slot_id == old_slot_id)
            .values(is_available=True)
        )

        appointment.slot_id = new_slot_id

        db.commit()
        db.refresh(appointment)

        return (
            "Appointment rescheduled successfully!\n"
            f"Appointment ID: {appointment.appointment_id}\n"
            f"New Slot ID: {appointment.slot_id}\n"
            f"Status: {appointment.booking_status}"
        )

    except IntegrityError:
        db.rollback()
        return "Rescheduling failed: Selected slot already has an active booking."

    except Exception:
        db.rollback()
        return "Rescheduling failed due to a database error."

    finally:
        db.close()


def cancel_booking(appointment_id: int) -> str:
    """Cancel an appointment and release its service slot."""

    db = SessionLocal()

    try:
        appointment = db.query(Appointment).filter(
            Appointment.appointment_id == appointment_id
        ).first()

        if not appointment:
            return "Cancellation failed: Appointment not found."

        if appointment.booking_status == "cancelled":
            return "This appointment is already cancelled."

        result = db.execute(
            update(Appointment)
            .where(
                Appointment.appointment_id == appointment_id,
                Appointment.booking_status != "cancelled"
            )
            .values(booking_status="cancelled")
        )

        if result.rowcount != 1:
            db.rollback()
            return "Cancellation failed: Appointment could not be cancelled."

        db.execute(
            update(ServiceSlot)
            .where(ServiceSlot.slot_id == appointment.slot_id)
            .values(is_available=True)
        )

        db.commit()

        return (
            "Appointment cancelled successfully!\n"
            f"Appointment ID: {appointment_id}\n"
            "The service slot is now available again."
        )

    except Exception:
        db.rollback()
        return "Cancellation failed due to a database error."

    finally:
        db.close()
