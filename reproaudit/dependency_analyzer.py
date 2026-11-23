"""Module 2 — analyse des dépendances et de l'environnement."""

from __future__ import annotations

import re
import tomllib
from pathlib import Path

from packaging.requirements import InvalidRequirement, Requirement

from reproaudit.models import (
    DeclaredDependency,
    DependencyEvidence,
    PinKind,
    StaticEvidence,
)

# Images Python pré-cachées typiques (MVP) — sélection logique uniquement.
CACHED_PYTHON_IMAGES = {
    "3.9": "python:3.9-slim",
    "3.10": "python:3.10-slim",
    "3.11": "python:3.11-slim",
    "3.12": "python:3.12-slim",
}
DEFAULT_IMAGE = "python:3.11-slim"

# Correspondance module importé → nom de paquet PyPI (non exhaustive).
MODULE_TO_PACKAGE: dict[str, str] = {
    "sklearn": "scikit-learn",
    "skimage": "scikit-image",
    "cv2": "opencv-python",
    "PIL": "Pillow",
    "yaml": "PyYAML",
    "bs4": "beautifulsoup4",
    "dateutil": "python-dateutil",
    "dotenv": "python-dotenv",
    "git": "GitPython",
    "serial": "pyserial",
    "wx": "wxPython",
    "gi": "PyGObject",
    "AttrDict": "attrdict",
    "torchvision": "torchvision",
    "torchaudio": "torchaudio",
    "tensorflow": "tensorflow",
    "jax": "jax",
    "flax": "flax",
    "transformers": "transformers",
    "datasets": "datasets",
    "nbformat": "nbformat",
}

PYTHON_VERSION_RE = re.compile(r"(\d+\.\d+)")


def analyze_dependencies(
    root: Path,
    static: StaticEvidence | None = None,
    *,
    language_supported: bool = True,
) -> DependencyEvidence:
    """Point d'entrée Module 2."""
    ev = DependencyEvidence()
    if not language_supported or (static and not static.language_supported):
        ev.not_evaluable_reasons.append("Langage non pris en charge")
        return ev

    _detect_env_files(root, ev)
    _parse_all_dependencies(root, ev)
    _compute_pin_stats(ev)

    imports = list(static.imports) if static else []
    local_modules = _local_top_level_modules(root)
    _compare_imports(imports, ev, local_modules=local_modules)
    _resolve_python_version(root, ev)
    return ev


def dependency_evidence_to_dict(ev: DependencyEvidence) -> dict:
    return {
        "env_files": ev.env_files,
        "has_requirements_txt": ev.has_requirements_txt,
        "has_pyproject_toml": ev.has_pyproject_toml,
        "has_environment_yml": ev.has_environment_yml,
        "has_dockerfile": ev.has_dockerfile,
        "dependencies": [
            {
                "name": d.name,
                "specifier": d.specifier,
                "kind": d.kind.value,
                "source_file": d.source_file,
            }
            for d in ev.dependencies
        ],
        "pinned_count": ev.pinned_count,
        "total_deps": ev.total_deps,
        "pin_ratio": ev.pin_ratio,
        "unpinned_packages": ev.unpinned_packages,
        "declared_packages": ev.declared_packages,
        "third_party_imports": ev.third_party_imports,
        "missing_declarations": ev.missing_declarations,
        "python_requires": ev.python_requires,
        "suggested_image": ev.suggested_image,
        "python_image_available": ev.python_image_available,
        "not_evaluable_reasons": ev.not_evaluable_reasons,
    }


# --- Détection fichiers --------------------------------------------------


def _detect_env_files(root: Path, ev: DependencyEvidence) -> None:
    checks = [
        ("requirements.txt", "has_requirements_txt"),
        ("pyproject.toml", "has_pyproject_toml"),
        ("environment.yml", "has_environment_yml"),
        ("environment.yaml", "has_environment_yml"),
        ("Dockerfile", "has_dockerfile"),
    ]
    for name, attr in checks:
        path = root / name
        if path.is_file():
            setattr(ev, attr, True)
            if name not in ev.env_files:
                ev.env_files.append(name)
    # requirements*.txt supplémentaires
    for path in sorted(root.glob("requirements*.txt")):
        rel = path.name
        if rel not in ev.env_files:
            ev.env_files.append(rel)
            ev.has_requirements_txt = True


# --- Parsing dépendances -------------------------------------------------


def _parse_all_dependencies(root: Path, ev: DependencyEvidence) -> None:
    for name in list(ev.env_files):
        path = root / name
        if not path.is_file():
            continue
        if name.startswith("requirements") and name.endswith(".txt"):
            ev.dependencies.extend(_parse_requirements_txt(path))
        elif name == "pyproject.toml":
            ev.dependencies.extend(_parse_pyproject(path))
        elif name in {"environment.yml", "environment.yaml"}:
            ev.dependencies.extend(_parse_environment_yml(path))
        elif name == "Dockerfile":
            ev.dependencies.extend(_parse_dockerfile_pip(path))


def _classify_specifier(spec: str) -> PinKind:
    spec = spec.strip()
    if not spec:
        return PinKind.UNCONSTRAINED
    if "==" in spec and ">=" not in spec and "~=" not in spec:
        # packaging may give "==1.2.3"
        return PinKind.PINNED
    return PinKind.CONSTRAINED


def _parse_requirement_line(line: str, source: str) -> DeclaredDependency | None:
    raw = line.strip()
    if not raw or raw.startswith("#"):
        return None
    if raw.startswith(("-", "--")):
        return None
    # ignore extras files / editable local without name parsing failure
    raw = raw.split(";")[0].strip()
    try:
        req = Requirement(raw)
    except InvalidRequirement:
        return None
    spec = str(req.specifier) if req.specifier else ""
    return DeclaredDependency(
        name=req.name,
        specifier=spec,
        kind=_classify_specifier(spec),
        source_file=source,
    )


def _parse_requirements_txt(path: Path) -> list[DeclaredDependency]:
    deps: list[DeclaredDependency] = []
    text = path.read_text(encoding="utf-8", errors="replace")
    for line in text.splitlines():
        dep = _parse_requirement_line(line, path.name)
        if dep:
            deps.append(dep)
    return deps


def _parse_pyproject(path: Path) -> list[DeclaredDependency]:
    deps: list[DeclaredDependency] = []
    try:
        data = tomllib.loads(path.read_text(encoding="utf-8", errors="replace"))
    except Exception:
        return deps

    project = data.get("project") or {}
    for item in project.get("dependencies") or []:
        dep = _parse_requirement_line(str(item), path.name)
        if dep:
            deps.append(dep)

    # optional-dependencies : on les inclut (visibilité)
    opt = project.get("optional-dependencies") or {}
    if isinstance(opt, dict):
        for group_deps in opt.values():
            for item in group_deps or []:
                dep = _parse_requirement_line(str(item), path.name)
                if dep:
                    deps.append(dep)

    poetry = (data.get("tool") or {}).get("poetry") or {}
    poetry_deps = poetry.get("dependencies") or {}
    if isinstance(poetry_deps, dict):
        for name, val in poetry_deps.items():
            if name.lower() == "python":
                continue
            spec = ""
            if isinstance(val, str):
                spec = val if val == "*" else val
                if spec == "*":
                    spec = ""
                elif not any(op in spec for op in ("=", "<", ">", "~", "!")):
                    spec = f"=={spec}"
            elif isinstance(val, dict):
                spec = str(val.get("version") or "")
            kind = _classify_specifier(spec.replace("^", ">=").replace("~", "~="))
            if spec.startswith("^") or spec.startswith("~"):
                kind = PinKind.CONSTRAINED
            deps.append(
                DeclaredDependency(
                    name=name,
                    specifier=spec,
                    kind=kind if spec else PinKind.UNCONSTRAINED,
                    source_file=path.name,
                )
            )
    return deps


def _parse_environment_yml(path: Path) -> list[DeclaredDependency]:
    deps: list[DeclaredDependency] = []
    try:
        import yaml
    except ImportError:  # pragma: no cover
        return deps
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8", errors="replace")) or {}
    except Exception:
        return deps

    for item in data.get("dependencies") or []:
        if isinstance(item, str):
            if item.startswith("python"):
                continue
            # conda style: numpy=1.2.3 or numpy
            if "=" in item and not item.startswith("pip"):
                name, _, ver = item.partition("=")
                deps.append(
                    DeclaredDependency(
                        name=name.strip(),
                        specifier=f"=={ver.strip()}" if ver else "",
                        kind=PinKind.PINNED if ver else PinKind.UNCONSTRAINED,
                        source_file=path.name,
                    )
                )
            elif not item.startswith("pip"):
                deps.append(
                    DeclaredDependency(
                        name=item.strip(),
                        specifier="",
                        kind=PinKind.UNCONSTRAINED,
                        source_file=path.name,
                    )
                )
        elif isinstance(item, dict) and "pip" in item:
            for pip_item in item.get("pip") or []:
                dep = _parse_requirement_line(str(pip_item), path.name)
                if dep:
                    deps.append(dep)
    return deps


def _parse_dockerfile_pip(path: Path) -> list[DeclaredDependency]:
    """Extrait les paquets d'éventuels `pip install` inline (heuristique)."""
    deps: list[DeclaredDependency] = []
    text = path.read_text(encoding="utf-8", errors="replace")
    for match in re.finditer(r"pip3?\s+install\s+([^\n\\]+)", text, re.I):
        chunk = match.group(1)
        if "-r" in chunk or "--requirement" in chunk:
            continue
        for token in chunk.split():
            if token.startswith("-"):
                continue
            dep = _parse_requirement_line(token, path.name)
            if dep:
                deps.append(dep)
    return deps


def _compute_pin_stats(ev: DependencyEvidence) -> None:
    # déduplique par nom (conserve le plus strict si possible)
    by_name: dict[str, DeclaredDependency] = {}
    for dep in ev.dependencies:
        key = dep.name.lower()
        prev = by_name.get(key)
        if prev is None or (
            dep.kind == PinKind.PINNED and prev.kind != PinKind.PINNED
        ):
            by_name[key] = dep
    unique = list(by_name.values())
    ev.dependencies = unique
    ev.total_deps = len(unique)
    ev.pinned_count = sum(1 for d in unique if d.kind == PinKind.PINNED)
    ev.unpinned_packages = sorted(
        d.name for d in unique if d.kind != PinKind.PINNED
    )
    ev.declared_packages = sorted({d.name.lower() for d in unique})
    ev.pin_ratio = (
        (ev.pinned_count / ev.total_deps) if ev.total_deps > 0 else None
    )


# --- Imports vs déclarations --------------------------------------------


def _stdlib_modules() -> set[str]:
    try:
        from stdlib_list import stdlib_list

        return set(stdlib_list())
    except Exception:
        import sys

        return set(sys.stdlib_module_names)


def _normalize_package_name(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).lower()


def _import_to_package(module: str) -> str:
    top = module.split(".")[0]
    mapped = MODULE_TO_PACKAGE.get(top, top)
    return _normalize_package_name(mapped)


def _local_top_level_modules(root: Path) -> set[str]:
    """Modules/paquets locaux du dépôt (ne sont pas des deps PyPI)."""
    local: set[str] = set()
    for path in root.iterdir():
        if path.name.startswith("."):
            continue
        if path.is_dir() and ((path / "__init__.py").exists() or path.name in {"src"}):
            local.add(path.name)
            # sous-modules directement sous src/
            if path.name == "src":
                for child in path.iterdir():
                    if child.suffix == ".py" and child.name != "__init__.py":
                        local.add(child.stem)
                    elif child.is_dir():
                        local.add(child.name)
        elif path.is_file() and path.suffix == ".py" and path.name != "__init__.py":
            local.add(path.stem)
    return local


def _compare_imports(
    imports: list[str],
    ev: DependencyEvidence,
    *,
    local_modules: set[str] | None = None,
) -> None:
    stdlib = _stdlib_modules()
    local_modules = local_modules or set()
    third_party: list[str] = []
    for mod in imports:
        top = mod.split(".")[0]
        if top in stdlib or top.startswith("_") or top in local_modules:
            continue
        third_party.append(top)
    ev.third_party_imports = sorted(set(third_party))

    declared = {_normalize_package_name(p) for p in ev.declared_packages}
    missing: list[str] = []
    for mod in ev.third_party_imports:
        pkg = _import_to_package(mod)
        if pkg not in declared and _normalize_package_name(mod) not in declared:
            missing.append(mod)
    ev.missing_declarations = sorted(set(missing))


# --- Version Python / image ---------------------------------------------


def _resolve_python_version(root: Path, ev: DependencyEvidence) -> None:
    version = (
        _python_from_pyproject(root / "pyproject.toml")
        or _python_from_runtime(root / "runtime.txt")
        or _python_from_python_version(root / ".python-version")
        or _python_from_environment_yml(root)
        or _python_from_dockerfile(root / "Dockerfile")
    )
    ev.python_requires = version
    major_minor = _to_major_minor(version) if version else "3.11"
    image = CACHED_PYTHON_IMAGES.get(major_minor, DEFAULT_IMAGE)
    # Si version demandée hors cache connu → image par défaut mais flag
    if major_minor not in CACHED_PYTHON_IMAGES and version:
        ev.suggested_image = DEFAULT_IMAGE
        ev.python_image_available = False
        ev.not_evaluable_reasons.append(
            f"Version Python non disponible dans le cache local ({version})"
        )
    else:
        ev.suggested_image = image
        ev.python_image_available = True


def _to_major_minor(version: str) -> str | None:
    match = PYTHON_VERSION_RE.search(version)
    return match.group(1) if match else None


def _python_from_pyproject(path: Path) -> str | None:
    if not path.is_file():
        return None
    try:
        data = tomllib.loads(path.read_text(encoding="utf-8", errors="replace"))
    except Exception:
        return None
    req = (data.get("project") or {}).get("requires-python")
    if req:
        return str(req)
    poetry_py = (
        ((data.get("tool") or {}).get("poetry") or {}).get("dependencies") or {}
    ).get("python")
    if poetry_py:
        return str(poetry_py)
    return None


def _python_from_runtime(path: Path) -> str | None:
    if not path.is_file():
        return None
    text = path.read_text(encoding="utf-8", errors="replace").strip()
    # ex: python-3.11.6
    match = PYTHON_VERSION_RE.search(text)
    return match.group(1) if match else None


def _python_from_python_version(path: Path) -> str | None:
    if not path.is_file():
        return None
    text = path.read_text(encoding="utf-8", errors="replace").strip()
    match = PYTHON_VERSION_RE.search(text)
    return match.group(1) if match else None


def _python_from_environment_yml(root: Path) -> str | None:
    for name in ("environment.yml", "environment.yaml"):
        path = root / name
        if not path.is_file():
            continue
        try:
            import yaml

            data = yaml.safe_load(path.read_text(encoding="utf-8", errors="replace")) or {}
        except Exception:
            continue
        for item in data.get("dependencies") or []:
            if isinstance(item, str) and item.startswith("python"):
                match = PYTHON_VERSION_RE.search(item)
                if match:
                    return match.group(1)
    return None


def _python_from_dockerfile(path: Path) -> str | None:
    if not path.is_file():
        return None
    text = path.read_text(encoding="utf-8", errors="replace")
    match = re.search(r"FROM\s+python:(\d+\.\d+)", text, re.I)
    return match.group(1) if match else None
