from datetime import date
from itertools import groupby

import flet as ft

from ui import components as ui
from ui.formatting import month_name, month_short, parse_date
from ui.formatting import today as local_today
from ui.icons import icon
from ui.layout import Fab, app_view
from ui.theme import colors
from ui_types.typed_page import TypedPage


def appointment_card(page, appt, day: date | None, past: bool = False) -> ft.Container:
    """Tarjeta de una cita: fecha, título, hora, lugar y acciones."""

    c = colors()
    details = [ui.text(appt.title, size=16, strong=True, color=c.text_muted if past else None)]
    if appt.time:
        details.append(ft.Row([icon("clock", size=13, color=c.text_muted), ui.muted(appt.time)], spacing=6))
    if appt.location:
        details.append(ft.Row([icon("geo-alt", size=13, color=c.text_muted), ui.muted(appt.location)], spacing=6))

    tile = ui.date_tile(month_short(day), f"{day.day:02d}") if day else ui.icon_tile("calendar-event", size=52)
    return ui.card(
        ft.Row(
            [
                tile,
                ft.Column(details, spacing=4, expand=True),
                ui.icon_button("pencil", lambda e: page.show_edit_appointment(appt.id), "Editar"),
            ],
            spacing=14,
            vertical_alignment=ft.CrossAxisAlignment.START,
        ),
        padding=14,
        on_click=lambda e: page.show_edit_appointment(appt.id),
        col={"xs": 12, "lg": 6},
    )


def appointments_view(page: TypedPage) -> ft.View:
    """Lista de citas: próximas agrupadas por mes y luego las pasadas."""

    today = local_today()
    appts = [(parse_date(a.date), a) for a in page.appointment_repo.get_all()]

    future = sorted([(d, a) for d, a in appts if d and d >= today], key=lambda p: (p[0], p[1].time))
    past = sorted([(d, a) for d, a in appts if d and d < today], key=lambda p: (p[0], p[1].time), reverse=True)
    undated = [a for d, a in appts if d is None]

    body: list[ft.Control] = []
    for _, group in groupby(future, key=lambda p: (p[0].year, p[0].month)):
        group = list(group)
        body.append(ui.overline(month_name(group[0][0])))
        body.append(ft.ResponsiveRow([appointment_card(page, a, d) for d, a in group], spacing=12, run_spacing=12))
    if undated:
        body.append(ui.overline("Sin fecha válida"))
        body.append(ft.ResponsiveRow([appointment_card(page, a, None) for a in undated], spacing=12, run_spacing=12))
    if past:
        body.append(ui.overline("Pasadas"))
        body.append(ft.ResponsiveRow([appointment_card(page, a, d, past=True) for d, a in past], spacing=12, run_spacing=12))
    if not body:
        body = [ui.empty_state("calendar3", "Aún no tienes citas programadas", "Usa el botón Agregar para agendar la primera.")]

    return app_view(
        page,
        "/appointments",
        selected="citas",
        title="Citas",
        subtitle=f"{len(future)} próximas" if appts else None,
        body=body,
        fab=Fab("Agregar cita", page.show_add_appointment),
    )
