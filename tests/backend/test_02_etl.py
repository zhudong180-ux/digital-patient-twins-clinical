"""Tests for 02_etl_pipeline.py (etl_pipeline module)."""
import json

from backend import etl_pipeline


def test_extract_baseline_male_patient():
    bundle = {
        "entry": [
            {"resource": {
                "resourceType": "Patient",
                "id": "test-001",
                "gender": "male",
                "birthDate": "1963-01-01",
                "extension": [
                    {"url": "http://hl7.org/fhir/us/core/StructureDefinition/us-core-race",
                     "extension": [{"url": "text", "valueString": "White"}]}
                ],
            }}
        ]
    }
    bl = etl_pipeline.extract_baseline(bundle, reference_year=2026)
    assert bl["baseline_age"] == 63
    assert bl["baseline_sex"] == "M"
    assert bl["race"] == "White"
    assert bl["patient_id"] == "test-001"


def test_extract_baseline_female_patient():
    bundle = {
        "entry": [
            {"resource": {
                "resourceType": "Patient",
                "id": "test-002",
                "gender": "female",
                "birthDate": "1980-05-15",
            }}
        ]
    }
    bl = etl_pipeline.extract_baseline(bundle, reference_year=2026)
    assert bl["baseline_age"] == 46
    assert bl["baseline_sex"] == "F"


def test_estimate_comorbidities_returns_zero():
    """Synthea FHIR doesn't include Condition resources, so comorbidity
    inference is not possible. estimate_comorbidities returns (0, [])."""
    bundle = {
        "entry": [
            {"resource": {"resourceType": "Encounter",
                          "type": [{"coding": [{"display": "General examination"}]}]}},
        ]
    }
    n, found = etl_pipeline.estimate_comorbidities(bundle)
    assert n == 0
    assert found == []


def test_extract_visit_counts():
    bundle = {
        "entry": [
            {"resource": {"resourceType": "Encounter", "id": "1"}},
            {"resource": {"resourceType": "Encounter", "id": "2"}},
            {"resource": {"resourceType": "DiagnosticReport", "id": "1"}},
            {"resource": {"resourceType": "MedicationRequest", "id": "1"}},
        ]
    }
    vc = etl_pipeline.extract_visit_counts(bundle)
    assert vc["n_encounters"] == 2
    assert vc["n_diagnostic_reports"] == 1
    assert vc["n_medications"] == 1


def test_process_bundle_minimal():
    bundle = {
        "entry": [
            {"resource": {"resourceType": "Patient", "id": "p1", "gender": "female", "birthDate": "1990-01-01"}},
            {"resource": {"resourceType": "Encounter", "id": "1"}},
            {"resource": {"resourceType": "DiagnosticReport", "id": "1"}},
        ]
    }
    row = etl_pipeline.process_bundle(_bundle_to_path(bundle))
    assert row is not None
    assert row["patient_id"] == "p1"
    assert row["baseline_age"] == 36
    assert row["n_encounters"] == 1
    assert row["n_diagnostic_reports"] == 1


def _bundle_to_path(bundle):
    """Create a temporary Path with the bundle as JSON content for process_bundle."""
    import tempfile
    tmp = tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False)
    json.dump(bundle, tmp)
    tmp.close()
    from pathlib import Path
    return Path(tmp.name)