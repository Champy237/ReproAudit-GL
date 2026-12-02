"""Interface web locale, sans dépendance supplémentaire."""

from __future__ import annotations

import json
import re
import uuid
from datetime import datetime
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

from reproaudit.models import AuditOptions
from reproaudit.pipeline import run_audit
from reproaudit.report_generator import report_to_dict

MAX_REQUEST_BYTES = 16_384
TEMPLATE_DIR = Path(__file__).parent / "templates"
GITHUB_COMPONENT = re.compile(r"^[A-Za-z0-9_.-]+$")
LOOPBACK_HOSTS = {"127.0.0.1", "localhost"}


def _validate_target(value: Any) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError("Indique un dossier local, un fichier ZIP ou une URL GitHub HTTPS.")

    target = value.strip()
    if "://" in target or target.startswith("git@"):
        parsed = urlsplit(target)
        if (
            parsed.scheme != "https"
            or parsed.hostname != "github.com"
            or parsed.username is not None
            or parsed.password is not None
            or parsed.port is not None
            or parsed.query
            or parsed.fragment
        ):
            raise ValueError("Seules les URL HTTPS de github.com sont acceptées dans l'interface.")
        parts = parsed.path.strip("/").split("/")
        if len(parts) != 2 or not all(GITHUB_COMPONENT.fullmatch(p) for p in parts):
            raise ValueError("L'URL doit désigner un dépôt GitHub : https://github.com/proprietaire/depot.")
        if parts[0] in {".", ".."} or parts[1] in {".", ".."}:
            raise ValueError("Le chemin du dépôt GitHub est invalide.")
        return target

    path = Path(target).expanduser()
    if path.is_dir() or (path.is_file() and path.suffix.lower() == ".zip"):
        return str(path.resolve())
    raise ValueError("Le chemin local doit désigner un dossier existant ou une archive .zip existante.")


def _parse_request(payload: Any) -> tuple[str, bool]:
    if not isinstance(payload, dict) or set(payload) != {"target", "skip_sandbox"}:
        raise ValueError("Requête invalide : les champs attendus sont target et skip_sandbox.")
    if not isinstance(payload["skip_sandbox"], bool):
        raise ValueError("L'option skip_sandbox doit être un booléen.")
    return _validate_target(payload["target"]), payload["skip_sandbox"]


class AuditHandler(BaseHTTPRequestHandler):
    """Sert une UI minimale et accepte des audits locaux initiés par l'utilisateur."""

    server_version = "ReproAuditWeb/0.1"

    def do_GET(self) -> None:
        if not self._has_loopback_host():
            self._send_json(HTTPStatus.FORBIDDEN, {"error": "Accès local uniquement."})
            return

        pages = {
            "/": ("web_app.html", "text/html; charset=utf-8"),
            "/app.css": ("web_app.css", "text/css; charset=utf-8"),
            "/app.js": ("web_app.js", "text/javascript; charset=utf-8"),
        }
        page = pages.get(self.path)
        if page is None:
            self._send_json(HTTPStatus.NOT_FOUND, {"error": "Ressource introuvable."})
            return
        filename, content_type = page
        content = (TEMPLATE_DIR / filename).read_bytes()
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", content_type)
        self._security_headers()
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def do_POST(self) -> None:
        if self.path != "/api/audit":
            self._send_json(HTTPStatus.NOT_FOUND, {"error": "Ressource introuvable."})
            return
        if not self._has_loopback_host() or not self._origin_is_local():
            self._send_json(HTTPStatus.FORBIDDEN, {"error": "Requête locale refusée."})
            return

        raw_length = self.headers.get("Content-Length")
        try:
            length = int(raw_length or "")
        except ValueError:
            self._send_json(HTTPStatus.BAD_REQUEST, {"error": "Taille de requête invalide."})
            return
        if length < 1 or length > MAX_REQUEST_BYTES:
            self._send_json(HTTPStatus.REQUEST_ENTITY_TOO_LARGE, {"error": "Requête trop volumineuse."})
            return

        try:
            payload = json.loads(self.rfile.read(length))
            target, skip_sandbox = _parse_request(payload)
        except (UnicodeDecodeError, json.JSONDecodeError, ValueError) as exc:
            self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})
            return

        timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        output_dir = Path("audit_output_web") / f"{timestamp}-{uuid.uuid4().hex[:8]}"
        try:
            report = run_audit(
                AuditOptions(
                    target=target,
                    output_dir=output_dir,
                    skip_sandbox=skip_sandbox,
                )
            )
        except (FileNotFoundError, ValueError, RuntimeError) as exc:
            self._send_json(HTTPStatus.UNPROCESSABLE_ENTITY, {"error": str(exc)})
            return
        except OSError as exc:
            self._send_json(HTTPStatus.INTERNAL_SERVER_ERROR, {"error": str(exc)})
            return

        self._send_json(
            HTTPStatus.OK,
            {
                "report": report_to_dict(report),
                "output_dir": str(output_dir),
            },
        )

    def _has_loopback_host(self) -> bool:
        try:
            host = urlsplit(f"//{self.headers.get('Host', '')}")
            return (
                host.username is None
                and host.hostname in LOOPBACK_HOSTS
                and host.port in (None, self.server.server_port)
            )
        except ValueError:
            return False

    def _origin_is_local(self) -> bool:
        origin = self.headers.get("Origin")
        if origin is None:
            return True
        try:
            parsed = urlsplit(origin)
            return (
                parsed.scheme == "http"
                and parsed.hostname in LOOPBACK_HOSTS
                and parsed.port == self.server.server_port
                and not parsed.path
                and not parsed.query
                and not parsed.fragment
                and parsed.username is None
                and parsed.password is None
            )
        except ValueError:
            return False

    def _send_json(self, status: HTTPStatus, body: dict[str, Any]) -> None:
        content = json.dumps(body, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self._security_headers()
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def _security_headers(self) -> None:
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header(
            "Content-Security-Policy",
            "default-src 'self'; connect-src 'self'; style-src 'self'; "
            "script-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'",
        )
        self.send_header("Cache-Control", "no-store")


def serve(port: int = 8765) -> None:
    """Démarre le serveur uniquement sur l'interface de boucle locale."""
    server = HTTPServer(("127.0.0.1", port), AuditHandler)
    print(f"ReproAudit-GL : http://127.0.0.1:{port} (Ctrl+C pour arrêter)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nArrêt de ReproAudit-GL.")
    finally:
        server.server_close()
