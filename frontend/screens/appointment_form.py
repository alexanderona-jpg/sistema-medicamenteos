"""Formulario de cita, compartido por las pantallas de agregar y editar."""

import flet as ft

from models.appointment import Appointment
from ui import components as ui
from ui.layout import form_width


class AppointmentForm:
    """Campos de la cita y conversión a ``Appointment``."""

    def __init__(self, appt: Appointment | None = None):
        self.title = ui.field("Título de la cita", appt.title if appt else "", hint="Ejemplo: Control con cardiología")
        self.date = ui.field("Fecha (AAAA-MM-DD)", appt.date if appt else "")
        self.time = ui.field("Hora (HH:MM)", appt.time if appt else "")
        self.location = ui.field("Lugar", appt.location if appt else "")
        self.notes = ui.field("Notas", appt.notes if appt else "", multiline=True)

    def controls(self) -> list[ft.Control]:
        column = ft.Column(
            [
                self.title,
                ft.ResponsiveRow(
                    [ft.Container(self.date, col={"xs": 12, "sm": 6}), ft.Container(self.time, col={"xs": 12, "sm": 6})],
                    spacing=12,
                    run_spacing=14,
                ),
                self.location,
                self.notes,
            ],
            spacing=14,
            col=form_width(),
        )
        return [ft.ResponsiveRow([column])]

    def fill(self, appt: Appointment) -> Appointment:
        """Copia los valores de los campos en ``appt``."""

        appt.title = self.title.value or ""
        appt.date = self.date.value or ""
        appt.time = self.time.value or ""
        appt.location = self.location.value or ""
        appt.notes = self.notes.value
        return appt
