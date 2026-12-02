"""Tests smoke — CLI et version."""

from reproaudit import __version__
from reproaudit.cli import app
from typer.testing import CliRunner

runner = CliRunner()


def test_version_constant() -> None:
    assert __version__ == "0.1.1"


def test_cli_help() -> None:
    result = runner.invoke(app, ["--help"])
    assert result.exit_code == 0
    assert "reproaudit" in result.stdout.lower() or "Audit" in result.stdout


def test_audit_help() -> None:
    result = runner.invoke(app, ["audit", "--help"])
    assert result.exit_code == 0
    assert "--skip-sandbox" in result.stdout
    assert "--offline" in result.stdout
