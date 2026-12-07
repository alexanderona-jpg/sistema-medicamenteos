from __future__ import annotations

import uuid
from typing import Protocol

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

# Import Data.
from data.errors import NotFoundError
from data.tables import AppointmentRow

# Import Models.
from models.appointment import Appointment


class AppointmentRepositoryProtocol(Protocol):
    """Outlines what a Appointment repository must implement."""

    def add(self, appointment: Appointment) -> Appointment: ...
    def get_all(self) -> list[Appointment]: ...
    def get_by_id(self, appointment_id: str) -> Appointment | None: ...
    def update(self, appointment: Appointment) -> Appointment: ...
    def delete(self, appointment_id: str) -> None: ...


class AppointmentRepository(AppointmentRepositoryProtocol):
    """PostgreSQL-backed repository for the appointments of one user."""

    def __init__(self, session: Session, user_id: str):
        self.session = session
        self.user_id = user_id

    def add(self, appointment: Appointment) -> Appointment:
        """Insert the given Appointment and return it with its ID."""

        if not appointment.id:
            appointment.id = str(uuid.uuid4())

        self.session.add(
            AppointmentRow(
                id=appointment.id,
                user_id=self.user_id,
                title=appointment.title,
                date=appointment.date,
                time=appointment.time,
                location=appointment.location,
                notes=appointment.notes,
            )
        )
        self.session.commit()
        return appointment

    def get_all(self) -> list[Appointment]:
        """Return every Appointment ordered by date and time."""

        rows = self.session.scalars(
            select(AppointmentRow)
            .where(AppointmentRow.user_id == self.user_id)
            .order_by(AppointmentRow.date, AppointmentRow.time)
        ).all()
        return [self._to_model(row) for row in rows]

    def get_by_id(self, appointment_id: str) -> Appointment | None:
        """Look up a single Appointment by its ID. Returns None if not found."""

        row = self._get_row(appointment_id)
        return self._to_model(row) if row else None

    def update(self, appointment: Appointment) -> Appointment:
        """Overwrite the stored Appointment with the new state."""

        row = self._get_row(appointment.id)
        if row is None:
            raise NotFoundError(f"Appointment with id {appointment.id} not found")

        row.title = appointment.title
        row.date = appointment.date
        row.time = appointment.time
        row.location = appointment.location
        row.notes = appointment.notes
        self.session.commit()
        return appointment

    def delete(self, appointment_id: str) -> None:
        """Delete the Appointment by the given ID."""

        self.session.execute(
            delete(AppointmentRow).where(
                AppointmentRow.id == appointment_id, AppointmentRow.user_id == self.user_id
            )
        )
        self.session.commit()

    def _get_row(self, appointment_id: str) -> AppointmentRow | None:
        """Return the row only if it belongs to the current user."""

        return self.session.scalars(
            select(AppointmentRow).where(
                AppointmentRow.id == appointment_id, AppointmentRow.user_id == self.user_id
            )
        ).first()

    @staticmethod
    def _to_model(row: AppointmentRow) -> Appointment:
        return Appointment(
            id=row.id,
            title=row.title,
            date=row.date,
            time=row.time,
            location=row.location or "",
            notes=row.notes,
        )
