
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_
from pydantic import BaseModel, Field

from app.database import get_db
from app.models.service_centre import ServiceCentre
from app.schemas.response import ServiceCentreResponse

router = APIRouter(
    prefix="/api/service-centres",
    tags=["Service Centres"]
)


class ServiceCentreCreateRequest(BaseModel):
    centre_name: str = Field(..., min_length=2, max_length=150)
    location: str = Field(..., min_length=2, max_length=200)
    phone_number: str = Field(..., min_length=10, max_length=15)


@router.post("/", response_model=ServiceCentreResponse)
def create_service_centre(
    request: ServiceCentreCreateRequest,
    db: Session = Depends(get_db)
):
    centre = ServiceCentre(
        centre_name=request.centre_name.strip(),
        location=request.location.strip(),
        phone=request.phone_number.strip()
    )

    db.add(centre)
    db.commit()
    db.refresh(centre)

    return centre


@router.get("/", response_model=list[ServiceCentreResponse])
def get_service_centres(
    db: Session = Depends(get_db)
):
    return db.query(ServiceCentre).all()


@router.get("/search", response_model=list[ServiceCentreResponse])
def search_service_centres(
    q: str = Query(..., min_length=2),
    db: Session = Depends(get_db)
):
    search_term = f"%{q.strip()}%"

    centres = db.query(ServiceCentre).filter(
        or_(
            ServiceCentre.centre_name.ilike(search_term),
            ServiceCentre.location.ilike(search_term)
        )
    ).all()

    return centres


@router.get("/{centre_id}", response_model=ServiceCentreResponse)
def get_service_centre(
    centre_id: int,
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

    return centre
