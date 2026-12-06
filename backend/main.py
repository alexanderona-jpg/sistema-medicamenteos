"""Punto de entrada de la API REST de Health Tracker (FastAPI + PostgreSQL).

Ejecutar desde la carpeta backend:
    python -m uv run uvicorn main:app --reload --port 8001
Documentación interactiva: http://127.0.0.1:8001/docs
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from api.routes import (
    appointments,
    intake_logs,
    medications,
    profile,
    reminders,
    schedules,
)
from config import settings
from data.database import init_db
from data.errors import DatabaseError, NotFoundError
from validators.intake_log_validator import IntakeLogValidationError
from validators.medication_validator import MedicationValidationError
from validators.reminder_validator import ReminderValidationError
from validators.schedule_validator import ScheduleValidationError

VALIDATION_ERRORS = (
    MedicationValidationError,
    ScheduleValidationError,
    ReminderValidationError,
    IntakeLogValidationError,
)


@asynccontextmanager
async def lifespan(_: FastAPI):
    # Crea las tablas al arrancar si todavía no existen.
    init_db()
    yield


app = FastAPI(title="Health Tracker API", version="0.1.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Traduce las excepciones del dominio a respuestas HTTP.
@app.exception_handler(NotFoundError)
async def not_found_handler(_: Request, exc: NotFoundError):
    return JSONResponse(status_code=status.HTTP_404_NOT_FOUND, content={"detail": str(exc)})


@app.exception_handler(DatabaseError)
async def database_error_handler(_: Request, exc: DatabaseError):
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, content={"detail": str(exc)}
    )


for error_type in VALIDATION_ERRORS:

    @app.exception_handler(error_type)
    async def validation_error_handler(_: Request, exc: Exception):
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, content={"detail": str(exc)}
        )


@app.get("/health", tags=["Sistema"])
def health():
    """Permite al frontend comprobar que la API está en línea."""
    return {"status": "ok"}


for module in (medications, schedules, appointments, reminders, intake_logs, profile):
    app.include_router(module.router)
