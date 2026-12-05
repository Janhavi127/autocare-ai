
from sqlalchemy import Column, Integer, String, ForeignKey, DateTime
from sqlalchemy.sql import func

from app.database import Base


class HumanHandoff(Base):
    __tablename__ = "human_handoffs"

    handoff_id = Column(Integer, primary_key=True, index=True)

    customer_id = Column(
        Integer,
        ForeignKey("customers.customer_id"),
        nullable=True
    )

    appointment_id = Column(
        Integer,
        ForeignKey("appointments.appointment_id"),
        nullable=True
    )

    issue_summary = Column(String(1000), nullable=False)

    preferred_language = Column(
        String(30),
        default="English",
        nullable=False
    )

    status = Column(
        String(30),
        default="pending",
        nullable=False
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )
