"""End-to-end CLI runs."""

import logging

from pickett_plot import cli


def test_cli_logs_report_and_writes_figure(caplog, tmp_path):
    caplog.set_level(logging.INFO)
    figure = tmp_path / "fig.png"
    assert cli.main(["--figure", str(figure), "--output-log", str(tmp_path / "o.log")]) == 0
    out = caplog.text
    # Numbers from the default run (seed 42, article parameters); see output.log.
    assert "Pay zone    n= 80  Sw median  25.1%" in out
    assert "m=2.047, Rw at phi=1: 0.0276 ohm-m" in out
    assert "pay samples with Sw in 20-40%: 74 of 80" in out
    assert figure.stat().st_size > 0


def test_cli_overrides_reach_the_report(caplog, tmp_path):
    caplog.set_level(logging.INFO)
    args = ["--seed", "1", "--rw", "0.05", "--m", "1.8", "--no-figure"]
    assert cli.main([*args, "--output-log", str(tmp_path / "o.log")]) == 0
    assert "Rw=0.050 ohm-m  a=1.00  m=1.80  n=2.00  seed=1" in caplog.text
    assert "figure:" not in caplog.text


def test_cli_writes_reported_lines_to_output_log(caplog, tmp_path):
    caplog.set_level(logging.INFO)
    output_log = tmp_path / "logs" / "output.log"
    assert cli.main(["--no-figure", "--output-log", str(output_log)]) == 0
    text = output_log.read_text(encoding="utf-8")
    assert "Water       n= 80" in text
    assert text == "".join(f"{record.getMessage()}\n" for record in caplog.records)
