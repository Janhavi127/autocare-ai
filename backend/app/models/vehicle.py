
from sqlalchemy import Column, Integer, String, ForeignKey
from app.database import Base


class Vehicle(Base):
    __tablename__ = "vehicles"

    vehicle_id = Column(Integer, primary_key=True, index=True)
    customer_id = Column(
        Integer,
        ForeignKey("customers.customer_id"),
        nullable=False
    )
    vehicle_type = Column(String(20), nullable=False)
    brand = Column(String(50), nullable=False)
    model = Column(String(100), nullable=False)
    registration_number = Column(
        String(20),
        unique=True,
        nullable=False,
        index=True
    )

    def __repr__(self):
        return f"<Vehicle(brand='{self.brand}', model='{self.model}')>"
