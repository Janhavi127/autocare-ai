
from datetime import date

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.service_slot import ServiceSlot
from app.models.service_centre import ServiceCentre
from app.schemas.response import ServiceSlotResponse

router = APIRouter(
    prefix="/api/service-slots",
    tags=["Service Slots"]
)


@router.get(
    "/availability",
    response_model=list[ServiceSlotResponse]
)
def check_service_slot_availability(
    centre_id: int,
    service_date: date,
    db: Session = Depends(get_db)
):
    centre = db.query(ServiceCentre).filter(
        ServiceCentre.centre_id == centre_id
    ).first()

    if not centre:
        raise HTTPException(
            status_code=404,
            detail="Service centre not found"
        )

    available_slots = db.query(ServiceSlot).filter(
        ServiceSlot.centre_id == centre_id,
        ServiceSlot.service_date == service_date,
        ServiceSlot.is_available == True
    ).order_by(
        ServiceSlot.start_time
    ).all()

    return available_slots
