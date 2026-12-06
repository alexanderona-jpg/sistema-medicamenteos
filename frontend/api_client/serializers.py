"""Conversión entre el JSON de la API y los dataclasses de models/."""

from datetime import date, datetime, time
from typing import Any

from models.appointment import Appointment
from models.intake_log import IntakeLog
from models.medication import Medication
from models.reminder import Reminder
from models.reminder_event import ReminderEvent
from models.schedule import Schedule
from models.user_profile import UserProfile


def _dt(value: str | None) -> datetime | None:
    return datetime.fromisoformat(value) if value else None


# --- JSON -> modelos ---
def schedule_from_json(data: dict[str, Any]) -> Schedule:
    return Schedule(
        id=data["id"],
        medication_id=data["medication_id"],
        times=[time.fromisoformat(t) for t in data["times"]],
        days_of_week=list(data["days_of_week"]),
        frequency=data["frequency"],
        start_date=date.fromisoformat(data["start_date"]),
        end_date=date.fromisoformat(data["end_date"]) if data["end_date"] else None,
        is_active=data["is_active"],
        created_at=datetime.fromisoformat(data["created_at"]),
    )


def medication_from_json(data: dict[str, Any]) -> Medication:
    return Medication(
        id=data["id"],
        name=data["name"],
        description=data["description"],
        dosage=data["dosage"],
        notes=data["notes"],
        is_active=data["is_active"],
        created_at=datetime.fromisoformat(data["created_at"]),
        updated_at=datetime.fromisoformat(data["updated_at"]),
        schedule=[schedule_from_json(s) for s in data.get("schedule", [])],
    )


def appointment_from_json(data: dict[str, Any]) -> Appointment:
    return Appointment(
        id=data["id"],
        title=data["title"],
        date=data["date"],
        time=data["time"],
        location=data["location"],
        notes=data["notes"],
    )


def reminder_from_json(data: dict[str, Any]) -> Reminder:
    return Reminder(**data)


def reminder_event_from_json(data: dict[str, Any]) -> ReminderEvent:
    return ReminderEvent(
        medication_id=data["medication_id"],
        schedule_id=data["schedule_id"],
        schedule_time=datetime.fromisoformat(data["schedule_time"]),
        reminder_time=datetime.fromisoformat(data["reminder_time"]),
        is_taken=data["is_taken"],
        is_overdue=data["is_overdue"],
    )


def intake_log_from_json(data: dict[str, Any]) -> IntakeLog:
    return IntakeLog(
        id=data["id"],
        medication_id=data["medication_id"],
        scheduled_time=_dt(data["scheduled_time"]),
        taken_time=datetime.fromisoformat(data["taken_time"]),
        amount_taken=data["amount_taken"],
        notes=data["notes"],
        created_at=datetime.fromisoformat(data["created_at"]),
    )


def user_profile_from_json(data: dict[str, Any]) -> UserProfile:
    return UserProfile(
        id=data["id"],
        name=data["name"],
        timezone=data["timezone"],
        preferred_units=data["preferred_units"],
        date_of_birth=data["date_of_birth"],
        emergency_contact=data["emergency_contact"],
        notes=data["notes"],
        created_at=datetime.fromisoformat(data["created_at"]),
        updated_at=datetime.fromisoformat(data["updated_at"]),
    )


# --- modelos -> JSON (solo los campos que acepta la API) ---
def medication_to_json(med: Medication) -> dict[str, Any]:
    return {
        "name": med.name,
        "description": med.description,
        "dosage": med.dosage,
        "notes": med.notes,
        "is_active": med.is_active,
    }


def schedule_to_json(schedule: Schedule) -> dict[str, Any]:
    return {
        "medication_id": schedule.medication_id,
        "times": [t.strftime("%H:%M") for t in schedule.times],
        "days_of_week": schedule.days_of_week,
        "frequency": schedule.frequency,
        "start_date": schedule.start_date.isoformat(),
        "end_date": schedule.end_date.isoformat() if schedule.end_date else None,
        "is_active": schedule.is_active,
    }


def appointment_to_json(appt: Appointment) -> dict[str, Any]:
    return {
        "title": appt.title,
        "date": appt.date,
        "time": appt.time,
        "location": appt.location,
        "notes": appt.notes,
    }


def reminder_to_json(reminder: Reminder) -> dict[str, Any]:
    return {
        "medication_id": reminder.medication_id,
        "scheduled_id": reminder.scheduled_id,
        "enabled": reminder.enabled,
        "reminder_offset_minutes": reminder.reminder_offset_minutes,
    }


def intake_log_to_json(log: IntakeLog) -> dict[str, Any]:
    return {
        "medication_id": log.medication_id,
        "scheduled_time": log.scheduled_time.isoformat() if log.scheduled_time else None,
        "taken_time": log.taken_time.isoformat(),
        "amount_taken": log.amount_taken,
        "notes": log.notes,
    }


def user_profile_to_json(profile: UserProfile) -> dict[str, Any]:
    return {
        "name": profile.name,
        "timezone": profile.timezone,
        "preferred_units": profile.preferred_units,
        "date_of_birth": profile.date_of_birth,
        "emergency_contact": profile.emergency_contact,
        "notes": profile.notes,
    }
