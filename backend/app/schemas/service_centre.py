from pydantic import BaseModel, ConfigDict, Field


class ServiceCentreCreate(BaseModel):
    centre_name: str = Field(..., min_length=2, max_length=150)
    location: str = Field(..., min_length=2, max_length=200)
    phone: str = Field(..., min_length=10, max_length=15)


class ServiceCentreResponse(BaseModel):
    centre_id: int
    centre_name: str
    location: str
    phone: str

    model_config = ConfigDict(from_attributes=True)