
from datetime import date, time, datetime
from pydantic import BaseModel, ConfigDict
from typing import Optional
from pydantic import Field


class CustomerResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    customer_id: int
    name: str
    phone: str
    preferred_language: Optional[str] = None


class VehicleResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    vehicle_id: int
    customer_id: int
    vehicle_type: str
    brand: str
    model: str
    registration_number: str


class ServiceCentreResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    centre_id: int
    centre_name: str
    location: str
    phone_number: str = Field(validation_alias="phone")


class ServiceSlotResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    slot_id: int
    centre_id: int
    service_date: date
    start_time: time
    end_time: time
    is_available: bool


class AppointmentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    appointment_id: int
    customer_id: int
    vehicle_id: int
    centre_id: int
    slot_id: int
    service_category: str
    issue_description: str
    booking_status: str
    created_at: datetime

class AppointmentWithDetailsResponse(AppointmentResponse):
    vehicle_brand: str
    vehicle_model: str
    registration_number: str