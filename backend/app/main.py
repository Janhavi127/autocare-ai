
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.database import create_tables
from app.routes.customer import router as customer_router
from app.routes.vehicle import router as vehicle_router
from app.routes.service_centre import router as service_centre_router
from app.routes.appointment import router as appointment_router
from app.routes.issue import router as issue_router
from app.routes.service_slot import router as service_slot_router
from app.routes.human_handoff import router as human_handoff_router
from app.routes.gemini import router as gemini_router
from app.routes.gemini_tools import router as gemini_tools_router

app = FastAPI(
    title=settings.APP_NAME,
    description="AI-powered vehicle service booking system",
    version="1.0.0"
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_ORIGIN],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
# customer router registration
app.include_router(customer_router)
app.include_router(vehicle_router)
app.include_router(service_centre_router)
app.include_router(appointment_router)
app.include_router(issue_router)
app.include_router(service_slot_router)
app.include_router(human_handoff_router)
app.include_router(gemini_router)
app.include_router(gemini_tools_router)


@app.on_event("startup")
def startup():
    create_tables()


@app.get("/")
def home():
    return {
        "message": "AutoCare AI Backend is running!",
        "status": "running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }
