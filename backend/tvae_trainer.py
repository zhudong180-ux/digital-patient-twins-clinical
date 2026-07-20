"""03: Train an SDV TVAE model on the longitudinal CSV and save to .pkl.

In SDV 1.37 the API is `sdv.single_table.TVAESynthesizer` (not `TVAE`).
TVAE is preferred over CTGAN for our 300-row tabular data because:
- More stable on small (~300 row) datasets
- Better convergence in <5 minutes on CPU
- Handles continuous + categorical mixed types out of the box
"""
from __future__ import annotations

import pickle
import sys
import time
from pathlib import Path

import pandas as pd
from sdv.metadata import Metadata
from sdv.single_table import TVAESynthesizer

from backend import common


def train(
    csv: Path | None = None,
    output: Path | None = None,
    epochs: int = 300,
) -> Path:
    """Train a TVAE on the CSV and save to output path."""
    csv = csv or common.LONGITUDINAL_CSV
    output = output or common.TVAE_MODEL

    df = pd.read_csv(csv)
    # Drop non-numeric / high-cardinality string columns that SDV cannot model well
    # and patient_id which is a unique identifier.
    drop_cols = [c for c in ["patient_id", "birth_place"] if c in df.columns]
    if drop_cols:
        df = df.drop(columns=drop_cols)
    # Replace NaN with sensible defaults
    for c in df.columns:
        if df[c].dtype.kind in ("i", "u", "f"):
            df[c] = df[c].fillna(df[c].median() if df[c].notna().any() else 0)
        else:
            df[c] = df[c].fillna("unknown")
    print(f"Loaded {len(df)} rows × {len(df.columns)} cols from {csv}", file=sys.stderr)
    print(f"Columns: {list(df.columns)}", file=sys.stderr)

    metadata = Metadata.detect_from_dataframe(df)
    # Persist metadata next to the model
    metadata.save_to_json(str(output.parent / "metadata.json"))

    model = TVAESynthesizer(
        metadata=metadata,
        epochs=epochs,
        enforce_min_max_values=True,
        enforce_rounding=True,
    )
    t0 = time.time()
    model.fit(df)
    elapsed = time.time() - t0

    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("wb") as f:
        pickle.dump({"model": model, "metadata": metadata, "epochs": epochs}, f)

    print(f"OK: TVAE trained in {elapsed:.1f}s, saved to {output}", file=sys.stderr)
    return output


def sample(
    model_path: Path | None = None,
    n: int = 100,
    csv: Path | None = None,
) -> pd.DataFrame:
    """Load a trained TVAE and sample n synthetic rows."""
    model_path = model_path or common.TVAE_MODEL
    csv = csv or common.LONGITUDINAL_CSV

    with model_path.open("rb") as f:
        bundle = pickle.load(f)
    model: TVAESynthesizer = bundle["model"]

    samples = model.sample(num_rows=n)
    print(f"OK: sampled {len(samples)} synthetic rows from {model_path}")
    return samples


def main() -> int:
    import argparse

    p = argparse.ArgumentParser(description="Train SDV TVAE on longitudinal CSV.")
    p.add_argument("--input-csv", type=Path, default=None)
    p.add_argument("--output-model", type=Path, default=None)
    p.add_argument("--epochs", type=int, default=300)
    args = p.parse_args()

    common.ensure_dirs()
    try:
        train(args.input_csv, args.output_model, args.epochs)
    except Exception as e:
        print(f"ERROR: training failed: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())