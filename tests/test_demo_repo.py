"""Tests sur le dépôt de démonstration (6.5)."""

from pathlib import Path

from reproaudit.cli import app
from reproaudit.dependency_analyzer import analyze_dependencies
from reproaudit.models import AuditOptions, CriterionStatus, SandboxEvidence
from reproaudit.scoring import build_report
from reproaudit.static_analyzer import collect_static_evidence
from typer.testing import CliRunner

DEMO = Path(__file__).resolve().parents[1] / "examples" / "demo_repo"
runner = CliRunner()


def test_demo_static_quality() -> None:
    ev = collect_static_evidence(DEMO)
    assert ev.has_readme
    assert "Installation" in ev.readme_sections
    assert "Execution" in ev.readme_sections
    assert ev.has_license
    assert ev.has_tests
    assert ev.has_data_sample
    assert ev.seeds
    assert ev.candidate_command
    assert not ev.archival_ids


def test_demo_has_dockerfile() -> None:
    deps = analyze_dependencies(DEMO, collect_static_evidence(DEMO))
    assert deps.has_dockerfile
    assert deps.suggested_image == "python:3.11-slim"


def test_demo_skip_sandbox_reports(tmp_path: Path) -> None:
    out = tmp_path / "out"
    result = runner.invoke(
        app,
        ["audit", str(DEMO), "--output", str(out), "--skip-sandbox"],
    )
    assert result.exit_code == 0, result.stdout
    assert (out / "audit_report.json").is_file()
    assert (out / "audit_report.md").is_file()
    assert (out / "audit_report.html").is_file()


def test_demo_with_simulated_sandbox_reaches_n3() -> None:
    static = collect_static_evidence(DEMO)
    static.commit_or_hash = "demo"
    deps = analyze_dependencies(DEMO, static)
    sandbox = SandboxEvidence(
        skipped=False,
        build_ok=True,
        command_resolved="python main.py",
        run1_exit=0,
        run2_exit=0,
        run1_hashes={"out.txt": "dc51b8c96c2d745df3bd5590d990230a482fd247123599548e0632fdbf97fc22"},
        run2_hashes={"out.txt": "dc51b8c96c2d745df3bd5590d990230a482fd247123599548e0632fdbf97fc22"},
        hashes_match=True,
        expected_outputs_declared=True,
        expected_outputs_match=True,
    )
    report = build_report(
        static, deps, sandbox, AuditOptions(target=str(DEMO))
    )
    by_id = {c.id: c for c in report.criteria}
    assert by_id["C8"].status == CriterionStatus.VERIFIED
    assert by_id["C9"].status == CriterionStatus.VERIFIED
    assert by_id["C11"].status == CriterionStatus.VERIFIED
    assert by_id["C12"].status == CriterionStatus.VERIFIED
    assert report.level == "N3"
    assert report.tool_version
    assert report.grid_version
