"""Tests Module 4 — scoring et niveaux N0–N3."""

from pathlib import Path

from reproaudit.cli import app
from reproaudit.dependency_analyzer import analyze_dependencies
from reproaudit.models import AuditOptions, CriterionStatus, SandboxEvidence
from reproaudit.scoring import build_report, compute_score, derive_level
from reproaudit.static_analyzer import collect_static_evidence
from typer.testing import CliRunner

FIXTURE = Path(__file__).parent / "fixtures" / "sample_repo"
runner = CliRunner()


def _by_id(report):
    return {c.id: c for c in report.criteria}


def test_fixture_skip_sandbox_is_hors_echelle() -> None:
    static = collect_static_evidence(FIXTURE)
    static.commit_or_hash = "abc"
    deps = analyze_dependencies(FIXTURE, static)
    sandbox = SandboxEvidence(skipped=True, skip_reason="Sandbox désactivée")
    options = AuditOptions(target=str(FIXTURE), skip_sandbox=True)
    report = build_report(static, deps, sandbox, options)

    assert report.level == "not_evaluable"
    assert _by_id(report)["C9"].status == CriterionStatus.NOT_EVALUABLE
    assert _by_id(report)["C1"].status == CriterionStatus.VERIFIED
    assert _by_id(report)["C5"].status == CriterionStatus.VERIFIED
    assert _by_id(report)["C7"].status == CriterionStatus.FAILED  # sklearn manquant
    assert any("ne vérifie pas" in x.lower() or "scientifique" in x.lower() for x in report.limitations)


def test_level_n1_documented() -> None:
    criteria = {
        "C1": _fake("C1", CriterionStatus.VERIFIED),
        "C2": _fake("C2", CriterionStatus.VERIFIED),
        "C3": _fake("C3", CriterionStatus.FAILED),
        "C5": _fake("C5", CriterionStatus.VERIFIED),
        "C8": _fake("C8", CriterionStatus.FAILED),
        "C9": _fake("C9", CriterionStatus.FAILED),
        "C11": _fake("C11", CriterionStatus.NOT_EVALUABLE),
        "C12": _fake("C12", CriterionStatus.NOT_EVALUABLE),
    }
    # fill remaining keys used by derive_level
    for cid in ("C4", "C6", "C7", "C10"):
        criteria.setdefault(cid, _fake(cid, CriterionStatus.FAILED))
    assert derive_level(criteria) == "N1"


def test_level_n2_and_n3() -> None:
    base = {
        "C1": _fake("C1", CriterionStatus.VERIFIED),
        "C2": _fake("C2", CriterionStatus.VERIFIED),
        "C3": _fake("C3", CriterionStatus.VERIFIED),
        "C5": _fake("C5", CriterionStatus.VERIFIED),
        "C8": _fake("C8", CriterionStatus.VERIFIED),
        "C9": _fake("C9", CriterionStatus.VERIFIED),
        "C11": _fake("C11", CriterionStatus.FAILED),
        "C12": _fake("C12", CriterionStatus.NOT_EVALUABLE),
    }
    for cid in ("C4", "C6", "C7", "C10"):
        base[cid] = _fake(cid, CriterionStatus.FAILED)
    assert derive_level(base) == "N2"

    base["C11"] = _fake("C11", CriterionStatus.VERIFIED)
    assert derive_level(base) == "N3"


def test_level_n0() -> None:
    criteria = {
        cid: _fake(cid, CriterionStatus.FAILED)
        for cid in ("C1", "C2", "C3", "C4", "C5", "C6", "C7", "C8", "C9", "C10", "C11", "C12")
    }
    assert derive_level(criteria) == "N0"


def test_c9_not_evaluable_excludes_from_ordinal() -> None:
    criteria = {
        cid: _fake(cid, CriterionStatus.VERIFIED)
        for cid in ("C1", "C2", "C3", "C5", "C8", "C11")
    }
    for cid in ("C4", "C6", "C7", "C10", "C12"):
        criteria[cid] = _fake(cid, CriterionStatus.FAILED)
    criteria["C9"] = _fake("C9", CriterionStatus.NOT_EVALUABLE)
    assert derive_level(criteria) == "not_evaluable"


def test_score_ignores_not_evaluable() -> None:
    from reproaudit.models import CriterionResult

    criteria = [
        CriterionResult("C1", "x", CriterionStatus.VERIFIED, 10, 10, "ok"),
        CriterionResult("C9", "y", CriterionStatus.NOT_EVALUABLE, 15, 0, "skip", "skip"),
    ]
    score, coverage = compute_score(criteria)
    assert score == 100.0
    assert coverage == 0.1


def test_cli_writes_three_reports(tmp_path: Path) -> None:
    out = tmp_path / "out"
    result = runner.invoke(
        app,
        ["audit", str(FIXTURE), "--output", str(out), "--skip-sandbox"],
    )
    assert result.exit_code == 0, result.stdout
    assert (out / "audit_report.json").is_file()
    assert (out / "audit_report.md").is_file()
    assert (out / "audit_report.html").is_file()
    assert "not_evaluable" in result.stdout or "Non évaluable" in result.stdout


def _fake(cid: str, status: CriterionStatus):
    from reproaudit.models import CriterionResult
    from reproaudit.scoring import CRITERION_NAMES, WEIGHTS

    return CriterionResult(
        id=cid,
        name=CRITERION_NAMES[cid],
        status=status,
        weight=WEIGHTS[cid],
        points=float(WEIGHTS[cid]) if status == CriterionStatus.VERIFIED else 0.0,
        evidence="test",
    )
