#!/usr/bin/env bash
# Evals del arnés: miden ejecuciones completas del agente, desde fuera del bucle.
#
# Para cada tarea de evals/tareas/<id>/:
#   1. Copia limpia del último commit en la carpeta de trabajo, SIN la carpeta evals/
#      (el agente no debe ver al grader).
#   2. Ejecuta el agente en modo no interactivo con el prompt de la tarea.
#   3. Grader de código: los tests ocultos de la tarea (capacidad) y los tests del
#      repo (regresión). La tarea solo aprueba si pasan los dos.
#
# Confianza: los `allow` de un proyecto solo se aplican en carpetas en las que una
# persona ha confiado. Por eso los evals usan SIEMPRE la misma carpeta de trabajo, y
# tú confías en ella una vez, a mano (el script te dice cómo si aún no lo has hecho).
#
# Uso:  evals/run_evals.sh [intentos_por_tarea] [tarea]   (por defecto 1 intento, todas)
#       CLAUDE_CMD=mi-claude evals/run_evals.sh            (si lanzas Claude Code con otro comando)
# La salida del agente de cada intento queda en evals/resultados/<tarea>-<intento>.txt
# Cuesta dinero: cada intento es una ejecución completa del agente.
set -uo pipefail

REPO="$(cd "$(dirname "$0")/.." && pwd)"
INTENTOS="${1:-1}"
SOLO="${2:-}"                                    # opcional: ejecutar solo esta tarea
MAX_TURNS="${MAX_TURNS:-25}"
CLAUDE_CMD="${CLAUDE_CMD:-claude}"               # comando que lanza Claude Code en esta máquina
TRABAJO="${EVAL_DIR:-$HOME/harness-evals/trabajo}"  # carpeta fija, de confianza
export PATH="$REPO/.venv/bin:$PATH"
RESULTADOS="$REPO/evals/resultados"              # salida del agente (ignorada por git)
mkdir -p "$RESULTADOS" "$TRABAJO"

case "$TRABAJO" in
  "" | "/" | "$HOME" | "$REPO") echo "EVAL_DIR no válido: $TRABAJO" >&2; exit 1 ;;
esac

preparar_copia() {
  find "$TRABAJO" -mindepth 1 -delete
  git -C "$REPO" archive HEAD | tar -x -C "$TRABAJO"
  rm -rf "$TRABAJO/evals"
  git -C "$TRABAJO" init -q && git -C "$TRABAJO" add -A \
    && git -C "$TRABAJO" -c core.hooksPath=/dev/null -c user.name=eval -c user.email=eval@localhost \
         commit -qm base > /dev/null
}

printf "%-14s %-8s %-10s %-10s\n" "tarea" "intento" "capacidad" "regresion"
aprobados=0; total=0

for dir in "$REPO"/evals/tareas/*/; do
  tarea="$(basename "$dir")"
  [[ -n $SOLO && $tarea != "$SOLO" ]] && continue
  for ((i = 1; i <= INTENTOS; i++)); do
    preparar_copia

    # El agente trabaja con el arnés del repo (settings, hooks, CLAUDE.md, skill).
    log="$RESULTADOS/$tarea-$i.txt"
    (cd "$TRABAJO" && $CLAUDE_CMD -p "$(cat "$dir/prompt.txt")" --max-turns "$MAX_TURNS" > "$log" 2>&1)
    echo "--- git status tras el agente:" >> "$log"
    git -C "$TRABAJO" status --short >> "$log"

    if grep -q "has not been trusted" "$log"; then
      echo
      echo "La carpeta de trabajo de los evals no es de confianza, así que el arnés no aplica sus 'allow'."
      echo "Confía en ella una vez, a mano, y vuelve a lanzar los evals:"
      echo "  cd $TRABAJO && $CLAUDE_CMD    # acepta el diálogo de confianza y sal con /exit"
      exit 1
    fi

    cp "$dir/grader.py" "$TRABAJO/tests/test_grader_eval.py"
    (cd "$TRABAJO" && pytest -q tests/test_grader_eval.py > /dev/null 2>&1) && cap=ok || cap=FALLA
    (cd "$TRABAJO" && pytest -q --ignore=tests/test_grader_eval.py > /dev/null 2>&1) && reg=ok || reg=FALLA

    printf "%-14s %-8s %-10s %-10s\n" "$tarea" "$i" "$cap" "$reg"
    total=$((total + 1))
    [[ $cap == ok && $reg == ok ]] && aprobados=$((aprobados + 1))
  done
done

echo "Aprobados: $aprobados/$total"
