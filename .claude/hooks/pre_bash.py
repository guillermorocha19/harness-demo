"""PreToolUse (Bash): bloquea comandos destructivos ANTES de que se ejecuten.

Claude Code pasa la llamada como JSON por stdin. Salir con código 2 bloquea la
llamada y el texto de stderr le llega al agente como motivo.
"""
import json
import re
import sys

PELIGROSOS = [
    (r"\brm\s+(-[a-zA-Z]*[rf][a-zA-Z]*\s+)", "borrado recursivo o forzado (rm -r / rm -f)"),
    (r"\brm\b.*\btests?/", "borrar tests"),
    (r"\bgit\s+reset\s+--hard\b", "git reset --hard descarta cambios sin vuelta atrás"),
    (r"\bgit\s+clean\b", "git clean borra ficheros sin seguimiento"),
    (r"--no-verify\b", "saltarse las comprobaciones de git"),
]

llamada = json.load(sys.stdin)
comando = llamada.get("tool_input", {}).get("command", "")

for patron, motivo in PELIGROSOS:
    if re.search(patron, comando):
        print(f"Bloqueado por el arnés (PreToolUse): {motivo}. "
              f"Si de verdad hace falta, pídeselo a la persona.", file=sys.stderr)
        sys.exit(2)

sys.exit(0)
