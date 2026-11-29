"""Run settings for the Pickett plot example.

Every default is the value used in the article's code, so ``python -m pickett_plot``
reproduces the article. Units: resistivity in ohm-m, porosity and water saturation as
fractions (0-1), Archie exponents dimensionless.
"""

from dataclasses import dataclass, field
from pathlib import Path

# Repository layout: this file is src/pickett_plot/config.py, so the root is two up.
REPO_ROOT = Path(__file__).resolve().parents[2]
OUTPUT_LOG = REPO_ROOT / "output.log"  # copy of every reported line, rewritten each run
DEFAULT_FIGURE_PATH = REPO_ROOT / "figures" / "pickett_plot.png"

PERCENT_PER_FRACTION = 100.0  # fraction -> percent for labels and the report


@dataclass(frozen=True)
class ArchieConfig:
    """Archie parameters: ``Rt = a * Rw / (phi**m * Sw**n)``.

    Attributes:
        rw_ohm_m: Formation water resistivity, ohm-m.
        a: Tortuosity factor (dimensionless).
        m: Cementation exponent (dimensionless).
        n: Saturation exponent (dimensionless).
    """

    rw_ohm_m: float = 0.03
    a: float = 1.0
    m: float = 2.0
    n: float = 2.0


@dataclass(frozen=True)
class IsolineConfig:
    """Resistivity grid and saturation values for the isosaturation lines.

    Attributes:
        rt_log10_min: log10 of the smallest grid resistivity (ohm-m).
        rt_log10_max: log10 of the largest grid resistivity (ohm-m).
        n_points: Number of log-spaced resistivity points.
        sw_values: Water saturations (fraction) drawn as isolines.
        phi_clip_min: Lower clip on isoline porosity (fraction).
        phi_clip_max: Upper clip on isoline porosity (fraction).
        phi_plot_min: Isoline points at or below this porosity (fraction) are not drawn.
        phi_plot_max: Isoline points at or above this porosity (fraction) are not drawn.
    """

    rt_log10_min: float = -1.0
    rt_log10_max: float = 3.0
    n_points: int = 300
    sw_values: tuple[float, ...] = (1.0, 0.8, 0.6, 0.4, 0.2)
    phi_clip_min: float = 0.001
    phi_clip_max: float = 0.5
    phi_plot_min: float = 0.01
    phi_plot_max: float = 0.45


@dataclass(frozen=True)
class ZoneSpec:
    """One synthetic log zone: uniform porosity, fixed Sw, lognormal resistivity scatter.

    Attributes:
        name: Zone label used in the legend and the report.
        phi_min: Lower bound of the uniform porosity draw (fraction).
        phi_max: Upper bound of the uniform porosity draw (fraction).
        sw: Water saturation (fraction) used to compute the zone's Archie resistivity.
        n_samples: Number of depth samples.
        rt_log_sigma: Standard deviation of the lognormal resistivity multiplier (natural log).
        marker: Matplotlib marker for the scatter.
    """

    name: str
    phi_min: float
    phi_max: float
    sw: float
    n_samples: int
    rt_log_sigma: float
    marker: str


def default_zones() -> tuple[ZoneSpec, ...]:
    """Return the article's three zones, in the order the article draws them.

    Returns:
        Pay, transition, and water zone specifications.
    """
    return (
        ZoneSpec("Pay zone", 0.12, 0.22, 0.25, 80, 0.3, "o"),
        ZoneSpec("Transition", 0.08, 0.18, 0.55, 60, 0.25, "s"),
        ZoneSpec("Water", 0.05, 0.20, 1.0, 80, 0.2, "^"),
    )


@dataclass(frozen=True)
class SampleConfig:
    """Synthetic well log settings.

    Attributes:
        seed: Seed for the legacy NumPy generator the article seeds with ``np.random.seed``.
        zones: Zones drawn in order from one random stream.
        water_zone: Name of the zone used to fit the water line.
        pay_zone: Name of the zone checked against the pay saturation window.
        pay_sw_min: Lower edge of the commercial-hydrocarbon Sw window (fraction).
        pay_sw_max: Upper edge of the commercial-hydrocarbon Sw window (fraction).
    """

    seed: int = 42
    zones: tuple[ZoneSpec, ...] = field(default_factory=default_zones)
    water_zone: str = "Water"
    pay_zone: str = "Pay zone"
    pay_sw_min: float = 0.2
    pay_sw_max: float = 0.4
