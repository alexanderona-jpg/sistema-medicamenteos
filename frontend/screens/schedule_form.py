"""Formulario de horario, compartido por las pantallas de agregar y editar."""

from datetime import UTC, date, datetime, time

import flet as ft

from models.schedule import Schedule
from ui import components as ui
from ui.layout import form_width

# Valores que acepta el backend y el texto que ve el usuario.
FREQUENCY_OPTIONS = [("daily", "Diaria"), ("weekly", "Semanal"), ("custom", "Personalizada")]


class ScheduleForm:
    """Campos del horario y conversión a ``Schedule``."""

    def __init__(self, med_id: str, sched: Schedule | None = None):
        self.med_id = med_id
        self.sched = sched
        today = datetime.now(UTC).date().isoformat()

        self.times = ui.field(
            "Horas",
            ", ".join(t.strftime("%H:%M") for t in sched.times) if sched else "",
            hint="Ejemplo: 08:00, 20:00",
        )
        self.frequency = ui.Segmented(FREQUENCY_OPTIONS, sched.frequency if sched else "daily")
        self.days = ui.DaySelector(sched.days_of_week if sched else [])
        self.start = ui.field("Fecha de inicio (AAAA-MM-DD)", sched.start_date.isoformat() if sched else today)
        self.end = ui.field(
            "Fecha de fin (opcional, AAAA-MM-DD)",
            sched.end_date.isoformat() if sched and sched.end_date else "",
        )
        self.active_row, self.active = ui.switch_row("Horario activo", sched.is_active if sched else True)

    def controls(self) -> list[ft.Control]:
        column = ft.Column(
            [
                self.times,
                ft.Column([ui.text("Frecuencia", size=14, strong=True), self.frequency], spacing=6),
                ft.Column([ui.text("Días de la semana", size=14, strong=True), self.days], spacing=6),
                ft.ResponsiveRow(
                    [ft.Container(self.start, col={"xs": 12, "sm": 6}), ft.Container(self.end, col={"xs": 12, "sm": 6})],
                    spacing=12,
                    run_spacing=14,
                ),
                ui.card(self.active_row, padding=0),
            ],
            spacing=16,
            col=form_width(),
        )
        return [ft.ResponsiveRow([column])]

    def to_schedule(self) -> Schedule:
        """Lee los campos y arma el horario (mismas reglas que la versión original)."""

        parsed_times = []
        for t in (self.times.value or "").split(","):
            t = t.strip()
            if t:
                hour, minute = map(int, t.split(":"))
                parsed_times.append(time(hour, minute))

        start_raw = (self.start.value or "").strip()
        start_dt = date.fromisoformat(start_raw) if start_raw else datetime.now(UTC).date()
        end_raw = (self.end.value or "").strip()
        end_dt = date.fromisoformat(end_raw) if end_raw else None

        return Schedule(
            id=self.sched.id if self.sched else "",  # el backend asigna el id de los nuevos
            medication_id=self.med_id,
            times=parsed_times,
            days_of_week=list(self.days.value),
            frequency=self.frequency.value or "daily",
            start_date=start_dt,
            end_date=end_dt,
            is_active=self.active.value,
            created_at=self.sched.created_at if self.sched else datetime.now(UTC),
        )
