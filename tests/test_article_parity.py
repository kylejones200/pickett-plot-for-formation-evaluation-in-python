"""Parity: the article's published code fences and the package give the same arrays."""

import re
from pathlib import Path

import matplotlib
import matplotlib.pyplot as plt
import numpy as np
import pytest

from pickett_plot.archie import (
    build_resistivity_grid,
    compute_isoline_porosity,
    select_visible_isoline,
)
from pickett_plot.config import ArchieConfig, IsolineConfig, SampleConfig
from pickett_plot.synthetic import generate_log_samples

ARTICLE = Path(__file__).resolve().parents[1] / "article.md"


@pytest.fixture(scope="module")
def article_namespace() -> dict:
    """Execute every python fence of article.md in one namespace, as a reader would."""
    blocks = re.findall(r"```python\n(.*?)```", ARTICLE.read_text(encoding="utf-8"), re.S)
    matplotlib.use("Agg")  # the fences draw on a figure; no display in tests
    namespace: dict = {}
    for block in blocks:
        exec(block, namespace)  # noqa: S102 - trusted, repo-local article code
    plt.close("all")
    return namespace


def test_article_has_two_python_fences():
    assert len(re.findall(r"```python\n", ARTICLE.read_text(encoding="utf-8"))) == 2


def test_synthetic_samples_match_article(article_namespace):
    zones = generate_log_samples(SampleConfig(), ArchieConfig())
    pairs = [("phi_pay", "rt_pay"), ("phi_trans", "rt_trans"), ("phi_water", "rt_water")]
    for zone, (phi_name, rt_name) in zip(zones, pairs, strict=True):
        np.testing.assert_array_equal(zone.phi, article_namespace[phi_name])
        np.testing.assert_allclose(zone.rt, article_namespace[rt_name], rtol=1e-12)


def test_isolines_match_article(article_namespace):
    archie = ArchieConfig()
    isolines = IsolineConfig()
    grid = build_resistivity_grid(isolines)
    np.testing.assert_array_equal(grid, article_namespace["rt_range"])
    assert list(isolines.sw_values) == article_namespace["sw_values"]
    sw = isolines.sw_values[-1]  # the fence leaves phi_line bound to the last isoline
    phi = compute_isoline_porosity(grid, sw, archie, isolines)
    np.testing.assert_allclose(phi, article_namespace["phi_line"], rtol=1e-12)
    rt_visible, _ = select_visible_isoline(grid, phi, isolines)
    np.testing.assert_array_equal(rt_visible, grid[article_namespace["mask"]])
