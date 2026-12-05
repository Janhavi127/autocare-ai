from sqlalchemy import Column, Integer, String
from app.database import Base


class ServiceCentre(Base):
    __tablename__ = "service_centres"

    centre_id = Column(Integer, primary_key=True, index=True)
    centre_name = Column(String(150), nullable=False)
    location = Column(String(200), nullable=False)
    phone = Column(String(15), nullable=False)

    def __repr__(self):
        return f"<ServiceCentre(name='{self.centre_name}')>"