from typing import Any

import flet as ft

from ui import components as ui
from ui.layout import app_view, form_width
from ui.theme import is_dark


def app_settings_card(page: Any) -> ft.Container:
    """Opciones de la app (modo oscuro y notificaciones).

    Se usa en Configuración y también dentro de Perfil, porque en el celular
    Configuración no tiene botón propio en la barra inferior.
    """

    def toggle_theme(e):
        page.set_dark_mode(e.control.value)

    def toggle_notifications(e):
        page.notifier.enabled = e.control.value
        ui.notify(page, "Notificaciones " + ("activadas" if e.control.value else "desactivadas"), kind="info")

    dark_row, _ = ui.switch_row("Modo oscuro", is_dark(), toggle_theme)
    notif_row, _ = ui.switch_row("Notificaciones", page.notifier.enabled, toggle_notifications)
    return ui.card(
        ft.Column([dark_row, ft.Divider(height=1), notif_row], spacing=0),
        padding=ft.padding.symmetric(vertical=4),
    )


def settings_view(page: Any) -> ft.View:
    """Configuración de la app."""

    column = ft.Column(
        [
            ui.overline("Apariencia y avisos"),
            app_settings_card(page),
            ui.muted("Pronto habrá más opciones.", size=14),
        ],
        spacing=12,
        col=form_width(),
    )
    return app_view(
        page,
        "/settings",
        selected="configuracion",
        title="Configuración",
        body=[ft.ResponsiveRow([column])],
        back=page.show_user_profile,
    )
