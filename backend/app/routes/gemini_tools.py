
from typing import Any

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.tools.service_centre_tools import find_service_centres
from app.tools.vehicle_tools import get_vehicle_details
from app.tools.issue_tools import classify_vehicle_issue
from app.tools.service_recommendation_tools import get_service_recommendation
from app.tools.service_slot_tools import check_service_slots
from app.tools.booking_tools import book_vehicle_service
from app.tools.appointment_tools import reschedule_booking, cancel_booking
from app.tools.handoff_tools import create_human_handoff


router = APIRouter(
    prefix="/api/gemini",
    tags=["Gemini Tools"]
)


class ToolRequest(BaseModel):
    name: str
    arguments: dict[str, Any] = Field(default_factory=dict)


TOOL_FUNCTIONS = {
    "find_service_centres": find_service_centres,
    "get_vehicle_details": get_vehicle_details,
    "classify_vehicle_issue": classify_vehicle_issue,
    "get_service_recommendation": get_service_recommendation,
    "check_service_slots": check_service_slots,
    "book_vehicle_service": book_vehicle_service,
    "reschedule_booking": reschedule_booking,
    "cancel_booking": cancel_booking,
    "create_human_handoff": create_human_handoff,
}


@router.post("/tool")
def execute_gemini_tool(request: ToolRequest):

    function = TOOL_FUNCTIONS.get(request.name)

    if function is None:
        raise HTTPException(
            status_code=400,
            detail="Unknown or unsupported tool"
        )

    try:
        result = function(**request.arguments)
        return {
            "tool": request.name,
            "result": result
        }

    except TypeError:
        raise HTTPException(
            status_code=422,
            detail="Invalid arguments for the requested tool"
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Tool execution failed"
        )
