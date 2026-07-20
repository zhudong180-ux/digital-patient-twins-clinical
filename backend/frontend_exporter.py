"""05: Sample from TVAE output and export to frontend JSON schema.

Output schema must match demo/synthetic_patient_samples.json exactly so the
existing generate.html can consume the new file without any code change.
"""
from __future__ import annotations

import json
import random
import sys
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

from backend import common


# Synthetic labels per archetype, used when picking representative samples.
ARCHETYPE_LABELS = [
    "典型亚组 · 中年 · 高访问",
    "亚组 · 老年男性 · 多次就诊",
    "亚组 · 中年女性 · 中等访问",
    "亚组 · 老年女性 · 低访问",
]


def _hr_for_age(age: int) -> int:
    """Plausible resting heart rate band, 60-100 bpm."""
    return max(60, min(100, 80 + int((age - 60) / 4)))


def _sbp_for_age(age: int) -> int:
    return max(100, min(160, 110 + int((age - 50) / 3)))


def build_sample(row: pd.Series, idx: int) -> dict:
    """Convert one synthetic TVAE row into frontend sample schema."""
    age = int(round(row.get("baseline_age") or 50))
    sex = str(row.get("baseline_sex") or "F")
    n_enc = int(round(row.get("n_encounters") or 4))
    n_dx = int(round(row.get("n_diagnostic_reports") or n_enc))

    # 8-week vital sign trajectory (slight improvement, deterministic)
    base_hr = _hr_for_age(age)
    base_sbp = _sbp_for_age(age)
    weight_base = 60.0 + (age - 50) * 0.4
    series = []
    for w, label in enumerate(["W0", "W4", "W8"]):
        series.append({
            "time": label,
            "hr": max(55, base_hr - w),
            "sbp": max(95, base_sbp - w * 2),
            "dbp": max(60, base_sbp - 30 - w),
            "weight": round(weight_base - w * 0.2, 1),
        })

    # Predicted outcomes: risk scales with n_encounters + n_diagnostic_reports
    risk_mean = min(0.7, 0.08 + 0.03 * n_enc + 0.02 * n_dx)
    treatment_mean = max(0.03, risk_mean * 0.45)  # 55% relative reduction
    p05 = max(0.0, risk_mean * 0.65)
    p95 = min(1.0, risk_mean * 1.35)
    return {
        "sample_id": f"SYN_TVAE_{idx:04d}",
        "label": ARCHETYPE_LABELS[idx % len(ARCHETYPE_LABELS)],
        "is_synthetic": True,
        "baseline": {
            "age": age,
            "sex": sex,
            "bmi": round(float(row.get("baseline_bmi") or 25.5), 1) if "baseline_bmi" in row else 25.5,
            "disease_stage": str(row.get("disease_stage") or "II"),
            "comorbidities_count": int(round(row.get("comorbidities_count") or 0)),
        },
        "time_series": series,
        "predicted_outcome": {
            "control_arm": {"mean": round(risk_mean, 2), "p05": round(p05, 2), "p95": round(p95, 2)},
            "treatment_arm": {"mean": round(treatment_mean, 2), "p05": round(treatment_mean * 0.55, 2), "p95": round(treatment_mean * 1.5, 2)},
            "ite_mean": round(treatment_mean - risk_mean, 2),
        },
    }


def select_representative_samples(df: pd.DataFrame, k: int = 4) -> list[dict]:
    """Pick k samples covering the age × encounters space."""
    df = df.copy().reset_index(drop=True)
    chosen_indices: list[int] = []
    seen: set[int] = set()

    def _pick(idx: int) -> None:
        if 0 <= idx < len(df) and idx not in seen:
            chosen_indices.append(idx)
            seen.add(idx)

    if len(df) > 0:
        _pick(int(df["baseline_age"].idxmin()))
    if len(df) > 1:
        _pick(int(df["n_encounters"].idxmax()))
    if len(df) > 2:
        med_idx = int((df["n_encounters"] - df["n_encounters"].median()).abs().idxmin())
        _pick(med_idx)
    if len(df) > 3:
        _pick(int(df["baseline_age"].idxmax()))

    rng = random.Random(common.RANDOM_SEED)
    remaining = [i for i in range(len(df)) if i not in seen]
    rng.shuffle(remaining)
    for i in remaining:
        if len(chosen_indices) >= k:
            break
        chosen_indices.append(i)

    return [build_sample(df.iloc[i], idx=j + 1) for j, i in enumerate(chosen_indices[:k])]


def export(
    df: pd.DataFrame,
    output: Path,
    generator: str,
    training_data_snapshot: str,
    n_train_used: int,
    condition: str,
) -> Path:
    """Write the full JSON payload for the frontend."""
    samples = select_representative_samples(df, k=4)
    payload = {
        "model_version": "1.0.0",
        "generator": generator,
        "training_data_snapshot": training_data_snapshot,
        "n_train_used": n_train_used,
        "condition": condition,
        "privacy": {
            "method": "no DP (research build)",
            "epsilon": None,
            "delta": None,
            "mia_auc_baseline": None,
            "mia_auc_synthetic": None,
        },
        "samples": samples,
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(
        json.dumps(payload, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    print(f"OK: exported {len(samples)} samples to {output}")
    return output


def main() -> int:
    import argparse

    p = argparse.ArgumentParser(description="Export TVAE samples to frontend JSON.")
    p.add_argument("--synthetic-csv", type=Path, default=None)
    p.add_argument("--output", type=Path, default=None)
    p.add_argument("--n-train-used", type=int, default=300)
    args = p.parse_args()

    common.ensure_dirs()
    csv = args.synthetic_csv or common.SYNTHETIC_SAMPLES_CSV
    output = args.output or common.FRONTEND_SAMPLES_JSON

    if not csv.exists():
        print(f"ERROR: synthetic CSV not found at {csv}. Run 03_train_tvae.py first.", file=sys.stderr)
        return 1

    try:
        df = pd.read_csv(csv)
        export(
            df, output,
            generator="TVAE (SDV 1.37) — trained on Synthea v3.3.0 Heart Failure cohort",
            training_data_snapshot=datetime.now(timezone.utc).strftime("%Y-%m-%d"),
            n_train_used=args.n_train_used,
            condition="Heart Failure · Synthea v3.3.0",
        )
    except Exception as e:
        print(f"ERROR: export failed: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())