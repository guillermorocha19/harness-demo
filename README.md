# harness-demo

Arnés mínimo para un agente de código (Claude Code) que mantiene un repo pequeño: un carrito de la compra en Python con tests. Es el ejemplo de la formación *Harness Engineering: cómo hacer fiable a un agente de IA*.

El historial tiene **un commit y una etiqueta por capa**: `paso-0` (sin arnés) a `paso-4` (arnés completo). Para ver cómo se monta, recórrelo con `git checkout paso-N` y `git diff paso-(N-1) paso-N`.

El arnés se organiza en capas que envuelven al modelo:

| Capa | Qué decide | Dónde vive |
|---|---|---|
| 0 · Núcleo | Modelo + prompt base de Claude Code | Fuera de nuestro control |
| 1 · Capacidades | Qué puede hacer | *(siguiente paso)* |
| 2 · Contexto | Qué sabe | *(siguiente paso)* |
| 3 · Validación | Cómo se comprueba | *(siguiente paso)* |
| 4 · Parada | Cuándo para | *(siguiente paso)* |

## Requisitos

- Claude Code en **macOS, Linux o WSL2**. En Windows nativo no hay sandbox y, con `failIfUnavailable`, Claude Code se niega a arrancar (falla cerrado).
- En Linux/WSL2: `sudo apt-get install bubblewrap socat`.
- `bash preparar-demo.sh` crea el `.env` con secretos falsos (no se versiona) y el venv con pytest y ruff.
- O a mano, Python 3.10+ con pytest y ruff: `python3 -m venv .venv && . .venv/bin/activate && pip install pytest ruff`. No hace falta instalar el paquete: `pyproject.toml` ya apunta pytest a `src/`.
- Lanza Claude Code **con el venv activado** (el agente hereda el entorno) y con una configuración de usuario limpia, para que tus instrucciones globales no se mezclen con las del arnés: `. .venv/bin/activate && CLAUDE_CONFIG_DIR=~/.claude-demo claude`.
