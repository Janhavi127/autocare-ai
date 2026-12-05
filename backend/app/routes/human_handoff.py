
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

from app.database import get_db
from app.models.human_handoff import HumanHandoff
from app.models.customer import Customer
from app.models.appointment import Appointment


router = APIRouter(
    prefix="/api/human-handoff",
    tags=["Human Handoff"]
)


class HumanHandoffRequest(BaseModel):
    customer_id: Optional[int] = None
    appointment_id: Optional[int] = None

    issue_summary: str = Field(
        ...,
        min_length=5,
        max_length=1000
    )

    preferred_language: str = Field(
        default="English",
        min_length=2,
        max_length=30
    )


class HumanHandoffResponse(BaseModel):
    handoff_id: int
    customer_id: Optional[int]
    appointment_id: Optional[int]
    issue_summary: str
    preferred_language: str
    status: str
    created_at: datetime

    model_config = {"from_attributes": True}


# CREATE HUMAN SUPPORT REQUEST
@router.post(
    "/",
    response_model=HumanHandoffResponse
)
def create_human_handoff(
    request: HumanHandoffRequest,
    db: Session = Depends(get_db)
):
    if request.customer_id is not None:
        customer = db.query(Customer).filter(
            Customer.customer_id == request.customer_id
        ).first()

        if not customer:
            raise HTTPException(
                status_code=404,
                detail="Customer not found"
            )

    if request.appointment_id is not None:
        appointment = db.query(Appointment).filter(
            Appointment.appointment_id == request.appointment_id
        ).first()

        if not appointment:
            raise HTTPException(
                status_code=404,
                detail="Appointment not found"
            )

    handoff = HumanHandoff(
        customer_id=request.customer_id,
        appointment_id=request.appointment_id,
        issue_summary=request.issue_summary.strip(),
        preferred_language=request.preferred_language.strip(),
        status="pending"
    )

    db.add(handoff)
    db.commit()
    db.refresh(handoff)

    return handoff


# GET HUMAN SUPPORT REQUEST
@router.get(
    "/{handoff_id}",
    response_model=HumanHandoffResponse
)
def get_human_handoff(
    handoff_id: int,
    db: Session = Depends(get_db)
):
    handoff = db.query(HumanHandoff).filter(
        HumanHandoff.handoff_id == handoff_id
    ).first()

    if not handoff:
        raise HTTPException(
            status_code=404,
            detail="Human handoff request not found"
        )

    return handoff
