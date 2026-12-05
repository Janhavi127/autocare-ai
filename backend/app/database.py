
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

from app.core.config import settings

DATABASE_URL = settings.DATABASE_URL

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
    if DATABASE_URL.startswith("sqlite")
    else {}
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()


def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


def create_tables():
    # Import models so SQLAlchemy registers them.
    from app.models.customer import Customer
    from app.models.vehicle import Vehicle
    from app.models.service_centre import ServiceCentre
    from app.models.service_slot import ServiceSlot
    from app.models.appointment import Appointment
    from app.models.human_handoff import HumanHandoff

    Base.metadata.create_all(bind=engine)
