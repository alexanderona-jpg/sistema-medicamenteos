"""Formulario de medicamento, compartido por las pantallas de agregar y editar."""

from collections.abc import Callable

import flet as ft

from models.medication import Medication
from ui import components as ui
from ui.layout import form_width


class MedicationForm:
    """Campos del formulario y conversión a ``Medication``."""

    def __init__(self, med: Medication | None = None):
        self.name = ui.field("Nombre del medicamento", med.name if med else "")
        self.dosage = ui.field("Dosis", med.dosage if med else "", hint="Ejemplo: 400 mg")
        self.description = ui.field("Descripción / instrucciones", med.description if med else "", multiline=True)
        self.notes = ui.field("Notas", med.notes if med else "", multiline=True)
        self.active_row, self.active = ui.switch_row("Medicamento activo", med.is_active if med else True)

    def controls(self, extra: list[ft.Control] | None = None) -> list[ft.Control]:
        """Campos ordenados en una columna de ancho cómodo."""

        fields = ft.Column(
            [
                self.name,
                self.dosage,
                self.description,
                self.notes,
                ui.card(self.active_row, padding=0),
                *(extra or []),
            ],
            spacing=14,
            col=form_width(),
        )
        return [ft.ResponsiveRow([fields])]

    def to_medication(self, **kwargs) -> Medication:
        return Medication(
            name=self.name.value or "",
            description=self.description.value or "",
            dosage=self.dosage.value or "",
            notes=self.notes.value or "",
            is_active=self.active.value,
            **kwargs,
        )


def save_bar(on_cancel: Callable, on_save: Callable, save_label: str = "Guardar") -> ft.Row:
    """Botones fijos de abajo: Cancelar y Guardar."""

    return ft.Row(
        [
            ui.button("Cancelar", lambda e: on_cancel(), kind="secondary", expand=1),
            ui.button(save_label, on_save, icon_name="check-lg", expand=2),
        ],
        spacing=12,
    )
