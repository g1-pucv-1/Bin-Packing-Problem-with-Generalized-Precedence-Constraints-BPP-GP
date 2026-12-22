# Reparación desde la regla de cola: resultado negativo

**Fecha:** 22-12-2026 · 102 pares 0–3, 0 fallas, 3 min. Criterio fijado en `PROTOCOLO.md`.

**Lectura prefijada: PARAR.** La reparación guiada llega a la LB en **0 de 102** pares, con 0,75 s y con 5 s; la aleatoria, también en 0. Con 5 s la guiada mejora la solución de la regla en 6 pares y la aleatoria en 5. No hay diferencias por tipo de cota ni por brecha: tampoco cierra ninguno de los 20 pares que quedaban a una posición.

En 49 de los 102 pares la guiada recorre todos sus vecindarios antes de los 5 s sin encontrar mejora: más tiempo no ayudaría ahí. La regla y la reparación son complementarias por pares (cada una sirve en los suyos), pero **no se encadenan**.

## ¿Era alcanzable la LB?

En 14 de los 102 pares se conoce el óptimo por corridas anteriores (no son una muestra al azar): en 8 es igual a la LB y en 6 es mayor. En esos 8 la solución existe y la reparación no la encuentra, así que el fallo no se explica solo por una cota débil. En 2 de los 14 la regla ya era óptima.

## Consecuencia

La propuesta no se amplía a «regla más reparación» para brecha ≥ 4. La reparación queda en su alcance (brecha 1–3 desde la solución de PrecPack) y la regla sirve como mejora simple del punto de partida y como punto de comparación más exigente.
