"""Tests for 01_synthea_runner.py (synthea_runner module)."""
import shutil

from backend import synthea_runner


def test_check_java_returns_true_when_java_present(monkeypatch):
    """If java is on PATH, check_java returns True."""
    monkeypatch.setattr(shutil, "which", lambda cmd: "/usr/bin/java" if cmd == "java" else None)
    assert synthea_runner.check_java() is True


def test_check_java_returns_false_when_missing(monkeypatch):
    """If java not on PATH, check_java returns False."""
    monkeypatch.setattr(shutil, "which", lambda cmd: None)
    assert synthea_runner.check_java() is False


def test_synthea_jar_already_exists(tmp_path):
    """If JAR file present, synthea_jar_path returns it unchanged."""
    jar = tmp_path / "synthea.jar"
    jar.write_bytes(b"")
    assert synthea_runner.synthea_jar_path(jar) == jar