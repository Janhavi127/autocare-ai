from pydantic import BaseModel, ConfigDict, Field


class ServiceSlotCreate(BaseModel):
    centre_id: int
    service_date: str
    start_time: str
    end_time: str
    is_available: bool = True


class ServiceSlotResponse(BaseModel):
    slot_id: int
    centre_id: int
    service_date: str
    start_time: str
    end_time: str
    is_available: bool

    model_config = ConfigDict(from_attributes=True)