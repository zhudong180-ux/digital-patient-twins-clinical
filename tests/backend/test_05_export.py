"""Tests for 05_export_for_frontend.py (frontend_exporter module)."""
import json

import pandas as pd
import pytest

from backend import frontend_exporter


@pytest.fixture
def synthetic_df():
    return pd.DataFrame({
        "baseline_age": [50, 65, 73, 49],
        "baseline_sex": ["F", "M", "F", "M"],
        "baseline_bmi": [26.1, 25.3, 28.4, 22.0],
        "disease_stage": ["III", "II", "IV", "I"],
        "comorbidities_count": [3, 1, 4, 0],
        "n_encounters": [10, 5, 15, 2],
        "n_diagnostic_reports": [10, 5, 15, 2],
    })


def test_build_sample_row_schema(synthetic_df):
    """Generated sample must match frontend sample schema."""
    row = synthetic_df.iloc[0]
    sample = frontend_exporter.build_sample(row, idx=1)
    assert sample["sample_id"] == "SYN_TVAE_0001"
    assert sample["is_synthetic"] is True
    assert "baseline" in sample
    assert "time_series" in sample
    assert "predicted_outcome" in sample
    assert "control_arm" in sample["predicted_outcome"]
    assert "treatment_arm" in sample["predicted_outcome"]
    assert "ite_mean" in sample["predicted_outcome"]


def test_select_representative_samples(synthetic_df):
    """Select 4 representative samples covering different subgroups."""
    chosen = frontend_exporter.select_representative_samples(synthetic_df, k=4)
    assert len(chosen) == 4
    ages = sorted([r["baseline"]["age"] for r in chosen])
    assert ages[0] < ages[-1]


def test_export_to_file(synthetic_df, tmp_path):
    out = tmp_path / "samples.json"
    frontend_exporter.export(
        synthetic_df, out,
        generator="TVAE (SDV) — test",
        training_data_snapshot="2026-07-20",
        n_train_used=300,
        condition="Heart Failure · test",
    )
    assert out.exists()
    payload = json.loads(out.read_text())
    assert payload["generator"].startswith("TVAE")
    assert payload["n_train_used"] == 300
    assert "samples" in payload
    assert len(payload["samples"]) >= 1