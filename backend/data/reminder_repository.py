from __future__ import annotations

from typing import Protocol

from sqlalchemy import delete, select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

# Import Data.
from data.errors import DatabaseError, NotFoundError
from data.tables import ReminderRow

# Import Models
from models.reminder import Reminder

# Import Validators.
from validators.reminder_validator import ReminderValidator


class ReminderRepositoryProtocol(Protocol):
    """Outlines what a Reminder repository must implement."""

    def add(self, reminder: Reminder) -> Reminder: ...
    def update(self, reminder: Reminder) -> Reminder: ...
    def delete(self, reminder_id: str) -> None: ...
    def get_by_id(self, reminder_id: str) -> Reminder: ...
    def get_all(self) -> list[Reminder]: ...
    def get_by_schedule(self, schedule_id: str) -> list[Reminder]: ...
    def get_by_medication(self, medication_id: str) -> list[Reminder]: ...


class ReminderRepository(ReminderRepositoryProtocol):
    """PostgreSQL-backed repository for Reminder settings."""

    def __init__(self, session: Session):
        self.session = session

    def add(self, reminder: Reminder) -> Reminder:
        """Save a new reminder and return the stored version."""

        ReminderValidator.validate(reminder)

        try:
            self.session.add(
                ReminderRow(
                    id=reminder.id,
                    medication_id=reminder.medication_id,
                    schedule_id=reminder.scheduled_id,
                    enabled=reminder.enabled,
                    reminder_offset_minutes=reminder.reminder_offset_minutes,
                )
            )
            self.session.commit()
        except SQLAlchemyError as e:
            self.session.rollback()
            raise DatabaseError(f"Failed to insert reminder: {e}") from e

        return reminder

    def update(self, reminder: Reminder) -> Reminder:
        """Overwrite the stored Reminder with the new state."""

        ReminderValidator.validate(reminder)

        row = self.session.get(ReminderRow, reminder.id)
        if row is None:
            raise NotFoundError(f"Reminder with id {reminder.id} not found")

        row.medication_id = reminder.medication_id
        row.schedule_id = reminder.scheduled_id
        row.enabled = reminder.enabled
        row.reminder_offset_minutes = reminder.reminder_offset_minutes

        try:
            self.session.commit()
        except SQLAlchemyError as e:
            self.session.rollback()
            raise DatabaseError(f"Failed to update reminder: {e}") from e

        return reminder

    def delete(self, reminder_id: str) -> None:
        """Delete a reminder from the database."""

        self.session.execute(delete(ReminderRow).where(ReminderRow.id == reminder_id))
        self.session.commit()

    def get_by_id(self, reminder_id: str) -> Reminder:
        """Fetch a reminder from the database."""

        row = self.session.get(ReminderRow, reminder_id)
        if row is None:
            raise NotFoundError(f"Reminder with id {reminder_id} not found")
        return self._to_model(row)

    def get_all(self) -> list[Reminder]:
        """Return a list of all reminders."""

        return [self._to_model(r) for r in self.session.scalars(select(ReminderRow)).all()]

    def get_by_schedule(self, schedule_id: str) -> list[Reminder]:
        """Return a list of reminders by schedule."""

        rows = self.session.scalars(
            select(ReminderRow).where(ReminderRow.schedule_id == schedule_id)
        ).all()
        return [self._to_model(r) for r in rows]

    def get_by_medication(self, medication_id: str) -> list[Reminder]:
        """Return a list of reminders by medication."""

        rows = self.session.scalars(
            select(ReminderRow).where(ReminderRow.medication_id == medication_id)
        ).all()
        return [self._to_model(r) for r in rows]

    @staticmethod
    def _to_model(row: ReminderRow) -> Reminder:
        return Reminder(
            id=row.id,
            medication_id=row.medication_id,
            scheduled_id=row.schedule_id,
            enabled=row.enabled,
            reminder_offset_minutes=row.reminder_offset_minutes,
        )
