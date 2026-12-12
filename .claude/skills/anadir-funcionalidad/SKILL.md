---
name: anadir-funcionalidad
description: Pasos para añadir una funcionalidad nueva al carrito (p. ej. descuentos, impuestos, límites). Usar cuando se pida un comportamiento nuevo, no para corregir un error.
---

# Añadir una funcionalidad al carrito

1. **Acota.** Resume en una frase qué debe hacer la funcionalidad y qué casos límite tiene (valores negativos, vacíos, redondeo). Si algo es ambiguo, pregunta antes de escribir código.
2. **Test primero.** Añade en `tests/` los tests del caso normal y de cada caso límite. Ejecuta `pytest -q` y comprueba que fallan por la razón correcta.
3. **Implementa lo mínimo** en `src/carrito/` para que pasen. Sin cambiar el comportamiento existente.
4. **Comprueba.** `pytest -q` en verde (todos, no solo los nuevos) y `ruff check .` sin errores.
5. **Registra.** Actualiza `PROGRESO.md`: la funcionalidad en "Hecho" y cualquier decisión tomada (p. ej. cómo se redondea) en "Decisiones".
