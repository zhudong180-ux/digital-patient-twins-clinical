"""Tests for backend.common."""
from pathlib import Path

import pytest

from backend import common


def test_ensure_dirs_creates_data_dir(tmp_path, monkeypatch):
    """ensure_dirs should create the data directory if it doesn't exist."""
    fake_root = tmp_path / "proj"
    fake_root.mkdir()
    monkeypatch.setattr(common, "DATA_DIR", fake_root / "data")
    monkeypatch.setattr(common, "SYNTHEA_FHIR_DIR", fake_root / "data" / "synthea_fhir" / "fhir")
    monkeypatch.setattr(common, "DEMO_DIR", fake_root / "demo")

    assert not (fake_root / "data").exists()
    common.ensure_dirs()
    assert (fake_root / "data").exists()
    assert (fake_root / "data" / "synthea_fhir" / "fhir").exists()