
from app.database import SessionLocal
from app.models.vehicle import Vehicle


def get_vehicle_details(vehicle_id: int) -> str:
    """
    Retrieve vehicle details using its vehicle ID.
    """

    db = SessionLocal()

    try:
        vehicle = db.query(Vehicle).filter(
            Vehicle.vehicle_id == vehicle_id
        ).first()

        if not vehicle:
            return f"No vehicle found with ID: {vehicle_id}"

        return (
            f"Vehicle ID: {vehicle.vehicle_id}\n"
            f"Customer ID: {vehicle.customer_id}\n"
            f"Vehicle Type: {vehicle.vehicle_type}\n"
            f"Brand: {vehicle.brand}\n"
            f"Model: {vehicle.model}\n"
            f"Registration Number: {vehicle.registration_number}"
        )

    finally:
        db.close()
