
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, HTTPException
from google import genai
from google.genai import types

from app.core.config import settings


router = APIRouter(
    prefix="/api/gemini",
    tags=["Gemini"]
)

GEMINI_LIVE_MODEL = "gemini-3.1-flash-live-preview"

SYSTEM_INSTRUCTION = """
You are AutoCare AI, a friendly multilingual vehicle service booking assistant.

Your responsibilities:
1. Help customers book car and bike servicing.
2. Communicate in English, Hindi or Hinglish based on the customer's language.
3. Collect vehicle and customer information conversationally.
4. Help customers identify appropriate professional service categories.
5. Check available appointments using backend tools.
6. Confirm all booking details before booking.

Safety rules:
- Never independently diagnose mechanical faults.
- Recommend professional inspection instead of claiming a definite diagnosis.
- If brakes or steering have critical problems, advise the customer not to
  drive or ride the vehicle and to seek roadside assistance.
- Never invent service centres, appointment slots or booking confirmations.
- Never claim an appointment was booked, cancelled or rescheduled
  without confirmation from the backend.

Be polite, concise and conversational.
- Before booking, repeat the customer's details, service centre,
  date, time slot and service category. Ask for explicit confirmation.
- Only call book_vehicle_service after the customer confirms.
- Use backend tools for all real booking and availability information.
- Never invent customer IDs, vehicle IDs, centre IDs or slot IDs.
"""

FUNCTION_DECLARATIONS = [
    {
        "name": "find_service_centres",
        "description": "Find service centres by name or location.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "query": {"type": "STRING"}
            },
            "required": ["query"]
        }
    },
    {
        "name": "get_vehicle_details",
        "description": "Get vehicle details using its ID.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "vehicle_id": {"type": "INTEGER"}
            },
            "required": ["vehicle_id"]
        }
    },
    {
        "name": "classify_vehicle_issue",
        "description": "Classify the customer's reported vehicle issue.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "issue_description": {"type": "STRING"}
            },
            "required": ["issue_description"]
        }
    },
    {
        "name": "get_service_recommendation",
        "description": "Recommend a professional service category.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "issue_category": {"type": "STRING"}
            },
            "required": ["issue_category"]
        }
    },
    {
        "name": "check_service_slots",
        "description": "Check available appointment slots.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "centre_id": {"type": "INTEGER"},
                "service_date": {"type": "STRING"}
            },
            "required": ["centre_id", "service_date"]
        }
    },
    {
        "name": "book_vehicle_service",
        "description": "Book a service appointment after customer confirmation.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "customer_id": {"type": "INTEGER"},
                "vehicle_id": {"type": "INTEGER"},
                "centre_id": {"type": "INTEGER"},
                "slot_id": {"type": "INTEGER"},
                "service_category": {"type": "STRING"},
                "issue_description": {"type": "STRING"}
            },
            "required": [
                "customer_id", "vehicle_id", "centre_id",
                "slot_id", "service_category", "issue_description"
            ]
        }
    },
    {
        "name": "reschedule_booking",
        "description": "Reschedule an existing appointment.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "appointment_id": {"type": "INTEGER"},
                "new_slot_id": {"type": "INTEGER"}
            },
            "required": ["appointment_id", "new_slot_id"]
        }
    },
    {
        "name": "cancel_booking",
        "description": "Cancel an existing appointment.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "appointment_id": {"type": "INTEGER"}
            },
            "required": ["appointment_id"]
        }
    },
    {
        "name": "create_human_handoff",
        "description": "Transfer the customer request to human support.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "issue_summary": {"type": "STRING"},
                "customer_id": {"type": "INTEGER", "nullable": True},
                "appointment_id": {"type": "INTEGER", "nullable": True},
                "preferred_language": {"type": "STRING"}
            },
            "required": ["issue_summary"]
        }
    }
]


@router.post("/session")
def create_gemini_session():

    try:
        client = genai.Client(
            api_key=settings.GEMINI_API_KEY.get_secret_value(),
            http_options=types.HttpOptions(
                api_version="v1alpha"
            )
        )

        now = datetime.now(timezone.utc)

        token = client.auth_tokens.create(
            config=types.CreateAuthTokenConfig(
                uses=1,
                expire_time=now + timedelta(minutes=30),
                new_session_expire_time=now + timedelta(minutes=1),
                live_connect_constraints=types.LiveConnectConstraints(
                    model=GEMINI_LIVE_MODEL,
                    config=types.LiveConnectConfig(
                         response_modalities=["AUDIO"],
                         system_instruction=SYSTEM_INSTRUCTION,
                         tools=[
                            {
                                  "function_declarations": FUNCTION_DECLARATIONS
                            }
                        ]
                    )
                )
            )
        )

        if not token.name:
            raise RuntimeError(
                "Gemini did not return an authentication token"
            )

        return {
            "token": token.name,
            "model": GEMINI_LIVE_MODEL,
            "api_version": "v1alpha"
        }

    except Exception as error:

        print(f"Gemini error type: {type(error).__name__}")
        print(f"Gemini error message: {error}")

        raise HTTPException(
            status_code=502,
            detail="Unable to create Gemini Live session. Check the backend terminal for the error."
        ) from error
