"""Orchestrateur du pipeline d'audit."""

from __future__ import annotations

import json
from pathlib import Path

from rich.console import Console
from rich.table import Table

from reproaudit.dependency_analyzer import (
    analyze_dependencies,
    dependency_evidence_to_dict,
)
from reproaudit.models import (
    AuditOptions,
    AuditReport,
    CriterionStatus,
    DependencyEvidence,
    StaticEvidence,
)
from reproaudit.report_generator import write_reports
from reproaudit.sandbox_runner import run_sandbox, sandbox_evidence_to_dict
from reproaudit.scoring import build_report
from reproaudit.static_analyzer import analyze_static, evidence_to_dict

console = Console()


def run_audit(options: AuditOptions) -> AuditReport:
    """Enchaîne M1 → M2 → M3 → M4."""
    static = analyze_static(options.target)
    assert static.local_path is not None

    deps = analyze_dependencies(
        static.local_path,
        static,
        language_supported=static.language_supported,
    )

    console.print("\n[bold]Module 3 — sandbox Docker[/bold]")
    if options.skip_sandbox:
        console.print("[yellow]Sandbox désactivée (--skip-sandbox).[/yellow]")
    sandbox = run_sandbox(static.local_path, static, deps, options)
    if sandbox.skipped:
        console.print(f"[yellow]Ignorée :[/yellow] {sandbox.skip_reason}")
    else:
        console.print(
            f"Build={'OK' if sandbox.build_ok else 'échec'} | "
            f"cmd={sandbox.command_resolved} | "
            f"exit1={sandbox.run1_exit} exit2={sandbox.run2_exit} | "
            f"hashes_match={sandbox.hashes_match}"
        )

    report = build_report(static, deps, sandbox, options)

    options.output_dir.mkdir(parents=True, exist_ok=True)
    (options.output_dir / "static_evidence.json").write_text(
        json.dumps(evidence_to_dict(static), indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    (options.output_dir / "dependency_evidence.json").write_text(
        json.dumps(dependency_evidence_to_dict(deps), indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    (options.output_dir / "sandbox_evidence.json").write_text(
        json.dumps(sandbox_evidence_to_dict(sandbox), indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    paths = write_reports(report, options.output_dir)

    _print_static_summary(static)
    _print_deps_summary(deps)
    _print_report_summary(report, paths)
    return report


def _print_static_summary(ev: StaticEvidence) -> None:
    console.print("\n[bold]Module 1 — analyse statique[/bold]")
    console.print(f"Cible : {ev.local_path} ({ev.source_kind})")
    console.print(
        f"README={'oui' if ev.has_readme else 'non'} | "
        f"Licence={'oui' if ev.has_license else 'non'} | "
        f"Commande={ev.candidate_command or '—'} | "
        f"Graines={len(ev.seeds)}"
    )


def _print_deps_summary(ev: DependencyEvidence) -> None:
    console.print("\n[bold]Module 2 — dépendances[/bold]")
    ratio = f"{ev.pin_ratio:.0%}" if ev.pin_ratio is not None else "n/a"
    console.print(
        f"Fichiers={', '.join(ev.env_files) or '—'} | "
        f"Épinglage={ev.pinned_count}/{ev.total_deps} ({ratio}) | "
        f"Manquants={', '.join(ev.missing_declarations) or '—'} | "
        f"Image={ev.suggested_image or '—'}"
    )


def _print_report_summary(report: AuditReport, paths: dict[str, Path]) -> None:
    console.print("\n[bold]Module 4 — scoring & rapports[/bold]")
    score = (
        f"{report.indicative_score:.0f}/100 sur {report.coverage * 100:.0f} %"
        if report.indicative_score is not None and report.coverage is not None
        else "n/a"
    )
    console.print(f"Niveau : [bold]{report.level}[/bold] — {report.level_label}")
    console.print(f"Score indicatif : {score}")

    table = Table(title="Critères")
    table.add_column("ID")
    table.add_column("État")
    table.add_column("Pts")
    table.add_column("Preuve")
    for c in report.criteria:
        style = {
            CriterionStatus.VERIFIED: "green",
            CriterionStatus.FAILED: "red",
            CriterionStatus.NOT_EVALUABLE: "yellow",
        }[c.status]
        table.add_row(
            c.id,
            f"[{style}]{c.status.value}[/{style}]",
            f"{c.points:.1f}/{c.weight}",
            (c.evidence[:80] + "…") if len(c.evidence) > 80 else c.evidence,
        )
    console.print(table)
    console.print(
        f"\nRapports : [cyan]{paths['json']}[/cyan] | "
        f"[cyan]{paths['md']}[/cyan] | [cyan]{paths['html']}[/cyan]"
    )
