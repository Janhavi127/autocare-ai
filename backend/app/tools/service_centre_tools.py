
from app.database import SessionLocal
from app.models.service_centre import ServiceCentre


def find_service_centres(query: str) -> str:
    """
    Find multi-brand vehicle service centres by centre name or location.
    """

    db = SessionLocal()

    try:
        search_term = f"%{query.strip()}%"

        centres = db.query(ServiceCentre).filter(
            ServiceCentre.centre_name.ilike(search_term)
            | ServiceCentre.location.ilike(search_term)
        ).all()

        if not centres:
            return f"No service centres found for: {query}"

        results = []

        for centre in centres:
            results.append(
                f"Centre ID: {centre.centre_id}\n"
                f"Name: {centre.centre_name}\n"
                f"Location: {centre.location}\n"
                f"Phone: {centre.phone}"
            )

        return "\n\n".join(results)

    finally:
        db.close()
