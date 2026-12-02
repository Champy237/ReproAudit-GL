"""Interface en ligne de commande ReproAudit-GL (Typer)."""

from __future__ import annotations

from pathlib import Path

import typer
from rich.console import Console

from reproaudit import __version__
from reproaudit.models import AuditOptions
from reproaudit.pipeline import run_audit

app = typer.Typer(
    name="reproaudit",
    help="Audit de la ré-exécutabilité technique des artefacts de recherche (Python).",
    no_args_is_help=True,
)
console = Console()


def _version_callback(value: bool) -> None:
    if value:
        console.print(f"ReproAudit-GL {__version__}")
        raise typer.Exit()


@app.callback()
def main(
    version: bool | None = typer.Option(
        None,
        "--version",
        "-V",
        callback=_version_callback,
        is_eager=True,
        help="Afficher la version.",
    ),
) -> None:
    """ReproAudit-GL — Groupe 15 / INF4027."""


@app.command("audit")
def audit(
    target: str = typer.Argument(..., help="URL Git, dossier local ou archive .zip"),
    output: Path = typer.Option(
        Path("audit_output"),
        "--output",
        "-o",
        help="Dossier de sortie des rapports.",
    ),
    command: str | None = typer.Option(
        None,
        "--command",
        "-c",
        help="Commande d'exécution forcée.",
    ),
    offline: bool = typer.Option(
        False,
        "--offline",
        help="Mode hors ligne (cache Docker / wheels).",
    ),
    skip_sandbox: bool = typer.Option(
        False,
        "--skip-sandbox",
        help="Analyse seule, sans Docker.",
    ),
    config: Path | None = typer.Option(
        None,
        "--config",
        help="Fichier reproaudit.yml externe (optionnel).",
    ),
    build_timeout: int = typer.Option(
        300,
        "--build-timeout",
        help="Timeout de construction Docker (secondes).",
    ),
    run_timeout: int = typer.Option(
        60,
        "--run-timeout",
        help="Timeout d'exécution (secondes).",
    ),
) -> None:
    """Lancer un audit sur une cible."""
    options = AuditOptions(
        target=target,
        output_dir=output,
        command=command,
        offline=offline,
        skip_sandbox=skip_sandbox,
        config=config,
        build_timeout=build_timeout,
        run_timeout=run_timeout,
    )
    try:
        run_audit(options)
    except (FileNotFoundError, ValueError, RuntimeError) as exc:
        console.print(f"[red]Erreur :[/red] {exc}")
        raise typer.Exit(code=1) from exc


@app.command("web")
def web(
    port: int = typer.Option(
        8765,
        "--port",
        min=1,
        max=65535,
        help="Port de l'interface web locale.",
    ),
) -> None:
    """Ouvrir l'interface web locale de ReproAudit-GL."""
    from reproaudit.web_app import serve

    try:
        serve(port)
    except OSError as exc:
        console.print(f"[red]Impossible de démarrer l'interface :[/red] {exc}")
        raise typer.Exit(code=1) from exc


if __name__ == "__main__":
    app()
