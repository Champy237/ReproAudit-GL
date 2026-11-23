"""Module 4b — export JSON / Markdown / HTML."""

from __future__ import annotations

import json
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape

from reproaudit.models import AuditReport, CriterionStatus

TEMPLATES_DIR = Path(__file__).parent / "templates"


def write_reports(report: AuditReport, output_dir: Path) -> dict[str, Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    paths = {
        "json": output_dir / "audit_report.json",
        "md": output_dir / "audit_report.md",
        "html": output_dir / "audit_report.html",
    }
    paths["json"].write_text(
        json.dumps(report_to_dict(report), indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    paths["md"].write_text(render_markdown(report), encoding="utf-8")
    paths["html"].write_text(render_html(report), encoding="utf-8")
    return paths


def report_to_dict(report: AuditReport) -> dict:
    return {
        "tool_version": report.tool_version,
        "grid_version": report.grid_version,
        "timestamp": report.timestamp,
        "target": {
            "input": report.target_input,
            "commit_or_hash": report.commit_or_hash,
            "mode": report.mode,
        },
        "level": report.level,
        "level_label": report.level_label,
        "indicative_score": report.indicative_score,
        "coverage": report.coverage,
        "criteria": [
            {
                "id": c.id,
                "name": c.name,
                "status": c.status.value,
                "weight": c.weight,
                "points": c.points,
                "evidence": c.evidence,
                "reason": c.reason,
            }
            for c in report.criteria
        ],
        "limitations": report.limitations,
    }


def render_markdown(report: AuditReport) -> str:
    score_line = (
        f"{report.indicative_score:.0f}/100 sur {report.coverage * 100:.0f} % du périmètre"
        if report.indicative_score is not None and report.coverage is not None
        else "n/a"
    )
    lines = [
        "# Rapport d'audit ReproAudit-GL",
        "",
        f"- **Outil** : {report.tool_version}",
        f"- **Grille** : {report.grid_version}",
        f"- **Date** : {report.timestamp}",
        f"- **Cible** : `{report.target_input}`",
        f"- **Commit / hash** : `{report.commit_or_hash}`",
        f"- **Mode** : {report.mode}",
        "",
        "## Synthèse",
        "",
        f"- **Niveau** : **{report.level}** — {report.level_label}",
        f"- **Score indicatif** : {score_line}",
        "",
        "## Critères",
        "",
        "| ID | Critère | État | Points | Preuve |",
        "|----|---------|------|--------|--------|",
    ]
    for c in report.criteria:
        evid = c.evidence.replace("|", "\\|")
        if c.reason:
            evid += f" _{c.reason}_"
        lines.append(
            f"| {c.id} | {c.name} | {c.status.value} | {c.points:.1f}/{c.weight} | {evid} |"
        )
    lines.extend(
        [
            "",
            "## Ce que cet audit ne vérifie pas",
            "",
        ]
    )
    for item in report.limitations:
        lines.append(f"- {item}")
    lines.append("")
    return "\n".join(lines)


def render_html(report: AuditReport) -> str:
    env = Environment(
        loader=FileSystemLoader(str(TEMPLATES_DIR)),
        autoescape=select_autoescape(["html", "xml"]),
    )
    template = env.get_template("report.html.j2")
    return template.render(report=report)


def status_label(status: CriterionStatus) -> str:
    return {
        CriterionStatus.VERIFIED: "Vérifié",
        CriterionStatus.FAILED: "Échec",
        CriterionStatus.NOT_EVALUABLE: "Non évaluable",
    }[status]
