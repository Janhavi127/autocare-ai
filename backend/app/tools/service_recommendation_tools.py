
def get_service_recommendation(issue_category: str) -> str:
    """
    Recommend a professional vehicle service based on the issue category.
    """

    recommendations = {
        "brake": "Brake inspection and repair",
        "engine": "Engine diagnostics and inspection",
        "battery": "Battery testing and replacement if required",
        "tyre": "Tyre inspection, puncture repair or replacement",
        "steering": "Steering and suspension inspection",
        "general": "General vehicle inspection and servicing"
    }

    category = issue_category.strip().lower()

    recommendation = recommendations.get(
        category,
        recommendations["general"]
    )

    return (
        f"Issue Category: {category}\n"
        f"Recommended Service: {recommendation}\n"
        "Note: Final diagnosis and repair must be performed "
        "by a qualified mechanic."
    )
