
from app.mcp.registry import mcp

from app.tools.service_centre_tools import (
    find_service_centres as find_service_centres_logic
)
from app.tools.vehicle_tools import (
    get_vehicle_details as get_vehicle_details_logic
)
from app.tools.issue_tools import (
    classify_vehicle_issue as classify_issue_logic
)
from app.tools.service_recommendation_tools import (
    get_service_recommendation as get_recommendation_logic
)
from app.tools.service_slot_tools import (
    check_service_slots as check_service_slots_logic
)
from app.tools.booking_tools import (
    book_vehicle_service as book_vehicle_service_logic
)
from app.tools.appointment_tools import (
    reschedule_booking as reschedule_booking_logic,
    cancel_booking as cancel_booking_logic
)
from app.tools.handoff_tools import (
    create_human_handoff as create_human_handoff_logic
)


@mcp.tool()
def ping_autocare() -> str:
    """Check whether the AutoCare AI MCP server is running."""
    return "AutoCare AI MCP server is running successfully!"


@mcp.tool()
def find_service_centres(query: str) -> str:
    """Find vehicle service centres by name or location."""
    return find_service_centres_logic(query)


@mcp.tool()
def get_vehicle_details(vehicle_id: int) -> str:
    """Retrieve vehicle details using the vehicle ID."""
    return get_vehicle_details_logic(vehicle_id)


@mcp.tool()
def classify_vehicle_issue(issue_description: str) -> str:
    """Classify a reported vehicle issue and identify safety concerns."""
    return classify_issue_logic(issue_description)


@mcp.tool()
def get_service_recommendation(issue_category: str) -> str:
    """Recommend a professional service based on the issue category."""
    return get_recommendation_logic(issue_category)


@mcp.tool()
def check_service_slots(centre_id: int, service_date: str) -> str:
    """Check available service slots at a centre for a given YYYY-MM-DD date."""
    return check_service_slots_logic(centre_id, service_date)


@mcp.tool()
def book_vehicle_service(
    customer_id: int,
    vehicle_id: int,
    centre_id: int,
    slot_id: int,
    service_category: str,
    issue_description: str
) -> str:
    """Book a vehicle service appointment after validating all details."""
    return book_vehicle_service_logic(
        customer_id,
        vehicle_id,
        centre_id,
        slot_id,
        service_category,
        issue_description
    )
@mcp.tool()
def reschedule_booking(appointment_id: int, new_slot_id: int) -> str:
    """Reschedule an existing vehicle service appointment."""
    return reschedule_booking_logic(appointment_id, new_slot_id)


@mcp.tool()
def cancel_booking(appointment_id: int) -> str:
    """Cancel an existing vehicle service appointment."""
    return cancel_booking_logic(appointment_id)

@mcp.tool()
def create_human_handoff(
    issue_summary: str,
    customer_id: int | None = None,
    appointment_id: int | None = None,
    preferred_language: str = "English"
) -> str:
    """Transfer a customer request to human support."""

    return create_human_handoff_logic(
        issue_summary=issue_summary,
        customer_id=customer_id,
        appointment_id=appointment_id,
        preferred_language=preferred_language
    )


if __name__ == "__main__":
    mcp.run(
        transport="streamable-http",
        host="127.0.0.1",
        port=8001
    )
