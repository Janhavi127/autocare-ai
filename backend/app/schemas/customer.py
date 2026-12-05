from pydantic import BaseModel, ConfigDict, Field


class CustomerCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    phone: str = Field(..., min_length=10, max_length=15)
    preferred_language: str = "English"


class CustomerResponse(BaseModel):
    customer_id: int
    name: str
    phone: str
    preferred_language: str

    model_config = ConfigDict(from_attributes=True)