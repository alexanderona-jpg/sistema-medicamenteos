"""Componentes visuales reutilizables (textos, tarjetas, botones, campos...).

Todos toman los colores de ``theme.colors()`` para respetar el modo activo.
Reglas de estilo: sin degradados y sin tarjetas con borde lateral de color.
"""

from collections.abc import Callable

import flet as ft

from ui.icons import icon
from ui.theme import FONT_BODY, FONT_BODY_STRONG, FONT_HEADING, colors

RADIUS_CARD = 14
RADIUS_CONTROL = 10
CONTROL_HEIGHT = 48

MONTHS_SHORT = ["ENE", "FEB", "MAR", "ABR", "MAY", "JUN", "JUL", "AGO", "SEP", "OCT", "NOV", "DIC"]
MONTHS = [
    "enero", "febrero", "marzo", "abril", "mayo", "junio",
    "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre",
]
WEEKDAYS = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
WEEKDAY_INITIALS = ["L", "M", "M", "J", "V", "S", "D"]


# --- Textos ---
def text(value: str, size: float = 15, color: str | None = None, strong: bool = False, **kwargs) -> ft.Text:
    return ft.Text(
        value,
        size=size,
        color=color or colors().text,
        font_family=FONT_BODY_STRONG if strong else FONT_BODY,
        **kwargs,
    )


def muted(value: str, size: float = 13, **kwargs) -> ft.Text:
    return text(value, size=size, color=colors().text_muted, **kwargs)


def heading(value: str, size: float = 26) -> ft.Text:
    return ft.Text(value, size=size, color=colors().text, font_family=FONT_HEADING)


def section_title(value: str) -> ft.Text:
    return heading(value, size=19)


def overline(value: str) -> ft.Text:
    """Título pequeño en mayúsculas para agrupar listas."""
    return text(value.upper(), size=12, color=colors().text_muted, strong=True, style=ft.TextStyle(letter_spacing=0.8))


# --- Contenedores ---
def card(content: ft.Control, padding: float = 16, on_click: Callable | None = None, selected: bool = False, **kwargs) -> ft.Container:
    c = colors()
    return ft.Container(
        content=content,
        padding=padding,
        bgcolor=c.surface,
        border=ft.border.all(2 if selected else 1, c.primary if selected else c.border),
        border_radius=RADIUS_CARD,
        on_click=on_click,
        ink=on_click is not None,
        **kwargs,
    )


def icon_tile(name: str, size: float = 44, muted_style: bool = False) -> ft.Container:
    """Cuadro de color suave con un ícono, para encabezar tarjetas."""

    c = colors()
    return ft.Container(
        content=icon(name, size=size * 0.48, color=c.text_muted if muted_style else c.primary),
        width=size,
        height=size,
        border_radius=12,
        bgcolor=c.surface_muted if muted_style else c.primary_soft,
        alignment=ft.alignment.center,
    )


def date_tile(month_short: str, day: str) -> ft.Container:
    c = colors()
    return ft.Container(
        content=ft.Column(
            [text(month_short, size=11, color=c.primary, strong=True), heading(day, size=18)],
            spacing=0,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            alignment=ft.MainAxisAlignment.CENTER,
        ),
        width=52,
        height=56,
        border_radius=12,
        bgcolor=c.primary_soft,
    )


def stat_card(label: str, value: str, col: dict | None = None) -> ft.Container:
    return card(
        ft.Column([muted(label, size=14), heading(value, size=26)], spacing=6),
        padding=18,
        col=col,
    )


def empty_state(icon_name: str, title: str, subtitle: str) -> ft.Container:
    c = colors()
    return card(
        ft.Column(
            [
                icon(icon_name, size=32, color=c.text_muted),
                text(title, size=16, strong=True, text_align=ft.TextAlign.CENTER),
                muted(subtitle, size=14, text_align=ft.TextAlign.CENTER),
            ],
            spacing=8,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        padding=32,
    )


# --- Chips de estado ---
def chip(label: str, kind: str = "neutral") -> ft.Container:
    c = colors()
    styles = {
        "success": (c.success_soft, c.success),
        "accent": (c.accent_soft, c.accent_text),
        "danger": (c.danger_soft, c.danger),
        "warning": (c.warning_soft, c.warning),
        "primary": (c.primary_soft, c.primary),
        "neutral": (c.surface_muted, c.text_muted),
    }
    bg, fg = styles[kind]
    return ft.Container(
        content=text(label, size=12, color=fg, strong=True),
        padding=ft.padding.symmetric(horizontal=10, vertical=4),
        border_radius=999,
        bgcolor=bg,
    )


# --- Botones ---
def button(
    label: str,
    on_click: Callable | None = None,
    kind: str = "primary",
    icon_name: str | None = None,
    expand: bool | int = False,
) -> ft.Control:
    """Botón con estilo de la app. kind: primary, secondary, danger o ghost."""

    c = colors()
    fg = {
        "primary": c.on_primary,
        "secondary": c.primary,
        "danger": c.danger,
        "ghost": c.primary,
    }[kind]
    bg = c.primary if kind == "primary" else (c.surface if kind in ("secondary", "danger") else None)
    side = {
        "secondary": ft.BorderSide(1.5, c.primary),
        "danger": ft.BorderSide(1.5, c.danger),
    }.get(kind)

    parts: list[ft.Control] = []
    if icon_name:
        parts.append(icon(icon_name, size=16, color=fg))
    parts.append(text(label, size=15, color=fg, strong=True))

    style = ft.ButtonStyle(
        bgcolor=bg,
        side=side,
        shape=ft.RoundedRectangleBorder(radius=RADIUS_CONTROL),
        padding=ft.padding.symmetric(horizontal=18, vertical=14),
        elevation=0,
    )
    content = ft.Row(parts, spacing=8, tight=True, alignment=ft.MainAxisAlignment.CENTER)
    if kind == "primary":
        return ft.FilledButton(content=content, style=style, on_click=on_click, expand=expand)
    if kind == "ghost":
        return ft.TextButton(content=content, style=style, on_click=on_click, expand=expand)
    return ft.OutlinedButton(content=content, style=style, on_click=on_click, expand=expand)


def icon_button(name: str, on_click: Callable | None, tooltip: str, color: str | None = None) -> ft.IconButton:
    return ft.IconButton(
        content=icon(name, size=18, color=color or colors().text),
        tooltip=tooltip,
        on_click=on_click,
        width=44,
        height=44,
    )


# --- Campos ---
def field(label: str, value: str | None = "", hint: str | None = None, multiline: bool = False, **kwargs) -> ft.TextField:
    c = colors()
    return ft.TextField(
        label=label,
        value=value or "",
        hint_text=hint,
        multiline=multiline,
        min_lines=3 if multiline else None,
        border_radius=RADIUS_CONTROL,
        border_color=c.border,
        focused_border_color=c.primary,
        focused_border_width=2,
        bgcolor=c.surface,
        filled=True,
        fill_color=c.surface,
        cursor_color=c.primary,
        text_style=ft.TextStyle(font_family=FONT_BODY, size=16, color=c.text),
        label_style=ft.TextStyle(font_family=FONT_BODY, color=c.text_muted),
        hint_style=ft.TextStyle(font_family=FONT_BODY, color=c.text_muted),
        content_padding=ft.padding.symmetric(horizontal=14, vertical=14),
        **kwargs,
    )


def switch_row(label: str, value: bool, on_change: Callable | None = None) -> tuple[ft.Container, ft.Switch]:
    """Fila con texto a la izquierda e interruptor a la derecha."""

    c = colors()
    control = ft.Switch(
        value=value,
        on_change=on_change,
        active_color=c.on_primary,
        active_track_color=c.primary,
        inactive_track_color=c.border,
    )
    row = ft.Container(
        content=ft.Row([text(label), control], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
        padding=ft.padding.symmetric(horizontal=16, vertical=4),
        height=56,
    )
    return row, control


class Segmented(ft.Container):
    """Selector de una opción entre varias (por ejemplo kg / lb)."""

    def __init__(self, options: list[tuple[str, str]], value: str, on_change: Callable | None = None):
        super().__init__()
        self.options = options
        self.value = value
        self.on_change_value = on_change
        self.padding = 4
        self.border_radius = 12
        self.bgcolor = colors().surface_muted
        self._render()

    def _select(self, key: str):
        self.value = key
        self._render()
        self.update()
        if self.on_change_value:
            self.on_change_value(key)

    def _render(self):
        c = colors()
        buttons = []
        for key, label in self.options:
            selected = key == self.value
            buttons.append(
                ft.Container(
                    content=text(label, size=14, strong=selected, color=c.text if selected else c.text_muted),
                    alignment=ft.alignment.center,
                    height=40,
                    expand=True,
                    border_radius=9,
                    bgcolor=c.surface if selected else None,
                    border=ft.border.all(1, c.border) if selected else None,
                    on_click=lambda e, k=key: self._select(k),
                )
            )
        self.content = ft.Row(buttons, spacing=0)


class DaySelector(ft.Row):
    """Botones L M M J V S D. ``value`` es la lista de días (0 = lunes)."""

    def __init__(self, selected: list[int]):
        super().__init__(spacing=6)
        self.value = sorted(set(selected))
        self._render()

    def _toggle(self, day: int):
        if day in self.value:
            self.value.remove(day)
        else:
            self.value = sorted(self.value + [day])
        self._render()
        self.update()

    def _render(self):
        c = colors()
        controls = []
        for day, initial in enumerate(WEEKDAY_INITIALS):
            on = day in self.value
            controls.append(
                ft.Container(
                    content=text(initial, size=14, strong=on, color=c.on_primary if on else c.text_muted),
                    alignment=ft.alignment.center,
                    height=44,
                    expand=True,
                    border_radius=999,
                    bgcolor=c.primary if on else c.surface,
                    border=None if on else ft.border.all(1, c.border),
                    tooltip=WEEKDAYS[day].capitalize(),
                    on_click=lambda e, d=day: self._toggle(d),
                )
            )
        self.controls = controls


# --- Mensajes ---
def notify(page: ft.Page, message: str, kind: str = "success") -> None:
    """Muestra un mensaje breve en la parte inferior."""

    c = colors()
    color = {"success": c.success, "danger": c.danger, "info": c.primary}.get(kind, c.primary)
    page.open(
        ft.SnackBar(
            content=ft.Row(
                [icon("check-circle-fill" if kind == "success" else "exclamation-circle", size=16, color=color),
                 text(message, color=c.background)],
                spacing=10,
            ),
            bgcolor=c.text,
            behavior=ft.SnackBarBehavior.FLOATING,
            shape=ft.RoundedRectangleBorder(radius=RADIUS_CONTROL),
        )
    )
