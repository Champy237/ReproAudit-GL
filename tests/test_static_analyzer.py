"""Tests Module 1 — analyse statique."""

from pathlib import Path

from reproaudit.cli import app
from reproaudit.static_analyzer import analyze_static, collect_static_evidence
from typer.testing import CliRunner

FIXTURE = Path(__file__).parent / "fixtures" / "sample_repo"
runner = CliRunner()


def test_readme_license_and_command() -> None:
    ev = collect_static_evidence(FIXTURE)
    assert ev.has_readme is True
    assert "Installation" in ev.readme_sections
    assert "Execution" in ev.readme_sections
    assert ev.candidate_command is not None
    assert "python" in ev.candidate_command
    assert ev.has_license is True
    assert ev.license_path == "LICENSE"


def test_structure_and_tests() -> None:
    ev = collect_static_evidence(FIXTURE)
    assert ev.has_structured_dirs is True
    assert "src" in ev.structure_dirs
    assert ev.has_tests is True


def test_seed_detection() -> None:
    ev = collect_static_evidence(FIXTURE)
    assert any("seed" in s.snippet for s in ev.seeds)


def test_archival_doi() -> None:
    ev = collect_static_evidence(FIXTURE)
    assert any("10.5281/zenodo.1234567" in a for a in ev.archival_ids)


def test_analyze_local_path() -> None:
    ev = analyze_static(str(FIXTURE))
    assert ev.local_path is not None
    assert ev.commit_or_hash
    assert ev.source_kind == "local"


def test_cli_audit_writes_json(tmp_path: Path) -> None:
    out = tmp_path / "out"
    result = runner.invoke(
        app,
        ["audit", str(FIXTURE), "--output", str(out), "--skip-sandbox"],
    )
    assert result.exit_code == 0, result.stdout
    assert (out / "static_evidence.json").is_file()
    assert "Module 1" in result.stdout
