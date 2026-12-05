
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import update
from sqlalchemy.exc import IntegrityError
from pydantic import BaseModel, Field

from app.database import get_db
from app.models.appointment import Appointment
from app.models.customer import Customer
from app.models.vehicle import Vehicle
from app.models.service_centre import ServiceCentre
from app.models.service_slot import ServiceSlot
from app.schemas.response import AppointmentResponse
from app.models.vehicle import Vehicle
from app.schemas.response import AppointmentWithDetailsResponse

router = APIRouter(prefix="/api/appointments", tags=["Appointments"])


class AppointmentCreateRequest(BaseModel):
    customer_id: int
    vehicle_id: int
    centre_id: int
    slot_id: int
    service_category: str = Field(..., min_length=2, max_length=100)
    issue_description: str = Field(..., min_length=5, max_length=500)


class AppointmentRescheduleRequest(BaseModel):
    new_slot_id: int


# 1. BOOK AN APPOINTMENT
@router.post("/", response_model=AppointmentResponse)
def create_appointment(
    request: AppointmentCreateRequest,
    db: Session = Depends(get_db)
):
    customer = db.query(Customer).filter(
        Customer.customer_id == request.customer_id
    ).first()

    vehicle = db.query(Vehicle).filter(
        Vehicle.vehicle_id == request.vehicle_id,
        Vehicle.customer_id == request.customer_id
    ).first()

    centre = db.query(ServiceCentre).filter(
        ServiceCentre.centre_id == request.centre_id
    ).first()

    slot = db.query(ServiceSlot).filter(
        ServiceSlot.slot_id == request.slot_id,
        ServiceSlot.centre_id == request.centre_id
    ).first()

    if not customer or not vehicle or not centre or not slot:
        raise HTTPException(
            status_code=404,
            detail="Customer, vehicle, centre or slot not found"
        )

    try:
        result = db.execute(
            update(ServiceSlot)
            .where(
                ServiceSlot.slot_id == request.slot_id,
                ServiceSlot.centre_id == request.centre_id,
                ServiceSlot.is_available.is_(True)
            )
            .values(is_available=False)
        )

        if result.rowcount != 1:
            db.rollback()
            raise HTTPException(
                status_code=409,
                detail="Selected service slot is unavailable"
            )

        appointment = Appointment(
            customer_id=request.customer_id,
            vehicle_id=request.vehicle_id,
            centre_id=request.centre_id,
            slot_id=request.slot_id,
            service_category=request.service_category.strip(),
            issue_description=request.issue_description.strip(),
            booking_status="confirmed"
        )

        db.add(appointment)
        db.commit()
        db.refresh(appointment)

        return appointment

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="This slot already has an active appointment"
        )

    except Exception:
        db.rollback()
        raise


# 2. RESCHEDULE AN APPOINTMENT
@router.put("/{appointment_id}/reschedule",
            response_model=AppointmentResponse)
def reschedule_appointment(
    appointment_id: int,
    request: AppointmentRescheduleRequest,
    db: Session = Depends(get_db)
):
    appointment = db.query(Appointment).filter(
        Appointment.appointment_id == appointment_id
    ).first()

    if not appointment:
        raise HTTPException(
            status_code=404,
            detail="Appointment not found"
        )

    if appointment.booking_status == "cancelled":
        raise HTTPException(
            status_code=400,
            detail="Cancelled appointments cannot be rescheduled"
        )

    old_slot_id = appointment.slot_id

    if request.new_slot_id == old_slot_id:
        return appointment

    new_slot = db.query(ServiceSlot).filter(
        ServiceSlot.slot_id == request.new_slot_id,
        ServiceSlot.centre_id == appointment.centre_id
    ).first()

    if not new_slot:
        raise HTTPException(
            status_code=404,
            detail="New service slot not found at this centre"
        )

    try:
        result = db.execute(
            update(ServiceSlot)
            .where(
                ServiceSlot.slot_id == request.new_slot_id,
                ServiceSlot.centre_id == appointment.centre_id,
                ServiceSlot.is_available.is_(True)
            )
            .values(is_available=False)
        )

        if result.rowcount != 1:
            db.rollback()
            raise HTTPException(
                status_code=409,
                detail="New service slot is unavailable"
            )

        db.execute(
            update(ServiceSlot)
            .where(ServiceSlot.slot_id == old_slot_id)
            .values(is_available=True)
        )

        appointment.slot_id = request.new_slot_id

        db.commit()
        db.refresh(appointment)

        return appointment

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Unable to reschedule to the selected slot"
        )

    except Exception:
        db.rollback()
        raise


# 3. CANCEL AN APPOINTMENT
@router.put("/{appointment_id}/cancel",
            response_model=AppointmentResponse)
def cancel_appointment(
    appointment_id: int,
    db: Session = Depends(get_db)
):
    appointment = db.query(Appointment).filter(
        Appointment.appointment_id == appointment_id
    ).first()

    if not appointment:
        raise HTTPException(
            status_code=404,
            detail="Appointment not found"
        )

    if appointment.booking_status == "cancelled":
        raise HTTPException(
            status_code=400,
            detail="Appointment is already cancelled"
        )

    try:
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
            raise HTTPException(
                status_code=409,
                detail="Appointment could not be cancelled"
            )

        db.execute(
            update(ServiceSlot)
            .where(ServiceSlot.slot_id == appointment.slot_id)
            .values(is_available=True)
        )

        db.commit()
        db.refresh(appointment)

        return appointment

    except Exception:
        db.rollback()
        raise


# 4. GET ALL APPOINTMENTS FOR A CUSTOMER
@router.get(
    "/customer/{customer_id}",
    response_model=list[AppointmentWithDetailsResponse]
)
def get_customer_appointments(
    customer_id: int,
    db: Session = Depends(get_db)
):
    results = db.query(
        Appointment,
        Vehicle.brand,
        Vehicle.model,
        Vehicle.registration_number
    ).join(
        Vehicle,
        Appointment.vehicle_id == Vehicle.vehicle_id
    ).filter(
        Appointment.customer_id == customer_id
    ).order_by(
        Appointment.created_at.desc()
    ).all()

    return [
        {
            **AppointmentResponse.model_validate(appointment).model_dump(),
            "vehicle_brand": brand,
            "vehicle_model": model,
            "registration_number": registration
        }
        for appointment, brand, model, registration in results
    ]


# 4. GET APPOINTMENT DETAILS
@router.get("/{appointment_id}", response_model=AppointmentWithDetailsResponse)
def get_appointment(
    appointment_id: int,
    db: Session = Depends(get_db)
):
    appointment = db.query(Appointment).filter(
        Appointment.appointment_id == appointment_id
    ).first()

    if not appointment:
        raise HTTPException(
            status_code=404,
            detail="Appointment not found"
        )

    return appointment
