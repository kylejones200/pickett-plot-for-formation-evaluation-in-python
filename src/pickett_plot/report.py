"""Numbers the article reads off the Pickett plot: zone saturations and the water-line fit."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from pickett_plot.archie import WaterLineFit, compute_water_saturation, fit_water_line
from pickett_plot.config import ArchieConfig, SampleConfig
from pickett_plot.synthetic import ZoneSamples, find_zone


@dataclass(frozen=True)
class ZoneSummary:
    """Archie water saturation statistics for one zone.

    Attributes:
        name: Zone name.
        n_samples: Number of depth samples.
        sw_median: Median water saturation, fraction.
        sw_min: Smallest water saturation, fraction.
        sw_max: Largest water saturation, fraction.
    """

    name: str
    n_samples: int
    sw_median: float
    sw_min: float
    sw_max: float


@dataclass(frozen=True)
class PickettReport:
    """Everything the CLI reports.

    Attributes:
        zones: Per-zone saturation summary.
        water_line: Fit through the water zone.
        pay_in_window: Pay samples with Sw inside the commercial window.
        pay_total: Pay samples in total.
    """

    zones: list[ZoneSummary]
    water_line: WaterLineFit
    pay_in_window: int
    pay_total: int


def summarize_zone(zone: ZoneSamples, archie: ArchieConfig) -> ZoneSummary:
    """Compute Archie water saturation for every sample of a zone and summarize it.

    Args:
        zone: The zone's samples.
        archie: Archie parameters.

    Returns:
        Median and range of Sw.
    """
    sw = compute_water_saturation(zone.rt, zone.phi, archie)
    return ZoneSummary(
        name=zone.spec.name,
        n_samples=len(sw),
        sw_median=float(np.median(sw)),
        sw_min=float(sw.min()),
        sw_max=float(sw.max()),
    )


def count_in_sw_window(zone: ZoneSamples, archie: ArchieConfig, low: float, high: float) -> int:
    """Count samples whose Archie Sw lies in ``[low, high]``.

    Args:
        zone: The zone's samples.
        archie: Archie parameters.
        low: Lower Sw bound, fraction.
        high: Upper Sw bound, fraction.

    Returns:
        Number of samples inside the window.
    """
    sw = compute_water_saturation(zone.rt, zone.phi, archie)
    return int(np.count_nonzero((sw >= low) & (sw <= high)))


def build_report(
    zones: list[ZoneSamples], samples: SampleConfig, archie: ArchieConfig
) -> PickettReport:
    """Summarize every zone, fit the water line, and count pay candidates.

    Args:
        zones: Generated zones.
        samples: Zone names for the water and pay checks, and the pay Sw window.
        archie: Archie parameters.

    Returns:
        The report.
    """
    water = find_zone(zones, samples.water_zone)
    pay = find_zone(zones, samples.pay_zone)
    return PickettReport(
        zones=[summarize_zone(zone, archie) for zone in zones],
        water_line=fit_water_line(water.rt, water.phi, archie.a),
        pay_in_window=count_in_sw_window(pay, archie, samples.pay_sw_min, samples.pay_sw_max),
        pay_total=len(pay.phi),
    )
