"""Module 3 — sandbox Docker (installation + double exécution)."""

from __future__ import annotations

import hashlib
import shutil
import tempfile
import time
from pathlib import Path
from typing import Any

import yaml

from reproaudit.models import (
    AuditOptions,
    DependencyEvidence,
    SandboxEvidence,
    StaticEvidence,
)

DEFAULT_BUILD_TIMEOUT = 300
DEFAULT_RUN_TIMEOUT = 60
MEM_LIMIT = "1g"
NANO_CPUS = 1_000_000_000  # 1 vCPU


def docker_available() -> tuple[bool, str | None]:
    """Vérifie si le démon Docker répond."""
    try:
        import docker
    except ImportError:
        return False, "SDK docker non installé"
    try:
        client = docker.from_env()
        client.ping()
        return True, None
    except Exception as exc:
        return False, f"Docker indisponible: {exc}"


def resolve_command(
    options: AuditOptions,
    static: StaticEvidence,
    config: dict[str, Any] | None = None,
) -> str | None:
    """Ordre RF-05 : CLI / reproaudit.yml → README → pytest."""
    if options.command:
        return options.command
    if config and config.get("command"):
        return str(config["command"])
    if static.candidate_command:
        return static.candidate_command
    if static.has_tests:
        return "pytest -q"
    return None


def load_reproaudit_config(
    root: Path,
    external: Path | None = None,
) -> dict[str, Any]:
    path = external if external and external.is_file() else root / "reproaudit.yml"
    if not path.is_file():
        return {}
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8", errors="replace")) or {}
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def run_sandbox(
    root: Path,
    static: StaticEvidence,
    deps: DependencyEvidence,
    options: AuditOptions,
) -> SandboxEvidence:
    """Point d'entrée Module 3."""
    config = load_reproaudit_config(root, options.config)
    command = resolve_command(options, static, config)
    expected = config.get("expected_outputs") or []
    expected_declared = bool(expected)

    if options.skip_sandbox:
        return SandboxEvidence(
            skipped=True,
            skip_reason="Sandbox désactivée (--skip-sandbox)",
            command_resolved=command,
            expected_outputs_declared=expected_declared,
        )

    if static.needs_gpu:
        return SandboxEvidence(
            skipped=True,
            skip_reason="GPU requis",
            command_resolved=command,
            expected_outputs_declared=expected_declared,
        )
    if static.needs_external_data_or_keys:
        return SandboxEvidence(
            skipped=True,
            skip_reason="Données externes ou clés d'API requises",
            command_resolved=command,
            expected_outputs_declared=expected_declared,
        )
    if not static.language_supported:
        return SandboxEvidence(
            skipped=True,
            skip_reason="Langage non pris en charge",
            command_resolved=command,
            expected_outputs_declared=expected_declared,
        )
    if not command:
        return SandboxEvidence(
            skipped=True,
            skip_reason="Aucune commande d'exécution identifiée",
            command_resolved=None,
            expected_outputs_declared=expected_declared,
        )
    if deps.python_image_available is False:
        return SandboxEvidence(
            skipped=True,
            skip_reason="Version Python non disponible",
            command_resolved=command,
            expected_outputs_declared=expected_declared,
        )

    ok, reason = docker_available()
    if not ok:
        return SandboxEvidence(
            skipped=True,
            skip_reason=reason or "Docker indisponible",
            command_resolved=command,
            expected_outputs_declared=expected_declared,
        )

    build_timeout = options.build_timeout or DEFAULT_BUILD_TIMEOUT
    run_timeout = options.run_timeout or DEFAULT_RUN_TIMEOUT

    work = Path(tempfile.mkdtemp(prefix="reproaudit_sbx_"))
    image_tag = f"reproaudit-local:{work.name[-8:]}"
    evidence = SandboxEvidence(
        skipped=False,
        skip_reason=None,
        command_resolved=command,
        expected_outputs_declared=expected_declared,
    )

    try:
        dockerfile = _prepare_build_context(root, work, deps, options)
        build_ok, build_log = _docker_build(
            work,
            dockerfile.name,
            image_tag,
            timeout=build_timeout,
        )
        evidence.build_ok = build_ok
        evidence.build_log = build_log[-8000:] if build_log else None
        if not build_ok:
            return evidence

        run1_dir = work / "run1"
        run2_dir = work / "run2"
        run1_dir.mkdir()
        run2_dir.mkdir()

        exit1, log1, timed1 = _docker_run(
            image_tag, command, run1_dir, timeout=run_timeout
        )
        evidence.run1_exit = exit1
        evidence.timed_out = timed1
        evidence.extras["run1_log"] = (log1 or "")[-4000:]
        evidence.run1_hashes = _hash_tree(run1_dir)

        if timed1:
            return evidence

        exit2, log2, timed2 = _docker_run(
            image_tag, command, run2_dir, timeout=run_timeout
        )
        evidence.run2_exit = exit2
        evidence.timed_out = evidence.timed_out or timed2
        evidence.extras["run2_log"] = (log2 or "")[-4000:]
        evidence.run2_hashes = _hash_tree(run2_dir)

        if evidence.run1_hashes or evidence.run2_hashes:
            evidence.hashes_match = evidence.run1_hashes == evidence.run2_hashes
        else:
            evidence.hashes_match = None

        if expected_declared and exit1 == 0:
            evidence.expected_outputs_match = _check_expected(
                run1_dir, expected
            )

        # conserver journaux utiles dans output_dir si possible
        _persist_logs(options.output_dir, evidence, run1_dir, run2_dir)
        return evidence
    finally:
        _docker_cleanup_image(image_tag)
        shutil.rmtree(work, ignore_errors=True)


def sandbox_evidence_to_dict(ev: SandboxEvidence) -> dict[str, Any]:
    return {
        "skipped": ev.skipped,
        "skip_reason": ev.skip_reason,
        "build_ok": ev.build_ok,
        "build_log": ev.build_log,
        "command_resolved": ev.command_resolved,
        "run1_exit": ev.run1_exit,
        "run2_exit": ev.run2_exit,
        "run1_hashes": ev.run1_hashes,
        "run2_hashes": ev.run2_hashes,
        "hashes_match": ev.hashes_match,
        "expected_outputs_declared": ev.expected_outputs_declared,
        "expected_outputs_match": ev.expected_outputs_match,
        "timed_out": ev.timed_out,
        "extras": {
            k: v for k, v in ev.extras.items() if k.endswith("_log")
        },
    }


# --- Build / run ---------------------------------------------------------


def _prepare_build_context(
    root: Path,
    work: Path,
    deps: DependencyEvidence,
    options: AuditOptions,
) -> Path:
    """Copie le dépôt et assure un Dockerfile."""
    src = work / "src"
    shutil.copytree(
        root,
        src,
        ignore=shutil.ignore_patterns(
            ".git",
            ".venv",
            "venv",
            "__pycache__",
            ".pytest_cache",
            "audit_output",
            "*.pyc",
        ),
    )
    dockerfile = src / "Dockerfile"
    if not dockerfile.is_file():
        dockerfile.write_text(
            _generate_dockerfile(deps, options.offline),
            encoding="utf-8",
        )
    elif options.offline:
        # ne réécrit pas un Dockerfile auteur ; le mode offline
        # est surtout supporté via Dockerfile généré
        pass
    return dockerfile


def _generate_dockerfile(deps: DependencyEvidence, offline: bool) -> str:
    image = deps.suggested_image or "python:3.11-slim"
    lines = [
        f"FROM {image}",
        "WORKDIR /app",
        "RUN useradd -m -u 1000 auditor || true",
        "COPY . /app",
    ]
    if deps.has_requirements_txt or "requirements.txt" in deps.env_files:
        if offline:
            lines.append(
                "RUN pip install --no-cache-dir --no-index "
                "--find-links /wheelhouse -r requirements.txt || true"
            )
        else:
            lines.append(
                "RUN pip install --no-cache-dir -r requirements.txt"
            )
    elif deps.has_pyproject_toml:
        if offline:
            lines.append(
                "RUN pip install --no-cache-dir --no-index "
                "--find-links /wheelhouse . || true"
            )
        else:
            lines.append("RUN pip install --no-cache-dir .")
    lines.extend(
        [
            "RUN mkdir -p /app/results && chown -R 1000:1000 /app",
            "USER 1000:1000",
            'CMD ["python", "--version"]',
            "",
        ]
    )
    return "\n".join(lines)


def _docker_build(
    context_dir: Path,
    dockerfile_name: str,
    tag: str,
    timeout: int,
) -> tuple[bool, str]:
    import docker

    client = docker.from_env()
    logs: list[str] = []
    start = time.time()
    try:
        # low-level API for streaming logs
        api = client.api
        resp = api.build(
            path=str(context_dir / "src"),
            dockerfile=dockerfile_name,
            tag=tag,
            rm=True,
            forcerm=True,
            decode=True,
            network_mode="default",
        )
        for chunk in resp:
            if time.time() - start > timeout:
                return False, "Timeout de construction\n" + "\n".join(logs)
            if "stream" in chunk:
                logs.append(chunk["stream"].rstrip())
            if "error" in chunk:
                logs.append(chunk["error"])
                return False, "\n".join(logs)
        return True, "\n".join(logs)
    except Exception as exc:
        logs.append(str(exc))
        return False, "\n".join(logs)


def _docker_run(
    image: str,
    command: str,
    output_dir: Path,
    timeout: int,
) -> tuple[int | None, str, bool]:
    import docker
    from docker.errors import ContainerError

    client = docker.from_env()
    try:
        container = client.containers.run(
            image=image,
            command=["sh", "-c", f"{command}; ec=$?; exit $ec"],
            detach=True,
            network_mode="none",
            mem_limit=MEM_LIMIT,
            nano_cpus=NANO_CPUS,
            user="1000:1000",
            cap_drop=["ALL"],
            security_opt=["no-new-privileges:true"],
            read_only=False,  # écriture results/ ; confinement réseau + caps
            volumes={
                str(output_dir.resolve()): {
                    "bind": "/app/results",
                    "mode": "rw",
                }
            },
            working_dir="/app",
            environment={"PYTHONHASHSEED": "0"},
        )
    except (ContainerError, Exception) as exc:
        return None, str(exc), False

    timed_out = False
    try:
        try:
            result = container.wait(timeout=timeout)
        except Exception:
            timed_out = True
            try:
                container.kill()
            except Exception:
                pass
            result = {"StatusCode": 124}
        logs = container.logs(stdout=True, stderr=True).decode(
            "utf-8", errors="replace"
        )
        try:
            bits, _stat = container.get_archive("/app/results")
            _extract_archive_to(bits, output_dir)
        except Exception:
            pass
        exit_code = int(result.get("StatusCode", 1))
        return exit_code, logs, timed_out
    finally:
        try:
            container.remove(force=True)
        except Exception:
            pass


def _extract_archive_to(bits, dest: Path) -> None:
    import io
    import tarfile

    stream = io.BytesIO()
    for chunk in bits:
        stream.write(chunk)
    stream.seek(0)
    with tarfile.open(fileobj=stream) as tar:
        tar.extractall(dest)


def _hash_tree(root: Path) -> dict[str, str]:
    hashes: dict[str, str] = {}
    if not root.exists():
        return hashes
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(root).as_posix()
        # ignorer métadonnées parasites
        if rel.startswith(".") or "__pycache__" in rel:
            continue
        h = hashlib.sha256(path.read_bytes()).hexdigest()
        hashes[rel] = h
    return hashes


def _check_expected(run_dir: Path, expected: list[Any]) -> bool:
    for item in expected:
        if not isinstance(item, dict):
            continue
        rel = item.get("path")
        if not rel:
            continue
        path = run_dir / rel
        if not path.is_file():
            # parfois sous results/
            alt = run_dir / Path(rel).name
            if not alt.is_file():
                return False
            path = alt
        want = item.get("sha256")
        if want:
            got = hashlib.sha256(path.read_bytes()).hexdigest()
            if got != want:
                return False
    return True


def _persist_logs(
    output_dir: Path,
    evidence: SandboxEvidence,
    run1_dir: Path,
    run2_dir: Path,
) -> None:
    try:
        output_dir.mkdir(parents=True, exist_ok=True)
        if evidence.build_log:
            (output_dir / "build.log").write_text(
                evidence.build_log, encoding="utf-8"
            )
        for name, directory in (("run1", run1_dir), ("run2", run2_dir)):
            dest = output_dir / name
            if dest.exists():
                shutil.rmtree(dest, ignore_errors=True)
            if directory.exists():
                shutil.copytree(directory, dest)
    except OSError:
        pass


def _docker_cleanup_image(tag: str) -> None:
    try:
        import docker

        client = docker.from_env()
        client.images.remove(tag, force=True)
    except Exception:
        pass
