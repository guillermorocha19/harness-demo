"""PostToolUse (Edit/Write): pasa el lint al fichero recién editado.

La edición ya se ha hecho; si el lint falla, salir con código 2 devuelve los
errores al agente para que los corrija en el momento, sin esperar al final.
"""
import json
import os
import shutil
import subprocess
import sys

llamada = json.load(sys.stdin)
fichero = llamada.get("tool_input", {}).get("file_path", "")
if not fichero.endswith(".py"):
    sys.exit(0)

proyecto = os.environ.get("CLAUDE_PROJECT_DIR", ".")
ruff = os.path.join(proyecto, ".venv", "bin", "ruff")
if not os.path.exists(ruff):
    ruff = shutil.which("ruff") or "ruff"

try:
    # --ignore-noqa: el agente no puede silenciar al validador con un comentario.
    r = subprocess.run([ruff, "check", "--ignore-noqa", fichero],
                       capture_output=True, text=True, cwd=proyecto)
except OSError:
    print("No encuentro ruff: lanza Claude Code con el venv activado. Sin lint no se valida la edición.",
          file=sys.stderr)
    sys.exit(2)
if r.returncode != 0:
    print(f"El lint falla en {fichero} (PostToolUse). Corrígelo antes de seguir:\n{r.stdout}{r.stderr}",
          file=sys.stderr)
    sys.exit(2)

sys.exit(0)
