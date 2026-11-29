"""Pickett plot figure (shared article style)."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt

from pickett_plot.archie import (
    build_resistivity_grid,
    compute_isoline_porosity,
    select_visible_isoline,
)
from pickett_plot.config import (
    PERCENT_PER_FRACTION,
    ArchieConfig,
    IsolineConfig,
)
from pickett_plot.synthetic import ZoneSamples

STYLE_PATH = Path(__file__).with_name("article.mplstyle")
FIGURE_SIZE_INCHES = (8.0, 8.0)  # square, as in the article
ISOLINE_WIDTH_POINTS = 0.8
ISOLINE_ALPHA = 0.6
ISOLINE_LABEL_FONT_SIZE = 8
ISOLINE_LABEL_ROTATION_DEG = 90
PHI_AXIS_MAX = 1.0  # porosity fraction; headroom above the isolines for their labels
SCATTER_SIZE_POINTS = 10
SCATTER_ZORDER = 5  # points sit above the isolines


def plot_pickett(
    zones: list[ZoneSamples],
    archie: ArchieConfig,
    isolines: IsolineConfig,
    path: Path | str,
) -> Path:
    """Draw isosaturation lines and the zone samples on log-log axes.

    Args:
        zones: Synthetic samples per zone.
        archie: Archie parameters for the isolines.
        isolines: Grid, saturation values, and plot window.
        path: Output image path; parent folders are created.

    Returns:
        The path written.
    """
    plt.style.use(STYLE_PATH)
    fig, ax = plt.subplots(figsize=FIGURE_SIZE_INCHES)
    ax.set_xscale("log")
    ax.set_yscale("log")

    rt_grid = build_resistivity_grid(isolines)
    for sw in isolines.sw_values:
        phi_line = compute_isoline_porosity(rt_grid, sw, archie, isolines)
        rt_visible, phi_visible = select_visible_isoline(rt_grid, phi_line, isolines)
        ax.plot(
            rt_visible,
            phi_visible,
            color="black",
            linestyle="-",
            linewidth=ISOLINE_WIDTH_POINTS,
            alpha=ISOLINE_ALPHA,
        )
        # Label the high-porosity end (as published); vertical text keeps neighbours apart.
        ax.text(
            rt_visible[0],
            phi_visible[0],
            f"Sw = {int(sw * PERCENT_PER_FRACTION)}%",
            fontsize=ISOLINE_LABEL_FONT_SIZE,
            rotation=ISOLINE_LABEL_ROTATION_DEG,
            horizontalalignment="center",
            verticalalignment="bottom",
        )

    for zone in zones:
        ax.scatter(
            zone.rt,
            zone.phi,
            s=SCATTER_SIZE_POINTS,
            marker=zone.spec.marker,
            label=zone.spec.name,
            zorder=SCATTER_ZORDER,
        )
    ax.set_ylim(top=PHI_AXIS_MAX)
    ax.set_xlabel("Rt (ohm·m)")
    ax.set_ylabel("Porosity (fraction)")
    ax.legend()
    fig.tight_layout()

    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path)
    plt.close(fig)
    return path
