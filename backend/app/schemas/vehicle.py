from pydantic import BaseModel, ConfigDict, Field


class VehicleCreate(BaseModel):
    customer_id: int
    vehicle_type: str = Field(..., pattern="^(car|bike)$")
    brand: str = Field(..., min_length=2, max_length=50)
    model: str = Field(..., min_length=1, max_length=100)
    registration_number: str = Field(..., min_length=5, max_length=20)


class VehicleResponse(BaseModel):
    vehicle_id: int
    customer_id: int
    vehicle_type: str
    brand: str
    model: str
    registration_number: str

    model_config = ConfigDict(from_attributes=True)