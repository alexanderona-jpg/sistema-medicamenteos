import flet as ft

from ui import components as ui
from ui.formatting import days_summary, times_summary
from ui.icons import icon
from ui.layout import Fab, app_view
from ui.theme import colors
from ui_types.typed_page import TypedPage


def medication_card(med, on_click) -> ft.Container:
    """Tarjeta de un medicamento: ícono, nombre, dosis, horario y estado."""

    schedules = [s for s in med.schedule if s.is_active]
    if schedules:
        when = f"{times_summary(schedules[0].times)} · {days_summary(schedules[0].days_of_week)}"
    else:
        when = "Sin horario"

    return ui.card(
        ft.Row(
            [
                ui.icon_tile("capsule", muted_style=not med.is_active),
                ft.Column(
                    [
                        ui.text(med.name, size=16, strong=True, color=None if med.is_active else colors().text_muted),
                        ui.muted(f"{med.dosage} · {when}" if med.dosage else when),
                        ft.Row([ui.chip("Activo", "success") if med.is_active else ui.chip("Inactivo")]),
                    ],
                    spacing=4,
                    expand=True,
                ),
                icon("chevron-right", size=16, color=colors().text_muted),
            ],
            spacing=12,
        ),
        padding=14,
        on_click=on_click,
        col={"xs": 12, "md": 6, "xl": 4},
    )


def medications_view(page: TypedPage) -> ft.View:
    """Lista de medicamentos."""

    meds = page.medication_repo.get_all()
    # Primero los activos, luego por nombre.
    meds.sort(key=lambda m: (not m.is_active, m.name.lower()))

    if meds:
        body = [
            ft.ResponsiveRow(
                [medication_card(med, lambda e, m=med: page.show_edit_medication(m.id)) for med in meds],
                spacing=12,
                run_spacing=12,
            )
        ]
    else:
        body = [ui.empty_state("capsule", "Aún no has agregado medicamentos", "Usa el botón Agregar para registrar el primero.")]

    active = sum(1 for m in meds if m.is_active)
    return app_view(
        page,
        "/medications",
        selected="medicamentos",
        title="Medicamentos",
        subtitle=f"{active} activos de {len(meds)}" if meds else None,
        body=body,
        fab=Fab("Agregar medicamento", page.show_add_medication),
    )
