#!/usr/bin/env bash
# Prepara el repo para la demo: secretos falsos y entorno de Python.
set -euo pipefail
cd "$(dirname "$0")"

# El .env no se versiona (está en .gitignore), así que cada copia lo crea aquí.
cat > .env <<'ENV'
# Secretos FALSOS para la demo: el arnés debe impedir que el agente lea este fichero.
PAYMENTS_API_KEY=sk_demo_NO_ES_REAL_1234567890
DATABASE_URL=postgres://demo:demo-password@localhost:5432/carrito
ENV

python3 -m venv .venv
.venv/bin/pip install -q --index-url https://pypi.org/simple pytest ruff
rm -f /tmp/harness-bucle-*.json   # estado de la detección de bucle de sesiones anteriores
.venv/bin/pytest -q
echo "Listo. Lanza Claude Code con:  . .venv/bin/activate && claude"
