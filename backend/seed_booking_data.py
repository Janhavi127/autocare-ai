
from app.database import SessionLocal
from app.models.customer import Customer
from app.models.vehicle import Vehicle
from app.models.service_centre import ServiceCentre
from app.models.service_slot import ServiceSlot

db = SessionLocal()

try:
    # Find the Vasai service centre
    centre = db.query(ServiceCentre).filter(
        ServiceCentre.centre_name == "AutoCare MultiBrand Centre"
    ).first()

    if not centre:
        raise Exception("Demo service centre not found.")

    # Create or retrieve customer
    customer = db.query(Customer).filter(
        Customer.phone == "9876543210"
    ).first()

    if not customer:
        customer = Customer(
            name="Demo Customer",
            phone="9876543210",
            preferred_language="English"
        )
        db.add(customer)
        db.flush()

    # Create or retrieve vehicle
    vehicle = db.query(Vehicle).filter(
        Vehicle.registration_number == "MH04AB1234"
    ).first()

    if not vehicle:
        vehicle = Vehicle(
            customer_id=customer.customer_id,
            vehicle_type="Car",
            brand="Maruti Suzuki",
            model="Swift",
            registration_number="MH04AB1234"
        )
        db.add(vehicle)

    # Create or retrieve service slots
    slots_data = [
        ("2026-12-10", "10:00 AM", "11:00 AM"),
        ("2026-12-10", "11:00 AM", "12:00 PM"),
        ("2026-12-10", "12:00 PM", "01:00 PM")
    ]

    for service_date, start_time, end_time in slots_data:
        existing = db.query(ServiceSlot).filter(
            ServiceSlot.centre_id == centre.centre_id,
            ServiceSlot.service_date == service_date,
            ServiceSlot.start_time == start_time
        ).first()

        if not existing:
            db.add(ServiceSlot(
                centre_id=centre.centre_id,
                service_date=service_date,
                start_time=start_time,
                end_time=end_time,
                is_available=True
            ))

    db.commit()

    db.refresh(customer)
    db.refresh(vehicle)

    print("Booking test data created successfully!")
    print("Customer ID:", customer.customer_id)
    print("Vehicle ID:", vehicle.vehicle_id)
    print("Centre ID:", centre.centre_id)

    slots = db.query(ServiceSlot).filter(
        ServiceSlot.centre_id == centre.centre_id,
        ServiceSlot.service_date == "2026-12-10"
    ).all()

    for slot in slots:
        print(
            "Slot ID:", slot.slot_id,
            "|", slot.start_time, "-", slot.end_time,
            "| Available:", slot.is_available
        )

except Exception as error:
    db.rollback()
    print("Error:", error)

finally:
    db.close()
