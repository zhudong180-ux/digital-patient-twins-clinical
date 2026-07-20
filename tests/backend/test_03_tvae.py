"""Tests for 03_train_tvae.py (tvae_trainer module)."""
import pandas as pd
import pytest

from backend import tvae_trainer


@pytest.fixture
def tiny_dataset(tmp_path):
    """50-row toy dataset for fast training."""
    df = pd.DataFrame({
        "baseline_age": [50 + i % 30 for i in range(50)],
        "baseline_sex": ["F", "M"] * 25,
        "baseline_bmi": [22.0 + (i % 10) * 0.5 for i in range(50)],
        "disease_stage": ["I", "II", "III", "IV"] * 12 + ["I", "II"],
        "comorbidities_count": [i % 5 for i in range(50)],
        "n_encounters": [1 + i % 5 for i in range(50)],
    })
    csv = tmp_path / "tiny.csv"
    df.to_csv(csv, index=False)
    return csv


def test_train_and_sample_smoke(tiny_dataset, tmp_path):
    """End-to-end: train TVAE on 50 rows, sample 5 synthetic rows."""
    out_model = tmp_path / "tvae.pkl"
    tvae_trainer.train(csv=tiny_dataset, output=out_model, epochs=3)
    assert out_model.exists()

    samples = tvae_trainer.sample(model_path=out_model, n=5)
    assert len(samples) == 5
    assert "baseline_age" in samples.columns
    assert "disease_stage" in samples.columns