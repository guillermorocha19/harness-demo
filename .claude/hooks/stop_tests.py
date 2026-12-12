"""Stop: el agente no puede dar el trabajo por terminado con los tests en rojo.

Se ejecuta cuando el agente intenta terminar su turno. Salir con código 2 impide
que termine y le devuelve el fallo. Quien decide que está hecho es este script,
no el modelo. (Claude Code tiene su propio freno: tras varios bloqueos seguidos
deja terminar, para que esta condición no se convierta en un bucle.)
"""
import os
import shutil
import subprocess
import sys

proyecto = os.environ.get("CLAUDE_PROJECT_DIR", ".")

def herramienta(nombre):
    local = os.path.join(proyecto, ".venv", "bin", nombre)
    return local if os.path.exists(local) else (shutil.which(nombre) or nombre)

try:
    tests = subprocess.run([herramienta("pytest"), "-q"], capture_output=True, text=True, cwd=proyecto)
    lint = subprocess.run([herramienta("ruff"), "check", "--ignore-noqa", "."],
                          capture_output=True, text=True, cwd=proyecto)
except OSError:
    # Falla cerrado: si no se puede comprobar, no se da por terminado.
    print("No encuentro pytest o ruff: lanza Claude Code con el venv activado. "
          "Sin comprobar los tests no se puede dar el trabajo por terminado.", file=sys.stderr)
    sys.exit(2)

fallos = []
if tests.returncode != 0:
    fallos.append("Los tests fallan:\n" + tests.stdout[-2000:])
if lint.returncode != 0:
    fallos.append("El lint falla:\n" + lint.stdout[-2000:])

if fallos:
    print("No puedes terminar todavía (hook Stop).\n\n" + "\n\n".join(fallos), file=sys.stderr)
    sys.exit(2)

sys.exit(0)
