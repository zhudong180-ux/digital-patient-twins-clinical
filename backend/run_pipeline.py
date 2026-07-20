"""One-shot orchestrator that runs the entire backend pipeline.

Sequence:
    1. 01: Synthea → FHIR JSON
    2. 02: FHIR JSON → longitudinal CSV
    3. 03: Longitudinal CSV → trained TVAE .pkl
    4. 03 (sample) → synthetic_samples.csv
    5. 04: Real vs synthetic → validation_report.json update
    6. 05: synthetic_samples.csv → synthetic_patient_samples.json (frontend)

Each step has a --skip flag. The orchestrator prints a summary at the end.
"""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

import pandas as pd

from backend import (
    common,
    etl_pipeline,
    frontend_exporter,
    sdmetrics_evaluator,
    synthea_runner,
    tvae_trainer,
)


def _step(name: str, fn) -> bool:
    print(f"\n=== {name} ===")
    t0 = time.time()
    try:
        fn()
    except Exception as e:
        print(f"FAILED: {name}: {e}", file=sys.stderr)
        return False
    print(f"  ({time.time() - t0:.1f}s)")
    return True


def main() -> int:
    p = argparse.ArgumentParser(description="Run the full backend pipeline.")
    p.add_argument("--n-patients", type=int, default=300)
    p.add_argument("--epochs", type=int, default=300)
    p.add_argument("--n-samples", type=int, default=100)
    p.add_argument("--skip-synthea", action="store_true", help="Reuse existing FHIR JSON")
    p.add_argument("--skip-training", action="store_true", help="Reuse existing TVAE .pkl")
    p.add_argument("--quick", action="store_true", help="5-patient smoke test")
    args = p.parse_args()

    common.ensure_dirs()
    if args.quick:
        args.n_patients = 5
        args.epochs = 5
        args.n_samples = 4

    n_patients = args.n_patients
    epochs = args.epochs

    # Step 1: Synthea
    if args.skip_synthea:
        print("=== Skipping Synthea (--skip-synthea) ===")
    else:
        if not _step("01 · Run Synthea", lambda: synthea_runner.run_synthea(n_patients)):
            return 1

    # Step 2: ETL
    if not _step("02 · ETL FHIR → longitudinal CSV", etl_pipeline.run_etl):
        return 1

    # Step 3: Train TVAE
    if args.skip_training:
        print("=== Skipping training (--skip-training) ===")
    else:
        if not _step("03 · Train TVAE", lambda: tvae_trainer.train(epochs=epochs)):
            return 1

    # Step 3b: Sample
    def _sample_and_save() -> None:
        df = tvae_trainer.sample(n=args.n_samples)
        common.SYNTHETIC_SAMPLES_CSV.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(common.SYNTHETIC_SAMPLES_CSV, index=False)

    if not _step("03b · Sample synthetic patients", _sample_and_save):
        return 1

    # Step 4: SDMetrics
    if not _step(
        "04 · SDMetrics evaluation",
        lambda: sdmetrics_evaluator.write_validation_report(
            common.LONGITUDINAL_CSV, common.SYNTHETIC_SAMPLES_CSV,
            common.FRONTEND_VALIDATION_JSON,
        ),
    ):
        return 1

    # Step 5: Frontend export
    def _export_frontend() -> None:
        df = pd.read_csv(common.SYNTHETIC_SAMPLES_CSV)
        frontend_exporter.export(
            df, common.FRONTEND_SAMPLES_JSON,
            generator="TVAE (SDV 1.37) — trained on Synthea v3.3.0 Heart Failure cohort",
            training_data_snapshot=time.strftime("%Y-%m-%d"),
            n_train_used=n_patients,
            condition="Heart Failure · Synthea v3.3.0",
        )

    if not _step("05 · Export frontend JSON", _export_frontend):
        return 1

    # Summary
    print("\n=== Pipeline Summary ===")
    if common.SYNTHEA_FHIR_DIR.exists():
        n = len(list(common.SYNTHEA_FHIR_DIR.glob("*.json")))
        print(f"Synthea FHIR files: {n}")
    if common.LONGITUDINAL_CSV.exists():
        n = sum(1 for _ in open(common.LONGITUDINAL_CSV, encoding="utf-8")) - 1
        print(f"Longitudinal CSV rows: {n}")
    if common.TVAE_MODEL.exists():
        size_mb = common.TVAE_MODEL.stat().st_size / (1024 * 1024)
        print(f"TVAE model size: {size_mb:.1f} MB")
    if common.SYNTHETIC_SAMPLES_CSV.exists():
        n = sum(1 for _ in open(common.SYNTHETIC_SAMPLES_CSV, encoding="utf-8")) - 1
        print(f"Synthetic samples CSV rows: {n}")
    print(f"Frontend samples JSON: {common.FRONTEND_SAMPLES_JSON}")
    print(f"Validation report: {common.FRONTEND_VALIDATION_JSON}")
    print("\nOpen frontend:")
    print("  python -m http.server 8000")
    print("  Then visit http://localhost:8000/generate.html")
    return 0


if __name__ == "__main__":
    sys.exit(main())