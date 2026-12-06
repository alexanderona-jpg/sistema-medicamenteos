import flet as ft

# Core plotting library - used for charts, analytics and visualisations.
import matplotlib

matplotlib.use("Agg")  # Use a non-GUI backend. Use Flet GUI only.
import base64
import io

import matplotlib.pyplot as plt

from ui import components as ui
from ui.layout import app_view
from ui.theme import colors
from ui_types.typed_page import TypedPage

# Colores de las series (en orden), tomados de la paleta.
SERIES_LIGHT = ["#0F766E", "#C2410C", "#1D4ED8", "#7C3AED", "#B45309"]
SERIES_DARK = ["#2DD4BF", "#FB923C", "#60A5FA", "#A78BFA", "#FBBF24"]


def fig_to_image(fig) -> ft.Image:
    """Convert Matplotlib figure into Flet Image."""

    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=120, bbox_inches="tight", facecolor=fig.get_facecolor())
    buf.seek(0)
    img_data = base64.b64encode(buf.read()).decode("utf-8")
    plt.close(fig)
    return ft.Image(src_base64=img_data, fit=ft.ImageFit.CONTAIN)


def _style_axes(fig, ax):
    """Aplica los colores de la app al gráfico (sin degradados)."""

    c = colors()
    fig.set_facecolor(c.surface)
    ax.set_facecolor(c.surface)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(c.border)
    ax.tick_params(colors=c.text_muted, labelsize=9)
    ax.grid(axis="y", color=c.divider, linewidth=1)
    ax.set_axisbelow(True)


def build_intake_time_series(page: TypedPage) -> tuple[ft.Image, int]:
    """Chart 1: Intake over time (Grouped by medication)."""

    c = colors()
    intake_logs = page.db.intake_logs.get_all()
    medications = {m.id: m for m in page.db.medications.get_all()}

    # Group logs by medication.
    grouped: dict[str, dict[str, list]] = {}
    for log in intake_logs:
        med = medications.get(log.medication_id)
        if med is None:
            # Skip if medication is unknown.
            continue
        data = grouped.setdefault(med.id, {"name": med.name, "times": [], "amounts": []})
        data["times"].append(log.taken_time)
        data["amounts"].append(log.amount_taken)

    fig, ax = plt.subplots(figsize=(8, 4))
    _style_axes(fig, ax)

    if not grouped:
        ax.text(0.5, 0.5, "Aún no hay tomas registradas", ha="center", va="center", fontsize=13, color=c.text_muted)
        ax.set_axis_off()
        return fig_to_image(fig), 0

    palette = SERIES_DARK if c.background == "#0E1716" else SERIES_LIGHT
    for i, data in enumerate(grouped.values()):
        ax.plot(data["times"], data["amounts"], marker="o", linewidth=2, color=palette[i % len(palette)], label=data["name"])

    ax.set_xlabel("Fecha", color=c.text_muted)
    ax.set_ylabel("Cantidad tomada", color=c.text_muted)
    legend = ax.legend(frameon=False)
    for t in legend.get_texts():
        t.set_color(c.text)
    fig.autofmt_xdate()

    return fig_to_image(fig), sum(len(d["times"]) for d in grouped.values())


def analytics_view(page: TypedPage) -> ft.View:
    """Main chart/analytics view"""

    chart, total = build_intake_time_series(page)

    return app_view(
        page,
        "/analytics",
        selected="analisis",
        title="Análisis",
        subtitle="Basado en tu registro de tomas",
        body=[
            ft.ResponsiveRow([ui.stat_card("Tomas registradas", str(total), col={"xs": 6, "md": 3})], spacing=12),
            ui.card(
                ft.Column([ui.section_title("Tomas de medicamentos en el tiempo"), chart], spacing=12),
                padding=18,
            ),
        ],
    )
