"""Colores, tipografías y tema de la app (modo claro y oscuro).

Las pantallas leen los colores con ``colors()``; así, al cambiar de modo,
basta con volver a dibujar la pantalla actual.
"""

from dataclasses import dataclass

import flet as ft

# Archivos dentro de assets/ (ver main.py: ft.app(..., assets_dir="assets")).
FONTS = {
    "Inter": "fonts/Inter-Regular.ttf",
    "Inter SemiBold": "fonts/Inter-SemiBold.ttf",
    "Jakarta": "fonts/PlusJakartaSans-Bold.ttf",
    "bootstrap-icons": "fonts/bootstrap-icons.ttf",
}

FONT_BODY = "Inter"
FONT_BODY_STRONG = "Inter SemiBold"
FONT_HEADING = "Jakarta"

# Anchos a partir de los cuales cambia la navegación.
TABLET_MIN_WIDTH = 600
DESKTOP_MIN_WIDTH = 1024


@dataclass(frozen=True)
class Palette:
    primary: str
    primary_dark: str
    primary_soft: str
    on_primary: str
    accent: str
    accent_soft: str
    accent_text: str
    background: str
    surface: str
    surface_muted: str
    border: str
    divider: str
    text: str
    text_muted: str
    success: str
    success_soft: str
    warning: str
    warning_soft: str
    danger: str
    danger_soft: str


LIGHT = Palette(
    primary="#0F766E",
    primary_dark="#115E59",
    primary_soft="#E3F2EF",
    on_primary="#FFFFFF",
    accent="#C2410C",
    accent_soft="#FFF1E8",
    accent_text="#9A3412",
    background="#F6F8F7",
    surface="#FFFFFF",
    surface_muted="#EEF1F0",
    border="#DDE5E2",
    divider="#EEF1F0",
    text="#12211F",
    text_muted="#5B6B68",
    success="#15803D",
    success_soft="#E8F5EC",
    warning="#B45309",
    warning_soft="#FEF3E2",
    danger="#B91C1C",
    danger_soft="#FDECEC",
)

DARK = Palette(
    primary="#2DD4BF",
    primary_dark="#5EEAD4",
    primary_soft="#123A36",
    on_primary="#0E1716",
    accent="#FB923C",
    accent_soft="#3A2414",
    accent_text="#FDBA74",
    background="#0E1716",
    surface="#16211F",
    surface_muted="#1E2B28",
    border="#26332F",
    divider="#1E2B28",
    text="#E6EFEC",
    text_muted="#9FB1AC",
    success="#4ADE80",
    success_soft="#123323",
    warning="#FBBF24",
    warning_soft="#3A2C0E",
    danger="#F87171",
    danger_soft="#3B1717",
)

_current = LIGHT


def colors() -> Palette:
    """Paleta del modo activo."""
    return _current


def is_dark() -> bool:
    return _current is DARK


def build_theme(palette: Palette) -> ft.Theme:
    """Tema de Flet para los controles nativos (campos, interruptores, menús)."""

    return ft.Theme(
        font_family=FONT_BODY,
        color_scheme=ft.ColorScheme(
            primary=palette.primary,
            on_primary=palette.on_primary,
            secondary=palette.accent,
            surface=palette.surface,
            on_surface=palette.text,
            on_surface_variant=palette.text_muted,
            outline=palette.border,
            error=palette.danger,
        ),
        scaffold_bgcolor=palette.background,
    )


def apply(page: ft.Page, dark: bool) -> None:
    """Activa el modo claro u oscuro en la página."""

    global _current
    _current = DARK if dark else LIGHT
    page.theme_mode = ft.ThemeMode.DARK if dark else ft.ThemeMode.LIGHT
    page.bgcolor = _current.background


def setup(page: ft.Page) -> None:
    """Registra fuentes y temas. Se llama una vez al iniciar la app."""

    page.fonts = FONTS
    page.theme = build_theme(LIGHT)
    page.dark_theme = build_theme(DARK)
    apply(page, dark=False)
