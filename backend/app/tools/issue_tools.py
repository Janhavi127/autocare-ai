
def classify_vehicle_issue(issue_description: str) -> str:
    """
    Classify a vehicle issue and identify whether urgent professional inspection is needed.
    """

    description = issue_description.lower()

    categories = {
        "brake": ["brake", "brakes", "stopping"],
        "engine": ["engine", "overheating", "smoke"],
        "battery": ["battery", "starting", "start"],
        "tyre": ["tyre", "tire", "puncture"],
        "steering": ["steering", "handle"]
    }

    category = "general"

    for name, keywords in categories.items():
        if any(keyword in description for keyword in keywords):
            category = name
            break

    critical = category in ["brake", "steering"]

    if critical:
        recommendation = (
            "Do not drive or ride the vehicle. "
            "Arrange professional assistance immediately."
        )
    else:
        recommendation = "Book a professional vehicle inspection."

    return (
        f"Issue Category: {category}\n"
        f"Requires Professional Inspection: Yes\n"
        f"Critical Issue: {critical}\n"
        f"Recommendation: {recommendation}"
    )
