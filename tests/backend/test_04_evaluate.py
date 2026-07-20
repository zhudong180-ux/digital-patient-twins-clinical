"""Tests for 04_evaluate_synthetic.py (sdmetrics_evaluator module)."""
import json

import pandas as pd
import pytest

from backend import sdmetrics_evaluator


@pytest.fixture
def paired_real_synthetic(tmp_path):
    real = pd.DataFrame({
        "age": [50, 60, 70, 55, 65] * 10,
        "sex": ["F", "M", "F", "M", "F"] * 10,
        "lab": [4.0, 5.0, 6.0, 4.5, 5.5] * 10,
        "n_encounters": [1, 2, 3, 1, 2] * 10,
    })
    synth = pd.DataFrame({
        "age": [52, 58, 71, 53, 66] * 10,
        "sex": ["F", "M", "F", "M", "F"] * 10,
        "lab": [4.1, 5.2, 5.9, 4.4, 5.6] * 10,
        "n_encounters": [2, 3, 3, 2, 1] * 10,
    })
    real_csv = tmp_path / "real.csv"
    synth_csv = tmp_path / "synth.csv"
    real.to_csv(real_csv, index=False)
    synth.to_csv(synth_csv, index=False)
    return real_csv, synth_csv


def test_compute_fidelity_basic(paired_real_synthetic):
    real_csv, synth_csv = paired_real_synthetic
    fidelity = sdmetrics_evaluator.compute_fidelity(real_csv, synth_csv)
    assert "ks_test_pass_rate" in fidelity
    assert "wasserstein_avg" in fidelity
    if fidelity["ks_test_pass_rate"] is not None:
        assert 0.0 <= fidelity["ks_test_pass_rate"] <= 1.0


def test_compute_privacy_basic(paired_real_synthetic):
    real_csv, synth_csv = paired_real_synthetic
    privacy = sdmetrics_evaluator.compute_privacy(real_csv, synth_csv)
    assert privacy["nearest_neighbor_distance_ratio_mean"] is not None
    assert privacy["nearest_neighbor_distance_ratio_mean"] > 0


def test_write_validation_report(paired_real_synthetic, tmp_path):
    real_csv, synth_csv = paired_real_synthetic
    out = tmp_path / "report.json"
    sdmetrics_evaluator.write_validation_report(real_csv, synth_csv, out)
    assert out.exists()
    rep = json.loads(out.read_text())
    assert "synthetic_data_quality" in rep
    assert "fidelity" in rep["synthetic_data_quality"]
    assert "privacy" in rep["synthetic_data_quality"]
    assert "utility" in rep["synthetic_data_quality"]