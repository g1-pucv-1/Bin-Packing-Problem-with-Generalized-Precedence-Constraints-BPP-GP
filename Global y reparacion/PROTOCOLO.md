# Prueba corta: CP-SAT global seguido de la reparación (brecha ≥ 4, familia 0–3)

**Fecha:** 22-12-2026 · **Estado:** congelado, sin lanzar · **Tipo:** exploratoria, fuera de PrecPack

## Pregunta

En pares 0–3 de ítems chicos con brecha ≥ 4, ¿llegar primero con CP-SAT global a una solución mejor permite alcanzar la LB en pares donde la reparación sola no llega, con un hilo y el mismo tiempo?

## Pares

`lista.csv`: 40 pares, 20 con brecha 4–9 y 20 con brecha ≥ 10, sorteados con `random.Random(20261222)`. Población: 310 pares 0–3 con n/LB ≥ 2,5 y brecha ≥ 4 en el cribado. Quedan 139 (73 y 66) al excluir toda instancia base usada en `Medicion/diseno`, `Brecha 4-6` y `Diagnostico brecha 4+`, o reservada en `Evaluacion reservada`.

## Brazos

Mismo incumbente de PrecPack (punto de reparación), 20 s en total por brazo, 1 hilo, orden sorteado por par.

- **R:** reparación iterativa guiada, sin cambios.
- **GR:** CP-SAT global sin pista (minimiza la última posición, horizonte = UB, semilla 1) hasta 5 s, y la misma reparación con el tiempo que quede.

La configuración de CP-SAT se eligió con 8 pares ya usados (`ajustar.py`): sin pista y con un hilo llega en 1–3 s cerca de lo que logran 8 hilos en 15 s. Con la pista de PrecPack empeora.

## Lectura prefijada

Medida principal: pares que llegan a la LB. D = (solo GR) − (solo R).

| Resultado | Lectura |
|---|---|
| D ≥ 8 (20 % de los pares) | **Seguir:** diseñar la integración en PrecPack y su evaluación a 75 s |
| D de 4 a 7 | **Dudoso:** revisar por banda antes de decidir |
| D ≤ 3 | **Parar:** el método queda en brecha 1–3 |

Secundarias, descriptivas: prueba del signo, brecha final mediana, resultados por banda y **cuánto aporta cada parte** (pares que ya cierra G antes de reparar frente a los que cierra GR). Si casi todo lo cierra G, la idea de la cadena no se sostiene, aunque D ≥ 8: la propuesta sería CP-SAT global para brecha ≥ 4, no «global más reparación».

## Prueba de humo (8 pares ya usados)

0 fallas en 67 s. Llegan a la LB: R 0, G 2, GR 2. La reparación mejora la solución de G en 3 pares, pero no cierra ninguno. GR termina mejor que R en 3 y peor en 3. Estos pares no son neutrales: varios motivaron la idea.

## Límites

- Llegar a la LB certifica, pero PrecPack puede cerrar parte de estos pares solo en 75 s. Esta prueba no lo mide; eso queda para la evaluación integrada.
- Si el óptimo está sobre la LB, ningún brazo puede llegar.
- Si CP-SAT gana, faltará comparar con una heurística constructiva simple, para saber si hace falta CP-SAT.

## Ejecución

Unos 6 minutos con 4 procesos, según la prueba de humo; menos de 10 en cualquier caso razonable.

```powershell
python -I probar.py --lista lista.csv --work corridas --results resultados.csv --cores 0 2 4 6
python -I analizar.py resultados.csv
```

Se puede reanudar: los pares terminados no se repiten. Huellas en `huellas.txt`.
