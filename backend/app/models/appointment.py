from sqlalchemy import (
    Column, Integer, String, ForeignKey, DateTime,
    Index, text
)
from sqlalchemy.sql import func
from app.database import Base


class Appointment(Base):
    __tablename__ = "appointments"

    __table_args__ = (
        Index(
            "uq_active_appointment_slot",
            "slot_id",
            unique=True,
            sqlite_where=text("booking_status != 'cancelled'")
        ),
    )

    appointment_id = Column(Integer, primary_key=True, index=True)

    customer_id = Column(
        Integer,
        ForeignKey("customers.customer_id"),
        nullable=False
    )

    vehicle_id = Column(
        Integer,
        ForeignKey("vehicles.vehicle_id"),
        nullable=False
    )

    centre_id = Column(
        Integer,
        ForeignKey("service_centres.centre_id"),
        nullable=False
    )

    slot_id = Column(
        Integer,
        ForeignKey("service_slots.slot_id"),
        nullable=False
    )

    service_category = Column(String(100), nullable=False)
    issue_description = Column(String(500), nullable=True)
    booking_status = Column(
        String(30),
        default="confirmed",
        nullable=False
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )