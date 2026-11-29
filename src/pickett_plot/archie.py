"""Archie equation: isosaturation lines, water saturation, and the graphical water-line fit."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from pickett_plot.config import ArchieConfig, IsolineConfig


@dataclass(frozen=True)
class WaterLineFit:
    """Least-squares water line: ``log10 Rt = log10(a*Rw) + slope * log10 phi``.

    Attributes:
        slope: d log10(Rt) / d log10(phi); equals ``-m`` for Archie rock.
        m: Cementation exponent implied by the slope (``-slope``).
        rw_ohm_m: Water resistivity read at phi = 1 and divided by ``a``, ohm-m.
    """

    slope: float
    m: float
    rw_ohm_m: float


def build_resistivity_grid(isolines: IsolineConfig) -> np.ndarray:
    """Build the log-spaced resistivity grid for the isolines.

    Args:
        isolines: Grid limits and size.

    Returns:
        Resistivity values, ohm-m.
    """
    return np.logspace(isolines.rt_log10_min, isolines.rt_log10_max, isolines.n_points)


def compute_isoline_porosity(
    rt: np.ndarray, sw: float, archie: ArchieConfig, isolines: IsolineConfig
) -> np.ndarray:
    """Solve Archie for porosity at constant water saturation.

    Args:
        rt: True resistivity, ohm-m.
        sw: Water saturation, fraction.
        archie: Archie parameters.
        isolines: Porosity clip limits.

    Returns:
        Porosity (fraction) on the ``sw`` isoline, clipped to the configured range.
    """
    phi = (archie.a * archie.rw_ohm_m / (rt * sw**archie.n)) ** (1.0 / archie.m)
    return np.clip(phi, isolines.phi_clip_min, isolines.phi_clip_max)


def select_visible_isoline(
    rt: np.ndarray, phi: np.ndarray, isolines: IsolineConfig
) -> tuple[np.ndarray, np.ndarray]:
    """Keep the isoline points inside the plotted porosity window.

    Args:
        rt: Resistivity grid, ohm-m.
        phi: Isoline porosity, fraction.
        isolines: Plot window limits.

    Returns:
        The ``(rt, phi)`` points strictly inside the window.
    """
    mask = (phi > isolines.phi_plot_min) & (phi < isolines.phi_plot_max)
    return rt[mask], phi[mask]


def compute_water_saturation(rt: np.ndarray, phi: np.ndarray, archie: ArchieConfig) -> np.ndarray:
    """Solve Archie for water saturation.

    Args:
        rt: True resistivity, ohm-m.
        phi: Porosity, fraction.
        archie: Archie parameters.

    Returns:
        Water saturation, fraction (not clipped, so values above 1 flag Rw or phi errors).
    """
    return (archie.a * archie.rw_ohm_m / (phi**archie.m * rt)) ** (1.0 / archie.n)


def fit_water_line(rt: np.ndarray, phi: np.ndarray, a: float) -> WaterLineFit:
    """Fit the water line and read m and Rw from it, as the article does graphically.

    Args:
        rt: Resistivity of water-bearing samples, ohm-m.
        phi: Porosity of the same samples, fraction.
        a: Tortuosity factor used to turn the phi = 1 intercept (a*Rw) into Rw.

    Returns:
        Slope, implied m, and implied Rw.
    """
    slope, intercept = np.polyfit(np.log10(phi), np.log10(rt), deg=1)
    return WaterLineFit(slope=float(slope), m=float(-slope), rw_ohm_m=float(10**intercept / a))
