
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.customer import Customer
from app.schemas.response import CustomerResponse
from app.schemas.requestvalidation import PhoneValidation

router = APIRouter(
    prefix="/api/customers",
    tags=["Customers"]
)


@router.post("/", response_model=CustomerResponse)
def create_customer(
    name: str,
    phone: str,
    preferred_language: str = "English",
    db: Session = Depends(get_db)
):
    phone_data = PhoneValidation(phone=phone)

    existing_customer = db.query(Customer).filter(
        Customer.phone == phone_data.phone
    ).first()

    if existing_customer:
        raise HTTPException(
            status_code=409,
            detail="Customer with this phone number already exists"
        )

    customer = Customer(
        name=name,
        phone=phone_data.phone,
        preferred_language=preferred_language
    )

    db.add(customer)
    db.commit()
    db.refresh(customer)

    return customer


@router.get("/{customer_id}", response_model=CustomerResponse)
def get_customer(
    customer_id: int,
    db: Session = Depends(get_db)
):
    customer = db.query(Customer).filter(
        Customer.customer_id == customer_id
    ).first()

    if not customer:
        raise HTTPException(
            status_code=404,
            detail="Customer not found"
        )

    return customer
