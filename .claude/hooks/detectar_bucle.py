"""PreToolUse (todas las herramientas): detecta al agente que repite lo mismo sin avanzar.

Claude Code no trae detección de bucle de fábrica, así que la pone el arnés. Cuenta
las llamadas idénticas SEGUIDAS (misma herramienta, misma entrada). A la tercera,
no la deja pasar sola: pide decisión a la persona (`ask`), como el punto de control
humano. Solo cuenta las seguidas para no saltar con lo normal (releer un fichero
después de editarlo).

El estado vive fuera de la ventana del agente, en un fichero por sesión: no gasta
contexto y el agente no lo puede tocar.
"""
import fcntl
import hashlib
import json
import os
import sys
import tempfile

UMBRAL = 3
# Campos que el modelo redacta en cada llamada y no cambian lo que hace (p. ej. la
# descripción de un comando Bash). Si contaran, "pytest -q" nunca sería idéntico a sí mismo.
IGNORAR = {"description"}

llamada = json.load(sys.stdin)
sesion = llamada.get("session_id", "sin-sesion")
entrada = {k: v for k, v in (llamada.get("tool_input") or {}).items() if k not in IGNORAR}
firma = hashlib.sha256(
    json.dumps([llamada.get("tool_name"), entrada], sort_keys=True).encode()
).hexdigest()

estado_path = os.path.join(tempfile.gettempdir(), f"harness-bucle-{sesion}.json")
# Bloqueo: si el modelo lanza varias llamadas en paralelo, los hooks corren a la vez.
# Sin él, todos leerían el estado antes de que nadie lo escribiera y cada uno contaría 1.
with open(estado_path, "a+") as f:
    fcntl.flock(f, fcntl.LOCK_EX)
    f.seek(0)
    try:
        estado = json.loads(f.read() or "{}")
    except ValueError:
        estado = {}
    seguidas = estado.get("seguidas", 0) + 1 if estado.get("firma") == firma else 1
    estado = {"firma": firma, "seguidas": seguidas}
    f.seek(0)
    f.truncate()
    json.dump(estado, f)

if estado["seguidas"] >= UMBRAL:
    motivo = (f"Posible bucle (detectado por el arnés): es la llamada idéntica número "
              f"{estado['seguidas']} seguida a {llamada.get('tool_name')}. Repetirla no va a "
              f"dar otro resultado: cambia de enfoque o pregunta a la persona.")
    print(json.dumps({
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "ask",
            "permissionDecisionReason": motivo,
        }
    }))

sys.exit(0)
