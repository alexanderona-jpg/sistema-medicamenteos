"""Formatos en español para fechas, horas y horarios."""

from datetime import date, datetime, time

from models.appointment import Appointment
from ui.components import MONTHS, MONTHS_SHORT, WEEKDAYS


def parse_date(value: str | None) -> date | None:
    """Convierte 'AAAA-MM-DD' en fecha; None si el texto no es una fecha válida."""

    try:
        return date.fromisoformat((value or "").strip())
    except ValueError:
        return None


def long_date(value: date) -> str:
    """Ejemplo: 'Viernes 4 de diciembre'."""
    return f"{WEEKDAYS[value.weekday()].capitalize()} {value.day} de {MONTHS[value.month - 1]}"


def short_date(value: date) -> str:
    """Ejemplo: '20 dic'."""
    return f"{value.day} {MONTHS_SHORT[value.month - 1].lower()}"


def month_short(value: date) -> str:
    return MONTHS_SHORT[value.month - 1]


def month_name(value: date) -> str:
    return f"{MONTHS[value.month - 1]} {value.year}"


def times_summary(times: list[time]) -> str:
    """Ejemplo: '8:00 y 20:00'."""

    labels = [f"{t.hour}:{t.minute:02d}" for t in sorted(times)]
    if not labels:
        return "Sin horario"
    if len(labels) == 1:
        return labels[0]
    return ", ".join(labels[:-1]) + " y " + labels[-1]


def days_summary(days: list[int]) -> str:
    """Ejemplo: 'lunes a viernes', 'todos los días' o 'lun, mié, vie'."""

    days = sorted(set(days))
    if not days or days == list(range(7)):
        return "todos los días"
    if days == list(range(5)):
        return "lunes a viernes"
    return ", ".join(WEEKDAYS[d][:3] for d in days)


def upcoming(appointments: list[Appointment], today: date) -> list[tuple[date, Appointment]]:
    """Citas desde hoy en adelante, ordenadas por fecha y hora."""

    dated = [(parse_date(a.date), a) for a in appointments]
    future = [(d, a) for d, a in dated if d is not None and d >= today]
    return sorted(future, key=lambda pair: (pair[0], pair[1].time))


def today() -> date:
    """Fecha local del equipo."""


    return datetime.now().astimezone().date()
