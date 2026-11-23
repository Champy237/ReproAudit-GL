#!/usr/bin/env bash
# Paquet de réplication minimal — ReproAudit-GL (INF4027 / Groupe 15)
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT"

if [[ ! -d .venv ]]; then
  python3 -m venv .venv
fi
# shellcheck disable=SC1091
source .venv/bin/activate
pip install -q -e ".[dev]"

OUT="${OUT_DIR:-./audit_output_demo}"
TARGET="${TARGET:-./examples/demo_repo}"

echo "==> Audit de $TARGET → $OUT"
if docker info >/dev/null 2>&1; then
  reproaudit audit "$TARGET" --output "$OUT"
else
  echo "Docker indisponible — mode --skip-sandbox"
  reproaudit audit "$TARGET" --output "$OUT" --skip-sandbox
fi

echo "==> Rapports :"
ls -la "$OUT"/audit_report.*
echo "Terminé."
