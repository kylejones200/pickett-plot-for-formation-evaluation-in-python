"""Tests for the Archie helpers."""

import numpy as np
import pytest

from pickett_plot.archie import (
    build_resistivity_grid,
    compute_isoline_porosity,
    compute_water_saturation,
    fit_water_line,
    select_visible_isoline,
)
from pickett_plot.config import ArchieConfig, IsolineConfig


def test_isoline_points_have_the_isoline_saturation():
    archie = ArchieConfig()
    isolines = IsolineConfig()
    rt, phi = select_visible_isoline(
        build_resistivity_grid(isolines),
        compute_isoline_porosity(build_resistivity_grid(isolines), 0.4, archie, isolines),
        isolines,
    )
    assert len(rt) > 0
    np.testing.assert_allclose(compute_water_saturation(rt, phi, archie), 0.4, rtol=1e-12)


def test_isoline_porosity_is_clipped():
    isolines = IsolineConfig()
    phi = compute_isoline_porosity(np.array([1e-6, 1e9]), 1.0, ArchieConfig(), isolines)
    assert phi.tolist() == [isolines.phi_clip_max, isolines.phi_clip_min]


def test_water_saturation_at_unit_porosity_and_rt_equal_rw_is_one():
    # Rt = a*Rw at phi = 1 is the article's graphical Rw reading.
    archie = ArchieConfig(rw_ohm_m=0.05, a=1.0)
    sw = compute_water_saturation(np.array([0.05]), np.array([1.0]), archie)
    assert sw[0] == pytest.approx(1.0)


def test_fit_water_line_recovers_m_and_rw_from_exact_archie_points():
    archie = ArchieConfig(rw_ohm_m=0.04, a=0.62, m=1.8)
    phi = np.linspace(0.05, 0.3, 20)
    rt = archie.a * archie.rw_ohm_m / phi**archie.m
    fit = fit_water_line(rt, phi, archie.a)
    assert fit.slope == pytest.approx(-1.8)
    assert fit.m == pytest.approx(1.8)
    assert fit.rw_ohm_m == pytest.approx(0.04)
