from sqlalchemy import (
    Column, Integer, String, Boolean,
    ForeignKey, UniqueConstraint
)
from app.database import Base


class ServiceSlot(Base):
    __tablename__ = "service_slots"

    __table_args__ = (
        UniqueConstraint(
            "centre_id",
            "service_date",
            "start_time",
            name="uq_centre_service_slot"
        ),
    )

    slot_id = Column(Integer, primary_key=True, index=True)

    centre_id = Column(
        Integer,
        ForeignKey("service_centres.centre_id"),
        nullable=False
    )

    service_date = Column(String(20), nullable=False)
    start_time = Column(String(20), nullable=False)
    end_time = Column(String(20), nullable=False)
    is_available = Column(Boolean, default=True, nullable=False)