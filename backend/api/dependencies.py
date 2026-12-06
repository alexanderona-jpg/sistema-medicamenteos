"""Dependencias de FastAPI: crean los repositorios y servicios por petición."""

from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from data.appointment_repository import AppointmentRepository
from data.database import get_session
from data.intake_log_repository import IntakeLogRepository
from data.medication_repository import MedicationRepository
from data.reminder_repository import ReminderRepository
from data.schedule_repository import ScheduleRepository
from data.user_profile_repository import UserProfileRepository
from services.reminders import ReminderService
from services.schedule_engine import ScheduleEngine

SessionDep = Annotated[Session, Depends(get_session)]


def get_schedule_repo(session: SessionDep) -> ScheduleRepository:
    return ScheduleRepository(session)


def get_medication_repo(session: SessionDep) -> MedicationRepository:
    return MedicationRepository(session, ScheduleRepository(session))


def get_appointment_repo(session: SessionDep) -> AppointmentRepository:
    return AppointmentRepository(session)


def get_reminder_repo(session: SessionDep) -> ReminderRepository:
    return ReminderRepository(session)


def get_intake_log_repo(session: SessionDep) -> IntakeLogRepository:
    return IntakeLogRepository(session)


def get_user_profile_repo(session: SessionDep) -> UserProfileRepository:
    return UserProfileRepository(session)


def get_reminder_service(session: SessionDep) -> ReminderService:
    schedules = ScheduleRepository(session)
    medications = MedicationRepository(session, schedules)
    return ReminderService(
        medication_repo=medications,
        schedule_repo=schedules,
        intake_repo=IntakeLogRepository(session),
        reminder_repo=ReminderRepository(session),
        schedule_engine=ScheduleEngine(medication_repo=medications, schedule_repo=schedules),
    )


ScheduleRepoDep = Annotated[ScheduleRepository, Depends(get_schedule_repo)]
MedicationRepoDep = Annotated[MedicationRepository, Depends(get_medication_repo)]
AppointmentRepoDep = Annotated[AppointmentRepository, Depends(get_appointment_repo)]
ReminderRepoDep = Annotated[ReminderRepository, Depends(get_reminder_repo)]
IntakeLogRepoDep = Annotated[IntakeLogRepository, Depends(get_intake_log_repo)]
UserProfileRepoDep = Annotated[UserProfileRepository, Depends(get_user_profile_repo)]
ReminderServiceDep = Annotated[ReminderService, Depends(get_reminder_service)]
