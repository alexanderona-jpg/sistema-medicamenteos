"""Dependencias de FastAPI: crean los repositorios y servicios por petición.

Todos los repositorios de datos reciben el usuario de la sesión, así que
cualquier ruta que use uno exige haber iniciado sesión y solo trabaja con los
datos de ese usuario.
"""

from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from data.appointment_repository import AppointmentRepository
from data.database import get_session
from data.intake_log_repository import IntakeLogRepository
from data.medication_repository import MedicationRepository
from data.reminder_repository import ReminderRepository
from data.schedule_repository import ScheduleRepository
from data.user_profile_repository import UserProfileRepository
from data.user_repository import UserRepository
from services.auth_service import AuthService
from services.reminders import ReminderService
from services.schedule_engine import ScheduleEngine
from services.security import read_token

SessionDep = Annotated[Session, Depends(get_session)]

# Lee el encabezado "Authorization: Bearer <token>". auto_error=False para
# responder con nuestro propio mensaje en español.
bearer_scheme = HTTPBearer(auto_error=False)


# --- Autenticación ---
def get_auth_service(session: SessionDep) -> AuthService:
    return AuthService(UserRepository(session))


def get_current_user_id(
    session: SessionDep,
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
) -> str:
    """Id del usuario que inició sesión; responde 401 si el token falta o no sirve."""

    user_id = read_token(credentials.credentials) if credentials else None
    if user_id is None or UserRepository(session).get_by_id(user_id) is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Sesión no válida o vencida. Inicia sesión de nuevo.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user_id


AuthServiceDep = Annotated[AuthService, Depends(get_auth_service)]
CurrentUserDep = Annotated[str, Depends(get_current_user_id)]


# --- Repositorios (siempre limitados al usuario de la sesión) ---
def get_schedule_repo(session: SessionDep, user_id: CurrentUserDep) -> ScheduleRepository:
    return ScheduleRepository(session, user_id)


def get_medication_repo(session: SessionDep, user_id: CurrentUserDep) -> MedicationRepository:
    return MedicationRepository(session, ScheduleRepository(session, user_id), user_id)


def get_appointment_repo(session: SessionDep, user_id: CurrentUserDep) -> AppointmentRepository:
    return AppointmentRepository(session, user_id)


def get_reminder_repo(session: SessionDep, user_id: CurrentUserDep) -> ReminderRepository:
    return ReminderRepository(session, user_id)


def get_intake_log_repo(session: SessionDep, user_id: CurrentUserDep) -> IntakeLogRepository:
    return IntakeLogRepository(session, user_id)


def get_user_profile_repo(session: SessionDep, user_id: CurrentUserDep) -> UserProfileRepository:
    return UserProfileRepository(session, user_id)


def get_reminder_service(session: SessionDep, user_id: CurrentUserDep) -> ReminderService:
    schedules = ScheduleRepository(session, user_id)
    medications = MedicationRepository(session, schedules, user_id)
    return ReminderService(
        medication_repo=medications,
        schedule_repo=schedules,
        intake_repo=IntakeLogRepository(session, user_id),
        reminder_repo=ReminderRepository(session, user_id),
        schedule_engine=ScheduleEngine(medication_repo=medications, schedule_repo=schedules),
    )


ScheduleRepoDep = Annotated[ScheduleRepository, Depends(get_schedule_repo)]
MedicationRepoDep = Annotated[MedicationRepository, Depends(get_medication_repo)]
AppointmentRepoDep = Annotated[AppointmentRepository, Depends(get_appointment_repo)]
ReminderRepoDep = Annotated[ReminderRepository, Depends(get_reminder_repo)]
IntakeLogRepoDep = Annotated[IntakeLogRepository, Depends(get_intake_log_repo)]
UserProfileRepoDep = Annotated[UserProfileRepository, Depends(get_user_profile_repo)]
ReminderServiceDep = Annotated[ReminderService, Depends(get_reminder_service)]
