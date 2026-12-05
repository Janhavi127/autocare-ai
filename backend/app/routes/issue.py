
from fastapi import APIRouter
from pydantic import BaseModel, Field

router = APIRouter(
    prefix="/api/issues",
    tags=["Issue Classification"]
)


class IssueRequest(BaseModel):
    issue_description: str = Field(
        ...,
        min_length=5,
        max_length=1000
    )


def classify_issue(description: str):
    text = description.lower()

    categories = {
        "brake": ["brake", "brakes", "stopping"],
        "engine": ["engine", "overheating", "smoke"],
        "battery": ["battery", "starting", "start"],
        "tyre": ["tyre", "tire", "puncture"],
        "steering": ["steering", "handle"],
        "general": []
    }

    for category, keywords in categories.items():
        if any(word in text for word in keywords):
            return category

    return "general"


@router.post("/classify")
def classify_vehicle_issue(request: IssueRequest):
    category = classify_issue(request.issue_description)

    critical = category in ["brake", "steering"]

    return {
        "category": category,
        "requires_professional_inspection": True,
        "critical_safety_warning": critical,
        "recommendation": (
            "Do not drive or ride the vehicle. "
            "Arrange professional assistance."
            if critical
            else "Book a professional vehicle inspection."
        )
    }


@router.post("/recommend")
def recommend_service(request: IssueRequest):
    category = classify_issue(request.issue_description)

    recommendations = {
        "brake": "Brake Inspection and Servicing",
        "engine": "Engine Inspection",
        "battery": "Battery Inspection",
        "tyre": "Tyre Inspection and Servicing",
        "steering": "Steering System Inspection",
        "general": "General Vehicle Inspection"
    }

    return {
        "issue_category": category,
        "recommended_service": recommendations[category],
        "requires_professional_inspection": True
    }
