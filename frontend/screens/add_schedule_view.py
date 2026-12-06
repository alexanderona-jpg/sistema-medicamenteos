import flet as ft

from screens.medication_form import save_bar
from screens.schedule_form import ScheduleForm
from ui import components as ui
from ui.layout import app_view


def add_schedule_view(page, med_id: str) -> ft.View:
    """Crear el horario de un medicamento."""

    form = ScheduleForm(med_id)

    def back():
        page.show_edit_medication(med_id)

    def save_schedule(e):
        page.schedule_repo.add(form.to_schedule())
        back()
        ui.notify(page, "Horario creado")

    return app_view(
        page,
        "/add_schedule",
        selected="medicamentos",
        title="Agregar horario",
        back=back,
        body=form.controls(),
        bottom_bar=save_bar(back, save_schedule, "Crear horario"),
    )
