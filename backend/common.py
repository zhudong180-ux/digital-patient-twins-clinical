"""Shared paths, constants, and helpers used by every pipeline script."""
from pathlib import Path

# Project root is two levels up from backend/common.py
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
SYNTHEA_JAR = DATA_DIR / "synthea-with-dependencies.jar"
SYNTHEA_FHIR_DIR = DATA_DIR / "synthea_fhir" / "fhir"
LONGITUDINAL_CSV = DATA_DIR / "longitudinal_table.csv"
TVAE_MODEL = DATA_DIR / "tvae_model.pkl"
SYNTHETIC_SAMPLES_CSV = DATA_DIR / "synthetic_samples.csv"
SDMETRICS_REPORT = DATA_DIR / "sdmetrics_report.json"

DEMO_DIR = PROJECT_ROOT / "demo"
FRONTEND_SAMPLES_JSON = DEMO_DIR / "synthetic_patient_samples.json"
FRONTEND_VALIDATION_JSON = DEMO_DIR / "validation_report.json"

SYNTHEA_DOWNLOAD_URL = (
    "https://github.com/synthetichealth/synthea/releases/download/v3.3.0/"
    "synthea-with-dependencies.jar"
)

# Reproducibility
RANDOM_SEED = 20260720


def ensure_dirs() -> None:
    """Create all runtime directories if they do not exist."""
    for d in [DATA_DIR, SYNTHEA_FHIR_DIR, DEMO_DIR]:
        d.mkdir(parents=True, exist_ok=True)