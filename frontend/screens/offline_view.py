import flet as ft

from ui import components as ui
from ui.icons import icon
from ui.theme import colors


def offline_view(page, on_retry=None) -> ft.View:
    """Pantalla que se muestra cuando la app no logra conectarse con la API."""

    c = colors()
    return ft.View(
        route="/offline",
        bgcolor=c.background,
        vertical_alignment=ft.MainAxisAlignment.CENTER,
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        controls=[
            ft.Container(
                width=420,
                padding=24,
                content=ui.card(
                    ft.Column(
                        [
                            icon("wifi-off", size=36, color=c.danger),
                            ui.heading("No se pudo conectar con el servidor", size=22),
                            ui.muted(
                                f"Verifica que la API esté encendida en {page.db.base_url}. "
                                "Desde la carpeta backend: python -m uv run uvicorn main:app --reload",
                                size=15,
                                text_align=ft.TextAlign.CENTER,
                                selectable=True,
                            ),
                            ui.button("Reintentar", lambda e: on_retry(), icon_name="arrow-counterclockwise")
                            if on_retry
                            else ft.Container(),
                        ],
                        spacing=12,
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                    padding=28,
                ),
            )
        ],
    )
