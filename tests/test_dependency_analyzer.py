"""Tests Module 2 — dépendances."""

from pathlib import Path

from reproaudit.cli import app
from reproaudit.dependency_analyzer import analyze_dependencies
from reproaudit.models import PinKind
from reproaudit.static_analyzer import collect_static_evidence
from typer.testing import CliRunner

FIXTURE = Path(__file__).parent / "fixtures" / "sample_repo"
runner = CliRunner()


def test_detect_requirements_and_pin_ratio() -> None:
    static = collect_static_evidence(FIXTURE)
    deps = analyze_dependencies(FIXTURE, static)
    assert deps.has_requirements_txt is True
    assert deps.total_deps == 3
    assert deps.pinned_count == 1
    assert deps.pin_ratio is not None
    assert abs(deps.pin_ratio - (1 / 3)) < 1e-9
    names = {d.name.lower(): d for d in deps.dependencies}
    assert names["numpy"].kind == PinKind.PINNED
    assert names["pandas"].kind == PinKind.CONSTRAINED
    assert names["requests"].kind == PinKind.UNCONSTRAINED


def test_missing_declaration_sklearn() -> None:
    static = collect_static_evidence(FIXTURE)
    deps = analyze_dependencies(FIXTURE, static)
    assert "sklearn" in deps.missing_declarations
    assert "requests" not in deps.missing_declarations


def test_python_version_and_image() -> None:
    static = collect_static_evidence(FIXTURE)
    deps = analyze_dependencies(FIXTURE, static)
    assert deps.python_requires == "3.11.8" or deps.python_requires == "3.11"
    assert deps.suggested_image == "python:3.11-slim"
    assert deps.python_image_available is True


def test_cli_writes_dependency_json(tmp_path: Path) -> None:
    out = tmp_path / "out"
    result = runner.invoke(
        app,
        ["audit", str(FIXTURE), "--output", str(out), "--skip-sandbox"],
    )
    assert result.exit_code == 0, result.stdout
    assert (out / "dependency_evidence.json").is_file()
    assert "Module 2" in result.stdout
