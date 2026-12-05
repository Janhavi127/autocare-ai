
from app.database import SessionLocal
from app.models.service_centre import ServiceCentre


demo_centres = [
    {
        "centre_name": "AutoCare MultiBrand Centre",
        "location": "Vasai",
        "phone": "9000000001"
    },
    {
        "centre_name": "City Motors Service Hub",
        "location": "Mumbai",
        "phone": "9000000002"
    },
    {
        "centre_name": "QuickFix Auto Services",
        "location": "Thane",
        "phone": "9000000003"
    }
]

db = SessionLocal()

try:
    for data in demo_centres:
        existing = db.query(ServiceCentre).filter_by(
            centre_name=data["centre_name"]
        ).first()

        if not existing:
            db.add(ServiceCentre(**data))

    db.commit()

    print("Demo service centres added successfully!")

    centres = db.query(ServiceCentre).all()

    for centre in centres:
        print(
            centre.centre_id,
            centre.centre_name,
            centre.location,
            centre.phone
        )

except Exception as error:
    db.rollback()
    print("Error:", error)

finally:
    db.close()
