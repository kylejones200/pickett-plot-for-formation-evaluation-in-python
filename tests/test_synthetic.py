"""Tests for the seeded synthetic log samples and the report."""

import numpy as np
import pytest

from pickett_plot.config import ArchieConfig, SampleConfig
from pickett_plot.report import build_report
from pickett_plot.synthetic import find_zone, generate_log_samples


def test_zones_have_configured_sizes_and_porosity_bounds():
    zones = generate_log_samples(SampleConfig(), ArchieConfig())
    for zone in zones:
        assert len(zone.phi) == len(zone.rt) == zone.spec.n_samples
        assert zone.phi.min() >= zone.spec.phi_min
        assert zone.phi.max() <= zone.spec.phi_max
        assert (zone.rt > 0).all()


def test_same_seed_gives_same_samples_and_other_seed_differs():
    a = generate_log_samples(SampleConfig(seed=7), ArchieConfig())
    b = generate_log_samples(SampleConfig(seed=7), ArchieConfig())
    c = generate_log_samples(SampleConfig(seed=8), ArchieConfig())
    np.testing.assert_array_equal(a[0].rt, b[0].rt)
    assert not np.array_equal(a[0].rt, c[0].rt)


def test_find_zone_raises_for_unknown_name():
    with pytest.raises(KeyError):
        find_zone(generate_log_samples(SampleConfig(), ArchieConfig()), "Gas cap")


def test_report_zone_medians_track_the_generating_saturation():
    samples = SampleConfig()
    archie = ArchieConfig()
    report = build_report(generate_log_samples(samples, archie), samples, archie)
    for spec, summary in zip(samples.zones, report.zones, strict=True):
        assert summary.name == spec.name
        assert summary.sw_median == pytest.approx(spec.sw, rel=0.1)
    assert report.water_line.m == pytest.approx(archie.m, rel=0.1)
    assert report.water_line.rw_ohm_m == pytest.approx(archie.rw_ohm_m, rel=0.15)
    assert 0 < report.pay_in_window <= report.pay_total
