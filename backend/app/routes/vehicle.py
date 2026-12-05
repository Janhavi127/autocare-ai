
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field

from app.database import get_db
from app.models.vehicle import Vehicle
from app.models.customer import Customer
from app.schemas.response import VehicleResponse
from app.schemas.requestvalidation import RegistrationValidation

router = APIRouter(
    prefix="/api/vehicles",
    tags=["Vehicles"]
)


class VehicleCreateRequest(BaseModel):
    customer_id: int
    vehicle_type: str = Field(..., min_length=2, max_length=20)
    brand: str = Field(..., min_length=2, max_length=50)
    model: str = Field(..., min_length=1, max_length=100)
    registration_number: str = Field(..., min_length=5, max_length=20)


@router.post("/", response_model=VehicleResponse)
def create_vehicle(
    request: VehicleCreateRequest,
    db: Session = Depends(get_db)
):
    customer = db.query(Customer).filter(
        Customer.customer_id == request.customer_id
    ).first()

    if not customer:
        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    registration = RegistrationValidation(
        registration_number=request.registration_number
    )

    existing_vehicle = db.query(Vehicle).filter(
        Vehicle.registration_number == registration.registration_number
    ).first()

    if existing_vehicle:
        raise HTTPException(
            status_code=409,
            detail="Vehicle is already registered"
        )

    vehicle = Vehicle(
        customer_id=request.customer_id,
        vehicle_type=request.vehicle_type.strip(),
        brand=request.brand.strip(),
        model=request.model.strip(),
        registration_number=registration.registration_number
    )

    db.add(vehicle)
    db.commit()
    db.refresh(vehicle)

    return vehicle


@router.get("/{vehicle_id}", response_model=VehicleResponse)
def get_vehicle(
    vehicle_id: int,
    db: Session = Depends(get_db)
):
    vehicle = db.query(Vehicle).filter(
        Vehicle.vehicle_id == vehicle_id
    ).first()

    if not vehicle:
        raise HTTPException(
            status_code=404,
            detail="Vehicle not found"
        )

    return vehicle


@router.get("/customer/{customer_id}")
def get_customer_vehicles(
    customer_id: int,
    db: Session = Depends(get_db)
):
    vehicles = db.query(Vehicle).filter(
        Vehicle.customer_id == customer_id
    ).all()

    return vehicles
