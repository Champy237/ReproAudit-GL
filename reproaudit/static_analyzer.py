"""Module 1 — acquisition et analyse statique / documentaire."""

from __future__ import annotations

import ast
import hashlib
import re
import shutil
import tempfile
import uuid
import zipfile
from pathlib import Path

from reproaudit.models import PathHit, SeedHit, StaticEvidence

# --- Constantes / motifs -------------------------------------------------

README_NAMES = ("README.md", "Readme.md", "readme.md", "README.rst", "README.txt", "README")
LICENSE_NAMES = (
    "LICENSE",
    "LICENSE.md",
    "LICENSE.txt",
    "LICENCE",
    "LICENCE.md",
    "COPYING",
    "COPYING.md",
)

SECTION_PATTERNS: dict[str, re.Pattern[str]] = {
    "Installation": re.compile(
        r"^#{1,3}\s+(.*installation.*|install|getting\s+started|setup)\s*$",
        re.I | re.M,
    ),
    "Execution": re.compile(
        r"^#{1,3}\s+(.*(?:usage|exécution|execution|running|how\s+to\s+run|quick\s*start).*)\s*$",
        re.I | re.M,
    ),
    "Dataset": re.compile(
        r"^#{1,3}\s+(.*(?:dataset|données|data|download).*)\s*$",
        re.I | re.M,
    ),
    "Results": re.compile(
        r"^#{1,3}\s+(.*(?:results|résultats|output).*)\s*$",
        re.I | re.M,
    ),
}

COMMAND_LINE_RE = re.compile(
    r"(?m)^\s*(?:\$\s*)?((?:python3?|pytest|pipenv|poetry|uv|make)\b[^\n`]*)",
)
FENCE_CMD_RE = re.compile(
    r"```(?:bash|sh|shell|console|zsh)?\n(.*?)```",
    re.I | re.S,
)

ABS_PATH_RE = re.compile(
    r"(/(?:home|Users|usr|opt|var|tmp)/[^\s\"']+|C:\\\\[^\s\"']+|C:/[^\s\"']+)"
)

DOI_RE = re.compile(r"\b10\.\d{4,9}/[-._;()/:A-Z0-9]+\b", re.I)
SWH_RE = re.compile(r"\bswh:1:[a-z]+:[0-9a-f]+\b", re.I)
ZENODO_RE = re.compile(r"zenodo\.org/records?/\d+", re.I)

GPU_HINTS = re.compile(
    r"\b(cuda|cudnn|tensorflow-gpu|torch\.cuda|--gpus|nvidia/cuda|cupy)\b",
    re.I,
)
API_KEY_HINTS = re.compile(
    r"\b(OPENAI_API_KEY|HF_TOKEN|API_KEY|AWS_SECRET|os\.environ\[.*(KEY|TOKEN|SECRET))",
    re.I,
)
DATA_URL_HINTS = re.compile(
    r"\b(download.*dataset|wget\s+https?://|requests\.get\([\"']https?://)",
    re.I,
)

SEED_FUNC_NAMES = {
    "seed",
    "manual_seed",
    "manual_seed_all",
    "set_seed",
    "default_rng",
    "RandomState",
}
SEED_KWARGS = {"seed", "random_state"}

STRUCTURE_DIR_CANDIDATES = {
    "src",
    "lib",
    "data",
    "datasets",
    "tests",
    "test",
    "scripts",
    "notebooks",
    "results",
    "output",
    "outputs",
}

SKIP_DIR_NAMES = {
    ".git",
    ".venv",
    "venv",
    "__pycache__",
    "node_modules",
    ".tox",
    ".mypy_cache",
    ".pytest_cache",
    "dist",
    "build",
    ".eggs",
}

MAX_ZIP_BYTES = 200 * 1024 * 1024  # 200 Mo
MAX_AST_FILE_BYTES = 1_500_000


def analyze_static(target: str, work_root: Path | None = None) -> StaticEvidence:
    """Point d'entrée Module 1 : acquérir le dépôt puis collecter les preuves."""
    local_path, commit_or_hash, source_kind, cleanup_dir = acquire_target(target, work_root)
    try:
        evidence = collect_static_evidence(local_path)
        evidence.local_path = local_path
        evidence.commit_or_hash = commit_or_hash
        evidence.source_kind = source_kind
        return evidence
    finally:
        # On conserve le workspace pour les modules suivants : pas de cleanup ici.
        # (cleanup_dir est réservé si un appelant veut supprimer plus tard)
        _ = cleanup_dir


def acquire_target(
    target: str,
    work_root: Path | None = None,
) -> tuple[Path, str, str, Path | None]:
    """Retourne (chemin_local, commit_ou_hash, kind, cleanup_dir_ou_None)."""
    raw = target.strip()
    path = Path(raw).expanduser()

    if path.exists() and path.is_dir():
        commit = _git_commit(path) or _hash_tree(path)
        return path.resolve(), commit, "local", None

    if path.exists() and path.is_file() and path.suffix.lower() == ".zip":
        dest_root = _make_work_dir(work_root)
        extracted = _safe_extract_zip(path, dest_root / "src")
        digest = _sha256_file(path)
        return extracted, digest, "zip", dest_root

    if raw.startswith(("http://", "https://", "git@")):
        dest_root = _make_work_dir(work_root)
        cloned = dest_root / "src"
        _git_clone(raw, cloned)
        commit = _git_commit(cloned) or "unknown"
        return cloned, commit, "git", dest_root

    raise FileNotFoundError(f"Cible introuvable ou non supportée : {target}")


def collect_static_evidence(root: Path) -> StaticEvidence:
    """Collecte documentaire + AST sur un dépôt déjà local."""
    ev = StaticEvidence()
    _inspect_documentation(root, ev)
    _inspect_structure(root, ev)
    _inspect_code(root, ev)
    _inspect_archival(root, ev)
    _detect_language_and_blockers(root, ev)
    return ev


# --- Acquisition helpers -------------------------------------------------


def _make_work_dir(work_root: Path | None) -> Path:
    base = work_root or Path(tempfile.gettempdir())
    path = base / f"reproaudit_{uuid.uuid4().hex[:12]}"
    path.mkdir(parents=True, exist_ok=True)
    return path


def _git_clone(url: str, dest: Path) -> None:
    try:
        from git import Repo
    except ImportError as exc:  # pragma: no cover
        raise RuntimeError("GitPython est requis pour cloner une URL.") from exc
    Repo.clone_from(url, dest, depth=1)


def _git_commit(repo_path: Path) -> str | None:
    git_dir = repo_path / ".git"
    if not git_dir.exists():
        return None
    try:
        from git import Repo

        return Repo(repo_path).head.commit.hexsha
    except Exception:
        return None


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def _hash_tree(root: Path) -> str:
    h = hashlib.sha256()
    for path in sorted(p for p in root.rglob("*") if p.is_file()):
        if any(part in SKIP_DIR_NAMES for part in path.parts):
            continue
        rel = path.relative_to(root).as_posix()
        h.update(rel.encode())
        try:
            h.update(path.read_bytes())
        except OSError:
            continue
    return h.hexdigest()


def _safe_extract_zip(zip_path: Path, dest: Path) -> Path:
    if zip_path.stat().st_size > MAX_ZIP_BYTES:
        raise ValueError(f"Archive trop volumineuse (> {MAX_ZIP_BYTES} octets).")
    dest.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_path, "r") as zf:
        _validate_zip_members(zf, dest)
        zf.extractall(dest)
    # Si une seule racine, descendre dedans
    children = [p for p in dest.iterdir() if p.name != "__MACOSX"]
    if len(children) == 1 and children[0].is_dir():
        return children[0]
    return dest


def _validate_zip_members(zf: zipfile.ZipFile, dest: Path) -> None:
    dest_resolved = dest.resolve()
    total = 0
    for info in zf.infolist():
        total += info.file_size
        if total > MAX_ZIP_BYTES:
            raise ValueError("Contenu zip décompressé trop volumineux.")
        member_path = (dest / info.filename).resolve()
        if not str(member_path).startswith(str(dest_resolved)):
            raise ValueError(f"Zip slip détecté : {info.filename}")


# --- Documentation -------------------------------------------------------


def _inspect_documentation(root: Path, ev: StaticEvidence) -> None:
    readme = _find_named(root, README_NAMES)
    if readme is not None:
        ev.has_readme = True
        ev.readme_path = str(readme.relative_to(root))
        text = _read_text(readme)
        ev.readme_sections = _detect_sections(text)
        ev.candidate_command = _extract_command(text)

    license_file = _find_named(root, LICENSE_NAMES)
    if license_file is not None:
        ev.has_license = True
        ev.license_path = str(license_file.relative_to(root))

    citation = root / "CITATION.cff"
    if citation.is_file():
        ev.has_citation_cff = True
        if not ev.has_license:
            ev.has_license = True
            ev.license_path = "CITATION.cff"


def _detect_sections(text: str) -> list[str]:
    found: list[str] = []
    for name, pattern in SECTION_PATTERNS.items():
        if pattern.search(text):
            found.append(name)
    return found


_SKIP_CMD_HINTS = (
    "venv",
    "virtualenv",
    "pip install",
    "pip3 install",
    "apt ",
    "apt-get",
    "conda create",
    "conda install",
)


def _is_useful_command(cmd: str) -> bool:
    lower = cmd.lower()
    if not cmd or cmd.startswith("#"):
        return False
    if any(h in lower for h in _SKIP_CMD_HINTS):
        return False
    return True


def _extract_command(text: str) -> str | None:
    """Préfère une commande d'exécution (python/pytest), ignore venv/pip install."""
    candidates: list[str] = []
    for block in FENCE_CMD_RE.findall(text):
        for match in COMMAND_LINE_RE.finditer(block):
            cmd = match.group(1).strip()
            if _is_useful_command(cmd):
                candidates.append(cmd)
    for match in COMMAND_LINE_RE.finditer(text):
        cmd = match.group(1).strip()
        if _is_useful_command(cmd):
            candidates.append(cmd)
    if not candidates:
        return None
    # Priorité : pytest / python *.py / make / le reste
    for cmd in candidates:
        if cmd.startswith("pytest") or re.search(r"python3?\s+\S+\.py", cmd):
            return cmd
    for cmd in candidates:
        if cmd.startswith("make"):
            return cmd
    return candidates[0]


# --- Structure -----------------------------------------------------------


def _inspect_structure(root: Path, ev: StaticEvidence) -> None:
    top_dirs = {p.name.lower() for p in root.iterdir() if p.is_dir()}
    matched = sorted(d for d in top_dirs if d in STRUCTURE_DIR_CANDIDATES)
    ev.structure_dirs = matched
    ev.has_structured_dirs = len(matched) >= 1

    data_dirs = {"data", "datasets"}
    ev.has_data_sample = bool(top_dirs & data_dirs) or any(
        p.is_file() and p.suffix.lower() in {".csv", ".json", ".tsv", ".parquet"}
        for p in root.rglob("*")
        if p.is_file() and not _should_skip(p, root)
    )

    ev.has_download_script = any(
        "download" in p.name.lower() and p.suffix == ".py"
        for p in root.rglob("*.py")
        if not _should_skip(p, root)
    )

    ev.has_tests = bool(top_dirs & {"tests", "test"}) or any(
        p.name.startswith("test_") and p.suffix == ".py"
        for p in root.rglob("*.py")
        if not _should_skip(p, root)
    )


# --- Code / AST ----------------------------------------------------------


def _inspect_code(root: Path, ev: StaticEvidence) -> None:
    py_files = [p for p in root.rglob("*.py") if not _should_skip(p, root)]
    ipynb_files = [p for p in root.rglob("*.ipynb") if not _should_skip(p, root)]
    ev.python_files = [str(p.relative_to(root)) for p in py_files]
    ev.notebook_files = [str(p.relative_to(root)) for p in ipynb_files]

    imports: set[str] = set()
    for path in py_files:
        _analyze_python_file(path, root, ev, imports)
    for path in ipynb_files:
        _analyze_notebook(path, root, ev, imports)
    ev.imports = sorted(imports)


def _analyze_python_file(
    path: Path,
    root: Path,
    ev: StaticEvidence,
    imports: set[str],
) -> None:
    if path.stat().st_size > MAX_AST_FILE_BYTES:
        return
    text = _read_text(path)
    rel = str(path.relative_to(root))
    _scan_text_hints(text, rel, ev)
    try:
        tree = ast.parse(text, filename=rel)
    except SyntaxError:
        return
    _walk_ast(tree, rel, text.splitlines(), ev, imports)


def _analyze_notebook(
    path: Path,
    root: Path,
    ev: StaticEvidence,
    imports: set[str],
) -> None:
    try:
        import nbformat
    except ImportError:  # pragma: no cover
        return
    try:
        nb = nbformat.read(path, as_version=4)
    except Exception:
        return
    rel = str(path.relative_to(root))
    for idx, cell in enumerate(nb.cells):
        if cell.get("cell_type") != "code":
            continue
        source = cell.get("source") or ""
        if isinstance(source, list):
            source = "".join(source)
        _scan_text_hints(source, f"{rel}#cell{idx}", ev)
        try:
            tree = ast.parse(source, filename=f"{rel}#cell{idx}")
        except SyntaxError:
            continue
        _walk_ast(tree, f"{rel}#cell{idx}", source.splitlines(), ev, imports)


def _walk_ast(
    tree: ast.AST,
    rel: str,
    lines: list[str],
    ev: StaticEvidence,
    imports: set[str],
) -> None:
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                imports.add(alias.name.split(".")[0])
        elif isinstance(node, ast.ImportFrom):
            if node.module:
                imports.add(node.module.split(".")[0])
        elif isinstance(node, ast.Call):
            _check_seed_call(node, rel, lines, ev)


def _check_seed_call(
    node: ast.Call,
    rel: str,
    lines: list[str],
    ev: StaticEvidence,
) -> None:
    func_name = _call_name(node.func)
    if not func_name:
        return
    short = func_name.split(".")[-1]
    is_seed_func = short in SEED_FUNC_NAMES or func_name.endswith(
        (".seed", ".manual_seed", ".manual_seed_all", ".set_seed")
    )
    has_seed_kw = any(
        kw.arg in SEED_KWARGS and kw.value is not None for kw in node.keywords
    )
    if not (is_seed_func or has_seed_kw):
        return
    # Exiger au moins un argument / kw pour éviter les faux positifs vides
    if is_seed_func and not (node.args or node.keywords) and short != "seed":
        # random.seed() sans arg est valide ; default_rng() aussi — on accepte
        pass
    line_no = getattr(node, "lineno", 1) or 1
    snippet = lines[line_no - 1].strip() if 0 < line_no <= len(lines) else func_name
    ev.seeds.append(SeedHit(file=rel, line=line_no, snippet=snippet[:200]))


def _call_name(node: ast.AST) -> str | None:
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        base = _call_name(node.value)
        return f"{base}.{node.attr}" if base else node.attr
    return None


def _scan_text_hints(text: str, rel: str, ev: StaticEvidence) -> None:
    for match in ABS_PATH_RE.finditer(text):
        line_no = text[: match.start()].count("\n") + 1
        ev.absolute_paths.append(
            PathHit(file=rel, line=line_no, snippet=match.group(0)[:200])
        )
    if GPU_HINTS.search(text):
        ev.needs_gpu = True
    if API_KEY_HINTS.search(text) or DATA_URL_HINTS.search(text):
        ev.needs_external_data_or_keys = True


# --- Archivage / langage -------------------------------------------------


def _inspect_archival(root: Path, ev: StaticEvidence) -> None:
    ids: list[str] = []
    candidates = [
        root / "CITATION.cff",
        root / ".zenodo.json",
        root / "codemeta.json",
    ]
    if ev.readme_path:
        candidates.append(root / ev.readme_path)
    for path in candidates:
        if not path.is_file():
            continue
        text = _read_text(path)
        for match in DOI_RE.findall(text):
            ids.append(f"doi:{match}")
        for match in SWH_RE.findall(text):
            ids.append(match)
        for match in ZENODO_RE.findall(text):
            ids.append(f"https://{match}" if not match.startswith("http") else match)
    # déduplique en préservant l'ordre
    seen: set[str] = set()
    unique: list[str] = []
    for item in ids:
        if item not in seen:
            seen.add(item)
            unique.append(item)
    ev.archival_ids = unique


def _detect_language_and_blockers(root: Path, ev: StaticEvidence) -> None:
    has_py = bool(ev.python_files or ev.notebook_files)
    other_markers = []
    if any(root.rglob("*.R")) or (root / "DESCRIPTION").is_file():
        other_markers.append("R")
    if any(root.rglob("*.java")) or (root / "pom.xml").is_file():
        other_markers.append("Java")
    if any(root.rglob("*.jl")):
        other_markers.append("Julia")

    if not has_py and other_markers:
        ev.language_supported = False
        ev.not_evaluable_reasons.append(
            f"Langage non pris en charge ({', '.join(other_markers)})"
        )
    elif not has_py:
        # dépôt vide / sans code : on laisse language_supported True mais on note
        ev.not_evaluable_reasons.append("Aucun fichier Python (.py / .ipynb) détecté")

    if ev.needs_gpu:
        ev.not_evaluable_reasons.append("Indices GPU détectés")
    if ev.needs_external_data_or_keys:
        ev.not_evaluable_reasons.append("Données externes ou clés d'API suspectées")


# --- Utils ---------------------------------------------------------------


def _find_named(root: Path, names: tuple[str, ...]) -> Path | None:
    for name in names:
        candidate = root / name
        if candidate.is_file() and candidate.stat().st_size > 0:
            return candidate
    # recherche insensible à la casse au premier niveau
    lower_map = {p.name.lower(): p for p in root.iterdir() if p.is_file()}
    for name in names:
        hit = lower_map.get(name.lower())
        if hit is not None and hit.stat().st_size > 0:
            return hit
    return None


def _should_skip(path: Path, root: Path) -> bool:
    try:
        rel_parts = path.relative_to(root).parts
    except ValueError:
        rel_parts = path.parts
    return any(part in SKIP_DIR_NAMES for part in rel_parts)


def _read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def evidence_to_dict(ev: StaticEvidence) -> dict:
    """Sérialisation simple pour affichage CLI / JSON intermédiaire."""
    return {
        "local_path": str(ev.local_path) if ev.local_path else None,
        "commit_or_hash": ev.commit_or_hash,
        "source_kind": ev.source_kind,
        "has_readme": ev.has_readme,
        "readme_path": ev.readme_path,
        "readme_sections": ev.readme_sections,
        "candidate_command": ev.candidate_command,
        "has_license": ev.has_license,
        "license_path": ev.license_path,
        "has_citation_cff": ev.has_citation_cff,
        "has_structured_dirs": ev.has_structured_dirs,
        "structure_dirs": ev.structure_dirs,
        "has_data_sample": ev.has_data_sample,
        "has_download_script": ev.has_download_script,
        "has_tests": ev.has_tests,
        "seeds": [s.__dict__ for s in ev.seeds],
        "absolute_paths": [p.__dict__ for p in ev.absolute_paths],
        "python_files": ev.python_files,
        "notebook_files": ev.notebook_files,
        "imports": ev.imports,
        "archival_ids": ev.archival_ids,
        "language_supported": ev.language_supported,
        "needs_gpu": ev.needs_gpu,
        "needs_external_data_or_keys": ev.needs_external_data_or_keys,
        "not_evaluable_reasons": ev.not_evaluable_reasons,
    }


def cleanup_work_dir(path: Path | None) -> None:
    if path is not None and path.exists():
        shutil.rmtree(path, ignore_errors=True)
