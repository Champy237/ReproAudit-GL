"""Tests Module 3 — sandbox Docker (mocks + dégradation sans Docker)."""

from pathlib import Path
from unittest.mock import patch

from reproaudit.dependency_analyzer import analyze_dependencies
from reproaudit.models import AuditOptions, CriterionStatus, SandboxEvidence
from reproaudit.sandbox_runner import (
    _generate_dockerfile,
    _hash_tree,
    resolve_command,
    run_sandbox,
)
from reproaudit.scoring import build_report
from reproaudit.static_analyzer import collect_static_evidence

FIXTURE = Path(__file__).parent / "fixtures" / "sample_repo"


def test_resolve_command_priority() -> None:
    static = collect_static_evidence(FIXTURE)
    opts = AuditOptions(target=str(FIXTURE), command="python custom.py")
    assert resolve_command(opts, static) == "python custom.py"

    opts = AuditOptions(target=str(FIXTURE))
    assert resolve_command(opts, static, {"command": "python from_yml.py"}) == (
        "python from_yml.py"
    )

    opts = AuditOptions(target=str(FIXTURE))
    assert resolve_command(opts, static) == static.candidate_command


def test_generate_dockerfile_contains_image_and_user() -> None:
    static = collect_static_evidence(FIXTURE)
    deps = analyze_dependencies(FIXTURE, static)
    text = _generate_dockerfile(deps, offline=False)
    assert "FROM python:3.11-slim" in text
    assert "requirements.txt" in text
    assert "USER 1000:1000" in text


def test_skip_sandbox_flag() -> None:
    static = collect_static_evidence(FIXTURE)
    deps = analyze_dependencies(FIXTURE, static)
    opts = AuditOptions(target=str(FIXTURE), skip_sandbox=True)
    ev = run_sandbox(FIXTURE, static, deps, opts)
    assert ev.skipped is True
    assert "skip-sandbox" in (ev.skip_reason or "")


def test_docker_unavailable_graceful() -> None:
    static = collect_static_evidence(FIXTURE)
    deps = analyze_dependencies(FIXTURE, static)
    opts = AuditOptions(target=str(FIXTURE), skip_sandbox=False)
    with patch(
        "reproaudit.sandbox_runner.docker_available",
        return_value=(False, "Docker indisponible: test"),
    ):
        ev = run_sandbox(FIXTURE, static, deps, opts)
    assert ev.skipped is True
    assert "Docker" in (ev.skip_reason or "")
    assert ev.command_resolved is not None


def test_hash_tree_and_match_scoring(tmp_path: Path) -> None:
    d1 = tmp_path / "a"
    d1.mkdir()
    (d1 / "out.txt").write_text("ok\n", encoding="utf-8")
    hashes = _hash_tree(d1)
    assert "out.txt" in hashes

    static = collect_static_evidence(FIXTURE)
    static.commit_or_hash = "x"
    deps = analyze_dependencies(FIXTURE, static)
    sandbox = SandboxEvidence(
        skipped=False,
        build_ok=True,
        command_resolved="python main.py",
        run1_exit=0,
        run2_exit=0,
        run1_hashes=hashes,
        run2_hashes=dict(hashes),
        hashes_match=True,
        expected_outputs_declared=False,
    )
    report = build_report(
        static, deps, sandbox, AuditOptions(target=str(FIXTURE))
    )
    by_id = {c.id: c for c in report.criteria}
    assert by_id["C8"].status == CriterionStatus.VERIFIED
    assert by_id["C9"].status == CriterionStatus.VERIFIED
    assert by_id["C11"].status == CriterionStatus.VERIFIED
    assert report.level == "N3"


def test_mocked_successful_sandbox(tmp_path: Path) -> None:
    static = collect_static_evidence(FIXTURE)
    deps = analyze_dependencies(FIXTURE, static)
    opts = AuditOptions(
        target=str(FIXTURE),
        skip_sandbox=False,
        output_dir=tmp_path / "out",
        command="python main.py",
    )

    fake_hashes = {"out.txt": "abc"}

    with (
        patch(
            "reproaudit.sandbox_runner.docker_available",
            return_value=(True, None),
        ),
        patch(
            "reproaudit.sandbox_runner._docker_build",
            return_value=(True, "built"),
        ),
        patch(
            "reproaudit.sandbox_runner._docker_run",
            side_effect=[
                (0, "ok1", False),
                (0, "ok2", False),
            ],
        ),
        patch(
            "reproaudit.sandbox_runner._hash_tree",
            return_value=fake_hashes,
        ),
        patch("reproaudit.sandbox_runner._docker_cleanup_image"),
    ):
        ev = run_sandbox(FIXTURE, static, deps, opts)

    assert ev.skipped is False
    assert ev.build_ok is True
    assert ev.run1_exit == 0
    assert ev.run2_exit == 0
    assert ev.hashes_match is True
