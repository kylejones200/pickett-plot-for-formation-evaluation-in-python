"""Seeded synthetic well log samples (porosity, resistivity) for three zones."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from pickett_plot.config import ArchieConfig, SampleConfig, ZoneSpec

LOGNORMAL_MEAN = 0.0  # mean of log(multiplier): scatter is centred on the Archie value


@dataclass(frozen=True)
class ZoneSamples:
    """Depth samples drawn for one zone.

    Attributes:
        spec: The zone's settings.
        phi: Porosity, fraction.
        rt: True resistivity, ohm-m.
    """

    spec: ZoneSpec
    phi: np.ndarray
    rt: np.ndarray


def draw_zone(rng: np.random.RandomState, spec: ZoneSpec, archie: ArchieConfig) -> ZoneSamples:
    """Draw one zone: uniform porosity, Archie resistivity, lognormal scatter.

    Args:
        rng: Legacy NumPy generator, shared across zones so the draw order matches the article.
        spec: Zone settings.
        archie: Archie parameters used to compute the noiseless resistivity.

    Returns:
        The zone's samples.
    """
    phi = rng.uniform(spec.phi_min, spec.phi_max, spec.n_samples)
    rt_archie = archie.a * archie.rw_ohm_m / (phi**archie.m * spec.sw**archie.n)
    rt = rt_archie * rng.lognormal(LOGNORMAL_MEAN, spec.rt_log_sigma, spec.n_samples)
    return ZoneSamples(spec=spec, phi=phi, rt=rt)


def generate_log_samples(samples: SampleConfig, archie: ArchieConfig) -> list[ZoneSamples]:
    """Generate every zone from one seeded stream.

    ``RandomState(seed)`` gives the same numbers as the article's ``np.random.seed(seed)``
    followed by ``np.random.uniform`` / ``np.random.lognormal`` calls.

    Args:
        samples: Seed and zone list.
        archie: Archie parameters.

    Returns:
        One :class:`ZoneSamples` per zone, in configuration order.
    """
    rng = np.random.RandomState(samples.seed)
    return [draw_zone(rng, spec, archie) for spec in samples.zones]


def find_zone(zones: list[ZoneSamples], name: str) -> ZoneSamples:
    """Return the zone with the given name.

    Args:
        zones: Generated zones.
        name: Zone name to look up.

    Returns:
        The matching zone.

    Raises:
        KeyError: If no zone has that name.
    """
    for zone in zones:
        if zone.spec.name == name:
            return zone
    raise KeyError(name)
