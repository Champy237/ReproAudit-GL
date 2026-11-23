"""Structures de données partagées."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import StrEnum
from pathlib import Path
from typing import Any


class CriterionStatus(StrEnum):
    VERIFIED = "verified"
    FAILED = "failed"
    NOT_EVALUABLE = "not_evaluable"


class PinKind(StrEnum):
    PINNED = "pinned"
    CONSTRAINED = "constrained"
    UNCONSTRAINED = "unconstrained"


@dataclass
class AuditOptions:
    """Options CLI pour un audit."""

    target: str
    output_dir: Path = Path("audit_output")
    command: str | None = None
    offline: bool = False
    skip_sandbox: bool = False
    config: Path | None = None
    build_timeout: int = 300
    run_timeout: int = 60


@dataclass
class SeedHit:
    file: str
    line: int
    snippet: str


@dataclass
class PathHit:
    file: str
    line: int
    snippet: str


@dataclass
class StaticEvidence:
    """Preuves du Module 1 — analyse statique et documentaire."""

    local_path: Path | None = None
    commit_or_hash: str | None = None
    source_kind: str = "local"

    has_readme: bool = False
    readme_path: str | None = None
    readme_sections: list[str] = field(default_factory=list)
    candidate_command: str | None = None

    has_license: bool = False
    license_path: str | None = None
    has_citation_cff: bool = False

    has_structured_dirs: bool = False
    structure_dirs: list[str] = field(default_factory=list)
    has_data_sample: bool = False
    has_download_script: bool = False
    has_tests: bool = False

    seeds: list[SeedHit] = field(default_factory=list)
    absolute_paths: list[PathHit] = field(default_factory=list)
    python_files: list[str] = field(default_factory=list)
    notebook_files: list[str] = field(default_factory=list)
    imports: list[str] = field(default_factory=list)

    archival_ids: list[str] = field(default_factory=list)

    language_supported: bool = True
    needs_gpu: bool = False
    needs_external_data_or_keys: bool = False
    not_evaluable_reasons: list[str] = field(default_factory=list)

    extras: dict[str, Any] = field(default_factory=dict)


@dataclass
class DeclaredDependency:
    name: str
    specifier: str
    kind: PinKind
    source_file: str


@dataclass
class DependencyEvidence:
    """Preuves du Module 2 — dépendances et environnement."""

    has_requirements_txt: bool = False
    has_pyproject_toml: bool = False
    has_environment_yml: bool = False
    has_dockerfile: bool = False
    env_files: list[str] = field(default_factory=list)

    dependencies: list[DeclaredDependency] = field(default_factory=list)
    pinned_count: int = 0
    total_deps: int = 0
    pin_ratio: float | None = None
    unpinned_packages: list[str] = field(default_factory=list)

    declared_packages: list[str] = field(default_factory=list)
    third_party_imports: list[str] = field(default_factory=list)
    missing_declarations: list[str] = field(default_factory=list)

    python_requires: str | None = None
    suggested_image: str | None = None
    python_image_available: bool | None = None
    not_evaluable_reasons: list[str] = field(default_factory=list)

    extras: dict[str, Any] = field(default_factory=dict)


@dataclass
class SandboxEvidence:
    """Preuves du Module 3 (rempli en 6.4)."""

    skipped: bool = True
    skip_reason: str | None = "sandbox non exécutée (phase 6.3 / --skip-sandbox)"
    build_ok: bool | None = None
    build_log: str | None = None
    command_resolved: str | None = None
    run1_exit: int | None = None
    run2_exit: int | None = None
    run1_hashes: dict[str, str] = field(default_factory=dict)
    run2_hashes: dict[str, str] = field(default_factory=dict)
    hashes_match: bool | None = None
    expected_outputs_declared: bool = False
    expected_outputs_match: bool | None = None
    timed_out: bool = False
    extras: dict[str, Any] = field(default_factory=dict)


@dataclass
class CriterionResult:
    id: str
    name: str
    status: CriterionStatus
    weight: int
    points: float
    evidence: str
    reason: str | None = None


@dataclass
class AuditReport:
    """Rapport final Module 4."""

    tool_version: str = "0.1.0"
    grid_version: str = "grid-v0.9"
    timestamp: str | None = None
    target_input: str | None = None
    commit_or_hash: str | None = None
    mode: str | None = None
    level: str | None = None  # N0|N1|N2|N3|not_evaluable
    level_label: str | None = None
    indicative_score: float | None = None
    coverage: float | None = None
    criteria: list[CriterionResult] = field(default_factory=list)
    limitations: list[str] = field(default_factory=list)
