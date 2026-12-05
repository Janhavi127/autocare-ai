
from app.database import SessionLocal
from app.models.human_handoff import HumanHandoff


def create_human_handoff(
    issue_summary: str,
    customer_id: int | None = None,
    appointment_id: int | None = None,
    preferred_language: str = "English"
) -> str:
    """Create a request for human customer support."""

    db = SessionLocal()

    try:
        if not issue_summary.strip():
            return "Handoff failed: Issue summary is required."

        handoff = HumanHandoff(
            customer_id=customer_id,
            appointment_id=appointment_id,
            issue_summary=issue_summary.strip()[:1000],
            preferred_language=preferred_language,
            status="pending"
        )

        db.add(handoff)
        db.commit()
        db.refresh(handoff)

        return (
            "Human support request created successfully!\n"
            f"Handoff ID: {handoff.handoff_id}\n"
            f"Issue: {handoff.issue_summary}\n"
            f"Language: {handoff.preferred_language}\n"
            f"Status: {handoff.status}"
        )

    except Exception as error:
        db.rollback()
        print("HANDOFF DATABASE ERROR:", repr(error))
        return f"Handoff failed: {str(error)}"

    finally:
        db.close()
