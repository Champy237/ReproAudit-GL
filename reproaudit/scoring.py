"""Module 4a — grille C1–C12, niveau N0–N3, score indicatif."""

from __future__ import annotations

from datetime import UTC, datetime

from reproaudit import __version__
from reproaudit.models import (
    AuditOptions,
    AuditReport,
    CriterionResult,
    CriterionStatus,
    DependencyEvidence,
    SandboxEvidence,
    StaticEvidence,
)

GRID_VERSION = "grid-v0.9"

CRITERION_NAMES = {
    "C1": "Structure du README.md",
    "C2": "Licence et métadonnées",
    "C3": "Organisation, données, tests",
    "C4": "Archivage pérenne",
    "C5": "Déclaration de l'environnement",
    "C6": "Épinglage des versions",
    "C7": "Complétude des imports",
    "C8": "Construction de l'environnement",
    "C9": "Exécution sans erreur fatale",
    "C10": "Déterminisme (statique) et portabilité",
    "C11": "Stabilité observée",
    "C12": "Conformité aux sorties attendues",
}

WEIGHTS = {
    "C1": 10,
    "C2": 5,
    "C3": 10,
    "C4": 5,
    "C5": 10,
    "C6": 10,
    "C7": 10,
    "C8": 10,
    "C9": 15,
    "C10": 5,
    "C11": 5,
    "C12": 5,
}

LEVEL_LABELS = {
    "N3": "Ré-exécutable et stable",
    "N2": "Ré-exécutable",
    "N1": "Documenté, non exécuté",
    "N0": "Non exploitable",
    "not_evaluable": "Non évaluable (hors échelle)",
}


def build_report(
    static: StaticEvidence,
    deps: DependencyEvidence,
    sandbox: SandboxEvidence,
    options: AuditOptions,
) -> AuditReport:
    criteria = [
        _score_c1(static),
        _score_c2(static),
        _score_c3(static),
        _score_c4(static),
        _score_c5(static, deps),
        _score_c6(deps),
        _score_c7(deps),
        _score_c8(static, deps, sandbox, options),
        _score_c9(static, sandbox, options),
        _score_c10(static),
        _score_c11(sandbox),
        _score_c12(sandbox),
    ]
    by_id = {c.id: c for c in criteria}
    level = derive_level(by_id)
    score, coverage = compute_score(criteria)

    mode = "skip-sandbox" if options.skip_sandbox or sandbox.skipped else (
        "offline" if options.offline else "online"
    )

    return AuditReport(
        tool_version=__version__,
        grid_version=GRID_VERSION,
        timestamp=datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        target_input=options.target,
        commit_or_hash=static.commit_or_hash,
        mode=mode,
        level=level,
        level_label=LEVEL_LABELS.get(level or "", level),
        indicative_score=score,
        coverage=coverage,
        criteria=criteria,
        limitations=_limitations(static, deps, sandbox, options),
    )


def derive_level(by_id: dict[str, CriterionResult]) -> str:
    """Règles N0–N3 (ordre fixe). C9 non évaluable → hors échelle."""
    c9 = by_id["C9"]
    if c9.status == CriterionStatus.NOT_EVALUABLE:
        return "not_evaluable"

    def ok(cid: str) -> bool:
        return by_id[cid].status == CriterionStatus.VERIFIED

    if ok("C9") and (ok("C11") or ok("C12")):
        return "N3"
    if ok("C8") and ok("C9"):
        return "N2"
    if ok("C5") and sum(ok(c) for c in ("C1", "C2", "C3")) >= 2:
        return "N1"
    return "N0"


def compute_score(criteria: list[CriterionResult]) -> tuple[float | None, float]:
    """Score indicatif + couverture. Non évaluable hors dénominateur."""
    evaluable = [c for c in criteria if c.status != CriterionStatus.NOT_EVALUABLE]
    denom = sum(c.weight for c in evaluable)
    coverage = denom / 100.0
    if denom == 0:
        return None, coverage
    obtained = sum(c.points for c in evaluable)
    return round(100.0 * obtained / denom, 1), round(coverage, 3)


def status_of(report: AuditReport, criterion_id: str) -> CriterionStatus:
    for c in report.criteria:
        if c.id == criterion_id:
            return c.status
    raise KeyError(criterion_id)


# --- Critères ------------------------------------------------------------


def _result(
    cid: str,
    status: CriterionStatus,
    points: float,
    evidence: str,
    reason: str | None = None,
) -> CriterionResult:
    weight = WEIGHTS[cid]
    return CriterionResult(
        id=cid,
        name=CRITERION_NAMES[cid],
        status=status,
        weight=weight,
        points=min(max(points, 0.0), float(weight)),
        evidence=evidence,
        reason=reason,
    )


def _score_c1(static: StaticEvidence) -> CriterionResult:
    points = 0.0
    parts: list[str] = []
    if static.has_readme:
        points += 4
        parts.append("README présent")
    if "Installation" in static.readme_sections:
        points += 3
        parts.append("section Installation")
    if "Execution" in static.readme_sections:
        points += 3
        parts.append("section Exécution")
    status = (
        CriterionStatus.VERIFIED
        if points >= WEIGHTS["C1"]
        else CriterionStatus.FAILED
    )
    return _result("C1", status, points, ", ".join(parts) or "README absent")


def _score_c2(static: StaticEvidence) -> CriterionResult:
    if static.has_license or static.has_citation_cff:
        return _result(
            "C2",
            CriterionStatus.VERIFIED,
            5,
            static.license_path or "CITATION.cff",
        )
    return _result("C2", CriterionStatus.FAILED, 0, "Aucune licence / CITATION.cff")


def _score_c3(static: StaticEvidence) -> CriterionResult:
    points = 0.0
    parts: list[str] = []
    if static.has_structured_dirs:
        points += 4
        parts.append("dossiers: " + ", ".join(static.structure_dirs))
    if static.has_data_sample or static.has_download_script:
        points += 3
        parts.append("données ou script de téléchargement")
    if static.has_tests:
        points += 3
        parts.append("tests présents")
    status = (
        CriterionStatus.VERIFIED
        if points >= WEIGHTS["C3"]
        else CriterionStatus.FAILED
    )
    return _result("C3", status, points, "; ".join(parts) or "structure insuffisante")


def _score_c4(static: StaticEvidence) -> CriterionResult:
    if static.archival_ids:
        return _result(
            "C4",
            CriterionStatus.VERIFIED,
            5,
            ", ".join(static.archival_ids),
        )
    return _result(
        "C4",
        CriterionStatus.FAILED,
        0,
        "Aucun DOI / Software Heritage détecté",
    )


def _score_c5(static: StaticEvidence, deps: DependencyEvidence) -> CriterionResult:
    if not static.language_supported:
        return _result(
            "C5",
            CriterionStatus.NOT_EVALUABLE,
            0,
            "Langage non pris en charge",
            reason="Langage non pris en charge",
        )
    if deps.has_dockerfile:
        return _result(
            "C5",
            CriterionStatus.VERIFIED,
            10,
            "Dockerfile (+10); fichiers: " + ", ".join(deps.env_files),
        )
    if deps.env_files or deps.has_requirements_txt or deps.has_pyproject_toml or deps.has_environment_yml:
        return _result(
            "C5",
            CriterionStatus.VERIFIED,
            7,
            "Fichier(s) de dépendances: " + ", ".join(deps.env_files),
        )
    return _result(
        "C5",
        CriterionStatus.FAILED,
        0,
        "Aucun Dockerfile ni fichier de dépendances",
    )


def _score_c6(deps: DependencyEvidence) -> CriterionResult:
    if deps.total_deps == 0 and not deps.third_party_imports:
        return _result(
            "C6",
            CriterionStatus.NOT_EVALUABLE,
            0,
            "Aucune dépendance déclarée et aucun import tiers",
            reason="Aucune dépendance déclarée et aucun import tiers",
        )
    if deps.total_deps == 0:
        return _result(
            "C6",
            CriterionStatus.FAILED,
            0,
            "Imports tiers présents mais aucune dépendance déclarée",
        )
    ratio = deps.pin_ratio or 0.0
    points = 10.0 * ratio
    status = (
        CriterionStatus.VERIFIED
        if ratio >= 1.0
        else CriterionStatus.FAILED
    )
    evidence = (
        f"Épinglage {deps.pinned_count}/{deps.total_deps} ({ratio:.0%}); "
        f"non épinglées: {', '.join(deps.unpinned_packages) or '—'}"
    )
    return _result("C6", status, points, evidence)


def _score_c7(deps: DependencyEvidence) -> CriterionResult:
    has_dep_file = (
        deps.has_requirements_txt
        or deps.has_pyproject_toml
        or deps.has_environment_yml
    )
    if not has_dep_file:
        return _result(
            "C7",
            CriterionStatus.NOT_EVALUABLE,
            0,
            "Fichier de dépendances absent (déjà sanctionné par C5)",
            reason="Fichier de dépendances absent",
        )
    if not deps.missing_declarations:
        return _result(
            "C7",
            CriterionStatus.VERIFIED,
            10,
            "Tous les imports tiers sont déclarés",
        )
    return _result(
        "C7",
        CriterionStatus.FAILED,
        0,
        "Imports non déclarés: " + ", ".join(deps.missing_declarations),
    )


def _score_c8(
    static: StaticEvidence,
    deps: DependencyEvidence,
    sandbox: SandboxEvidence,
    options: AuditOptions,
) -> CriterionResult:
    blockers = _exec_blockers(static, deps, sandbox, options)
    if blockers:
        return _result(
            "C8",
            CriterionStatus.NOT_EVALUABLE,
            0,
            blockers[0],
            reason=blockers[0],
        )
    if sandbox.build_ok is True:
        return _result("C8", CriterionStatus.VERIFIED, 10, "Construction réussie")
    if sandbox.build_ok is False:
        return _result(
            "C8",
            CriterionStatus.FAILED,
            0,
            "Échec de construction",
            reason="docker build / install en échec",
        )
    return _result(
        "C8",
        CriterionStatus.NOT_EVALUABLE,
        0,
        sandbox.skip_reason or "Sandbox non exécutée",
        reason=sandbox.skip_reason or "Sandbox non exécutée",
    )


def _score_c9(
    static: StaticEvidence,
    sandbox: SandboxEvidence,
    options: AuditOptions,
) -> CriterionResult:
    # Résolution commande (sans encore exécuter)
    command = (
        options.command
        or sandbox.command_resolved
        or static.candidate_command
    )
    if static.needs_gpu:
        return _result(
            "C9",
            CriterionStatus.NOT_EVALUABLE,
            0,
            "GPU requis",
            reason="GPU requis",
        )
    if static.needs_external_data_or_keys:
        return _result(
            "C9",
            CriterionStatus.NOT_EVALUABLE,
            0,
            "Données externes ou clés d'API requises",
            reason="Données externes ou clés d'API requises",
        )
    if not static.language_supported:
        return _result(
            "C9",
            CriterionStatus.NOT_EVALUABLE,
            0,
            "Langage non pris en charge",
            reason="Langage non pris en charge",
        )
    if options.skip_sandbox or sandbox.skipped:
        # Pas de commande claire → motif plus précis
        if not command and not static.has_tests:
            return _result(
                "C9",
                CriterionStatus.NOT_EVALUABLE,
                0,
                "Aucune commande d'exécution identifiée",
                reason="Aucune commande d'exécution identifiée",
            )
        return _result(
            "C9",
            CriterionStatus.NOT_EVALUABLE,
            0,
            sandbox.skip_reason or "Sandbox désactivée (--skip-sandbox)",
            reason=sandbox.skip_reason or "Sandbox désactivée",
        )
    if not command and not static.has_tests:
        return _result(
            "C9",
            CriterionStatus.NOT_EVALUABLE,
            0,
            "Aucune commande d'exécution identifiée",
            reason="Aucune commande d'exécution identifiée",
        )
    if sandbox.timed_out:
        return _result(
            "C9",
            CriterionStatus.NOT_EVALUABLE,
            0,
            "Timeout d'exécution (non conclusif)",
            reason="Timeout d'exécution",
        )
    if sandbox.run1_exit == 0:
        return _result(
            "C9",
            CriterionStatus.VERIFIED,
            15,
            f"Commande OK (exit 0): {command}",
        )
    if sandbox.run1_exit is not None:
        return _result(
            "C9",
            CriterionStatus.FAILED,
            0,
            f"Échec exécution (exit {sandbox.run1_exit}): {command}",
        )
    return _result(
        "C9",
        CriterionStatus.NOT_EVALUABLE,
        0,
        "Exécution non réalisée",
        reason="Exécution non réalisée",
    )


def _score_c10(static: StaticEvidence) -> CriterionResult:
    if not static.language_supported:
        return _result(
            "C10",
            CriterionStatus.NOT_EVALUABLE,
            0,
            "Langage non pris en charge",
            reason="Langage non pris en charge",
        )
    points = 0.0
    parts: list[str] = []
    if static.seeds:
        points += 3
        parts.append(f"{len(static.seeds)} graine(s)")
    else:
        parts.append("aucune graine")
    if not static.absolute_paths:
        points += 2
        parts.append("pas de chemin absolu")
    else:
        parts.append(f"{len(static.absolute_paths)} chemin(s) absolu(s)")
    status = (
        CriterionStatus.VERIFIED
        if points >= WEIGHTS["C10"]
        else CriterionStatus.FAILED
    )
    return _result("C10", status, points, "; ".join(parts))


def _score_c11(sandbox: SandboxEvidence) -> CriterionResult:
    if sandbox.skipped:
        return _result(
            "C11",
            CriterionStatus.NOT_EVALUABLE,
            0,
            sandbox.skip_reason or "Sandbox non exécutée",
            reason="C9 non évaluable ou sandbox absente",
        )
    if sandbox.run1_exit != 0:
        return _result(
            "C11",
            CriterionStatus.NOT_EVALUABLE,
            0,
            "C9 en échec ou non conclu",
            reason="C9 non évaluable ou en échec",
        )
    if not sandbox.run1_hashes and not sandbox.run2_hashes:
        return _result(
            "C11",
            CriterionStatus.NOT_EVALUABLE,
            0,
            "Aucun fichier de sortie",
            reason="Aucun fichier de sortie",
        )
    if sandbox.hashes_match is True:
        return _result(
            "C11",
            CriterionStatus.VERIFIED,
            5,
            "SHA-256 identiques entre les deux exécutions",
        )
    return _result(
        "C11",
        CriterionStatus.FAILED,
        0,
        "SHA-256 différents entre run1 et run2",
    )


def _score_c12(sandbox: SandboxEvidence) -> CriterionResult:
    if not sandbox.expected_outputs_declared:
        return _result(
            "C12",
            CriterionStatus.NOT_EVALUABLE,
            0,
            "Aucune sortie attendue déclarée",
            reason="Aucune sortie attendue déclarée",
        )
    if sandbox.skipped:
        return _result(
            "C12",
            CriterionStatus.NOT_EVALUABLE,
            0,
            sandbox.skip_reason or "Sandbox non exécutée",
            reason="Sandbox non exécutée",
        )
    if sandbox.expected_outputs_match is True:
        return _result(
            "C12",
            CriterionStatus.VERIFIED,
            5,
            "Sorties conformes à reproaudit.yml",
        )
    return _result(
        "C12",
        CriterionStatus.FAILED,
        0,
        "Sorties non conformes aux valeurs déclarées",
    )


def _exec_blockers(
    static: StaticEvidence,
    deps: DependencyEvidence,
    sandbox: SandboxEvidence,
    options: AuditOptions,
) -> list[str]:
    reasons: list[str] = []
    if options.skip_sandbox or sandbox.skipped:
        reasons.append(sandbox.skip_reason or "Sandbox désactivée (--skip-sandbox)")
    if static.needs_gpu:
        reasons.append("GPU requis")
    if static.needs_external_data_or_keys:
        reasons.append("Données externes ou clés d'API requises")
    if deps.python_image_available is False:
        reasons.append("Version Python non disponible")
    if options.offline and deps.python_image_available is False:
        reasons.append("Mode hors ligne sans cache compatible")
    return reasons


def _limitations(
    static: StaticEvidence,
    deps: DependencyEvidence,
    sandbox: SandboxEvidence,
    options: AuditOptions,
) -> list[str]:
    items = [
        "Ne certifie pas la validité scientifique des résultats",
        "N'attribue aucun badge ACM",
        "Mesure la ré-exécutabilité technique, pas la reproductibilité complète",
    ]
    if options.skip_sandbox or sandbox.skipped:
        items.append("Sandbox Docker non exécutée : C8/C9/C11 non évalués dynamiquement")
    if static.needs_gpu:
        items.append("Dépôt signalé comme nécessitant un GPU")
    if not static.language_supported:
        items.append("Langage hors périmètre MVP (Python uniquement)")
    if deps.missing_declarations:
        items.append(
            "Imports non déclarés détectés: " + ", ".join(deps.missing_declarations)
        )
    return items
