"""Command line entry point: reproduce the article's Pickett plot and the numbers read from it."""

from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

from pickett_plot.config import (
    DEFAULT_FIGURE_PATH,
    OUTPUT_LOG,
    PERCENT_PER_FRACTION,
    REPO_ROOT,
    ArchieConfig,
    IsolineConfig,
    SampleConfig,
)
from pickett_plot.plotting import plot_pickett
from pickett_plot.report import PickettReport, build_report
from pickett_plot.synthetic import generate_log_samples

LOG_FORMAT = "%(message)s"  # bare report lines, no timestamps, so output.log is reproducible

logger = logging.getLogger(__name__)


def build_parser() -> argparse.ArgumentParser:
    """Build the CLI argument parser; defaults come from the config dataclasses.

    Returns:
        Configured parser.
    """
    archie = ArchieConfig()
    samples = SampleConfig()
    parser = argparse.ArgumentParser(
        prog="pickett-plot",
        description="Pickett plot of seeded synthetic log data with Archie isosaturation lines.",
    )
    parser.add_argument("--seed", type=int, default=samples.seed, help="random seed")
    parser.add_argument(
        "--rw", type=float, default=archie.rw_ohm_m, help="formation water resistivity, ohm-m"
    )
    parser.add_argument("--a", type=float, default=archie.a, help="tortuosity factor")
    parser.add_argument("--m", type=float, default=archie.m, help="cementation exponent")
    parser.add_argument("--n", type=float, default=archie.n, help="saturation exponent")
    parser.add_argument("--figure", type=Path, default=DEFAULT_FIGURE_PATH, help="figure path")
    parser.add_argument("--no-figure", action="store_true", help="skip writing the figure")
    parser.add_argument(
        "--output-log",
        type=Path,
        default=OUTPUT_LOG,
        help=f"file that receives a copy of every reported line (default: {OUTPUT_LOG.name})",
    )
    return parser


def configure_logging(output_log: Path) -> logging.FileHandler:
    """Send report lines to stdout and to ``output_log`` (rewritten each run).

    Args:
        output_log: File that receives a copy of every reported line.

    Returns:
        The file handler, for the caller to remove and close when the run ends.
    """
    output_log.parent.mkdir(parents=True, exist_ok=True)
    file_handler = logging.FileHandler(output_log, mode="w", encoding="utf-8")
    file_handler.setFormatter(logging.Formatter(LOG_FORMAT))
    logging.basicConfig(
        level=logging.INFO,
        format=LOG_FORMAT,
        handlers=[logging.StreamHandler(sys.stdout), file_handler],
    )
    root = logging.getLogger()
    if file_handler not in root.handlers:  # basicConfig is a no-op once root has handlers
        root.addHandler(file_handler)
    return file_handler


def display_path(path: Path) -> Path:
    """Show a path relative to the repository root when it lies inside it.

    Args:
        path: Path to report.

    Returns:
        ``path`` relative to ``REPO_ROOT``, or unchanged when outside it.
    """
    resolved = path.resolve()
    return resolved.relative_to(REPO_ROOT) if resolved.is_relative_to(REPO_ROOT) else path


def log_report(report: PickettReport, archie: ArchieConfig, samples: SampleConfig) -> None:
    """Log the zone saturations, the water-line fit, and the pay count.

    Args:
        report: Output of :func:`build_report`.
        archie: Archie parameters used.
        samples: Sample settings used.
    """
    logger.info(
        "Archie: Rw=%.3f ohm-m  a=%.2f  m=%.2f  n=%.2f  seed=%d",
        archie.rw_ohm_m,
        archie.a,
        archie.m,
        archie.n,
        samples.seed,
    )
    for zone in report.zones:
        logger.info(
            "%-11s n=%3d  Sw median %5.1f%%  range %5.1f%% - %5.1f%%",
            zone.name,
            zone.n_samples,
            PERCENT_PER_FRACTION * zone.sw_median,
            PERCENT_PER_FRACTION * zone.sw_min,
            PERCENT_PER_FRACTION * zone.sw_max,
        )
    fit = report.water_line
    logger.info(
        "water line: slope of log Rt vs log phi %.3f -> m=%.3f, Rw at phi=1: %.4f ohm-m",
        fit.slope,
        fit.m,
        fit.rw_ohm_m,
    )
    logger.info(
        "pay samples with Sw in %.0f-%.0f%%: %d of %d",
        PERCENT_PER_FRACTION * samples.pay_sw_min,
        PERCENT_PER_FRACTION * samples.pay_sw_max,
        report.pay_in_window,
        report.pay_total,
    )


def run(args: argparse.Namespace) -> int:
    """Generate samples, log the report, and write the figure.

    Args:
        args: Output of :func:`build_parser`'s ``parse_args``.

    Returns:
        Process exit code.
    """
    archie = ArchieConfig(rw_ohm_m=args.rw, a=args.a, m=args.m, n=args.n)
    samples = SampleConfig(seed=args.seed)
    zones = generate_log_samples(samples, archie)
    log_report(build_report(zones, samples, archie), archie, samples)
    if not args.no_figure:
        path = plot_pickett(zones, archie, IsolineConfig(), args.figure)
        logger.info("figure: %s", display_path(path))
    return 0


def main(argv: list[str] | None = None) -> int:
    """Parse arguments and run with logging to stdout and ``output.log``.

    Args:
        argv: Arguments (defaults to ``sys.argv[1:]``).

    Returns:
        Process exit code.
    """
    args = build_parser().parse_args(argv)
    file_handler = configure_logging(args.output_log)
    try:
        return run(args)
    finally:
        logging.getLogger().removeHandler(file_handler)
        file_handler.close()


if __name__ == "__main__":
    raise SystemExit(main())
