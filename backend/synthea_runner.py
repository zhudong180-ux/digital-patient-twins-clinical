"""01: Invoke Synthea to generate FHIR R4 JSON Bundles for synthetic patients.

Synthea is a Java application that produces realistic (but synthetic) patient
records in FHIR format. This script handles Java prerequisite check, JAR
download, and invocation.
"""
from __future__ import annotations

import shutil
import subprocess
import sys
import urllib.request
from pathlib import Path

from backend import common


def check_java() -> bool:
    """Return True if a Java runtime is on PATH."""
    return shutil.which("java") is not None


def synthea_jar_path(target: Path) -> Path:
    """Return path to Synthea JAR, downloading it if missing."""
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists():
        return target
    print(f"Downloading Synthea JAR to {target} ...", file=sys.stderr)
    urllib.request.urlretrieve(common.SYNTHEA_DOWNLOAD_URL, target)
    return target


def run_synthea(
    n_patients: int = 300,
    cohort_module: str = "heart_failure",
    jar: Path | None = None,
    output_dir: Path | None = None,
) -> Path:
    """Run Synthea and return the directory containing FHIR JSON files.

    Args:
        n_patients: Number of synthetic patients to generate.
        cohort_module: Synthea module name (e.g. 'heart_failure', 'all').
        jar: Path to synthea-with-dependencies.jar. Defaults to common.SYNTHEA_JAR.
        output_dir: Directory to write FHIR JSON. Defaults to common.SYNTHEA_FHIR_DIR.

    Raises:
        RuntimeError: If Java is not available.
    """
    if not check_java():
        raise RuntimeError(
            "Java is not on PATH. Synthea requires Java 17+. "
            "Install JDK from https://adoptium.net/ and retry."
        )

    jar = jar or common.SYNTHEA_JAR
    output_dir = output_dir or common.SYNTHEA_FHIR_DIR

    jar = synthea_jar_path(jar)
    output_dir.mkdir(parents=True, exist_ok=True)

    # Synthea writes to ./output/fhir by default; we cd into a tmp working dir.
    # We pass --exporter.baseDirectory=./ so output goes to ./output/fhir
    # relative to work_dir, and we then move files into output_dir.
    work_dir = output_dir.parent  # data/synthea_fhir/
    work_dir.mkdir(parents=True, exist_ok=True)

    cmd = [
        "java",
        "-jar",
        str(jar),
        "-p", str(n_patients),
        "-m", cohort_module,
        "--exporter.fhir.export", "true",
        "--exporter.fhir.included_resources",
        "Patient,Condition,Observation,MedicationRequest,Encounter,DiagnosticReport",
        "--exporter.csv.export", "false",
        "--exporter.ccda.export", "false",
    ]
    print(f"Running: {' '.join(cmd)}", file=sys.stderr)
    subprocess.run(cmd, cwd=str(work_dir), check=True)

    # Synthea writes to ./output/fhir relative to cwd; also some files may
    # land directly in output_dir if Synthea picks up the cwd as baseDirectory.
    output_dir.mkdir(parents=True, exist_ok=True)
    produced = work_dir / "output" / "fhir"
    if produced.exists():
        for f in produced.glob("*.json"):
            target = output_dir / f.name
            if not target.exists():
                f.rename(target)
    if not any(output_dir.glob("*.json")):
        raise RuntimeError(
            f"Synthea did not produce any FHIR JSON files in {output_dir}"
        )
    return output_dir


def main() -> int:
    import argparse

    p = argparse.ArgumentParser(description="Run Synthea to generate FHIR JSON.")
    p.add_argument("--n-patients", type=int, default=300)
    p.add_argument("--cohort", default="heart_failure")
    p.add_argument("--output-dir", type=Path, default=None)
    args = p.parse_args()

    common.ensure_dirs()
    try:
        out = run_synthea(args.n_patients, args.cohort, output_dir=args.output_dir)
    except RuntimeError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 1
    n_files = len(list(out.glob("*.json")))
    print(f"OK: Synthea produced {n_files} FHIR JSON files in {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())