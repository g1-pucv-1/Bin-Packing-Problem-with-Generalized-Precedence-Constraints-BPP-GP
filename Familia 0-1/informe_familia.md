# A4: por qué la familia 0–1 no responde a la reparación

Análisis posterior con datos existentes; no son hipótesis fijadas de antemano.

## 1. Brecha en el punto de reparación (cribado de 3.150 pares)

| Familia | Pares | Brecha 0 | Brecha 1 | Brecha 2–3 | Brecha ≥4 | Brecha mediana si ≥4 (p10–p90) |
|---|---:|---:|---:|---:|---:|---|
| 0–1 | 1575 | 811 | 95 | 1 | 668 | 28 (10–47) |
| 0–3 | 1575 | 448 | 148 | 144 | 835 | 24 (5–51) |

## 2. Qué determina la cota inferior en el punto de reparación

LB igual a la cota de capacidad, igual a la de camino, o por encima de ambas (la eleva PrecPack).

| Familia | Brecha | Pares | LB = capacidad | LB = camino | LB > ambas | Holgura en la LB, mediana (posiciones) |
|---|---|---:|---:|---:|---:|---:|
| 0–1 | 0 | 811 | 805/811 (99 %) | 0/811 (0 %) | 6/811 (1 %) | 0,56 |
| 0–1 | 1 | 95 | 95/95 (100 %) | 0/95 (0 %) | 0/95 (0 %) | 0,16 |
| 0–1 | 2–3 | 1 | 0/1 (0 %) | 0/1 (0 %) | 1/1 (100 %) | 13,58 |
| 0–1 | ≥4 | 668 | 237/668 (35 %) | 2/668 (0 %) | 429/668 (64 %) | 1,32 |
| 0–3 | 0 | 448 | 284/448 (63 %) | 147/448 (33 %) | 17/448 (4 %) | 0,85 |
| 0–3 | 1 | 148 | 119/148 (80 %) | 24/148 (16 %) | 6/148 (4 %) | 0,56 |
| 0–3 | 2–3 | 144 | 100/144 (69 %) | 42/144 (29 %) | 3/144 (2 %) | 0,70 |
| 0–3 | ≥4 | 835 | 308/835 (37 %) | 104/835 (12 %) | 425/835 (51 %) | 1,41 |

## 3. La reparación guiada con brecha 1, por familia

### Conjunto: evaluacion

| Familia | Pares | Original certifica | Guiada certifica | Reparación aceptada | Agota 0,75 s | Intentos, mediana | INFEASIBLE | WINDOW_INF. | CAPACITY_INF. | UNKNOWN o BUILD |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0–1 | 56 | 31/56 (55 %) | 35/56 (62 %) | 10/56 (18 %) | 46/56 (82 %) | 17 | 87 % | 0 % | 1 % | 10 % |
| 0–3 | 94 | 52/94 (55 %) | 84/94 (89 %) | 50/94 (53 %) | 18/94 (19 %) | 16 | 22 % | 69 % | 4 % | 2 % |

### Conjunto: diseno

| Familia | Pares | Original certifica | Guiada certifica | Reparación aceptada | Agota 0,75 s | Intentos, mediana | INFEASIBLE | WINDOW_INF. | CAPACITY_INF. | UNKNOWN o BUILD |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0–1 | 38 | 21/38 (55 %) | 24/38 (63 %) | 8/38 (21 %) | 30/38 (79 %) | 16 | 88 % | 0 % | 0 % | 10 % |
| 0–3 | 51 | 25/51 (49 %) | 44/51 (86 %) | 33/51 (65 %) | 13/51 (25 %) | 14 | 36 % | 50 % | 6 % | 3 % |

## 4. ¿Explica la estructura la diferencia? (evaluación + diseño, brecha 1)

| Familia | Cota activa | Pares | Reparación aceptada | Guiada certifica | Original certifica | Holgura mediana |
|---|---|---:|---:|---:|---:|---:|
| 0–1 | capacidad | 94 | 18/94 (19 %) | 59/94 (63 %) | 52/94 (55 %) | 0,16 |
| 0–3 | capacidad | 119 | 82/119 (69 %) | 102/119 (86 %) | 51/119 (43 %) | 0,43 |
| 0–3 | camino (no capacidad) | 21 | 1/21 (5 %) | 21/21 (100 %) | 21/21 (100 %) | 23,83 |
| 0–3 | ninguna de las dos | 5 | 0/5 (0 %) | 5/5 (100 %) | 5/5 (100 %) | 107,83 |

Aceptación según la holgura en la LB (terciles de todos los pares con brecha 1):

Cortes: 0,17 y 0,50 posiciones.

| Familia | Holgura baja | Holgura media | Holgura alta |
|---|---:|---:|---:|
| 0–1 | 4/49 (8 %) | 13/43 (30 %) | 1/2 (50 %) |
| 0–3 | 13/31 (42 %) | 29/37 (78 %) | 41/77 (53 %) |

## 5. Pares que la guiada no certificó (diagnóstico)

A: existe solución en la LB; B: la LB no es óptima; C: sin decidir.

| Familia | Sin certificar | A | B | C | Sin diagnóstico |
|---|---:|---:|---:|---:|---:|
| 0–1 | 35 | 11 | 0 | 24 | 0 |
| 0–3 | 17 | 8 | 0 | 9 | 0 |

## 6. Cómo certifica el original los pares con brecha 1

Encontrando una solución en la LB del punto de reparación, o subiendo la LB.

| Familia | Pares | Certifica en la LB del punto de reparación | Certifica con LB mayor | Sin certificar |
|---|---:|---:|---:|---:|
| 0–1 | 94 | 52/94 (55 %) | 0/94 (0 %) | 42/94 (45 %) |
| 0–3 | 145 | 71/145 (49 %) | 6/145 (4 %) | 68/145 (47 %) |

## 7. Lectura

1. **En la familia 0–1, la brecha 1 es un problema de capacidad casi perfecta.** En los 95 pares 0–1 con brecha 1, la LB es siempre la cota de capacidad ⌈Σw/C⌉. La holgura total en la LB tiene una mediana de 0,16 posiciones: para llegar a la LB hay que empaquetar casi sin espacio libre. En 0–3, la holgura mediana es de 0,56, y en el 16 % de los pares la LB la fija el camino de precedencias.
2. **Las precedencias no orientan el vecindario en 0–1.** La mitad de los arcos tiene separación 0 (en 0–3, un cuarto) y la cota de camino queda muy por debajo de la LB (mediana 118 posiciones, frente a 35 en 0–3). Los intentos de vecindario nunca fallan por ventana (WINDOW_INFEASIBLE 0 %, frente a 69 % en 0–3). La guía, que elige ítems por sus ventanas de precedencia, casi no tiene información que usar.
3. **El vecindario es demasiado local para una solución tan ajustada.** En 0–1, el 87 % de los intentos termina en INFEASIBLE: CP-SAT prueba que dentro del vecindario no hay solución. El 82 % de las reparaciones agota los 0,75 s sin aceptar. La reparación se acepta en el 18 % de los pares, frente al 53 % en 0–3. Sin embargo, la solución existe: en 11 de los 35 pares sin certificar el diagnóstico la encontró (clase A), y en 0–1 el original certifica siempre en la LB, nunca subiéndola.
4. **La holgura explica parte de la diferencia, no toda.** Con la misma holgura, la aceptación en 0–1 sigue siendo menor (8 % frente a 42 % en el tercil bajo; 30 % frente a 78 % en el medio). Lo que falta lo explica el punto 2: sin precedencias que restrinjan, el reacomodo necesario abarca más ítems de los que entran en un vecindario.
5. **La brecha en 0–1 es bimodal.** Hay 811 pares con brecha 0, 95 con brecha 1, 1 con brecha 2–3 y 668 con brecha 4 o más (mediana 28). O la heurística inicial llega a la LB de capacidad, o queda lejos. Esto importa para el diagnóstico pendiente de la brecha ≥ 4.

**Conclusión (posterior, no confirmatoria):** la reparación funciona cuando las precedencias delimitan el problema (0–3), porque el vecindario guiado por ventanas captura el reacomodo necesario. En 0–1 con brecha 1, el obstáculo es empaquetar casi sin holgura, un problema de bin packing puro, y un vecindario local guiado por precedencias no lo alcanza. Una variante para 0–1 tendría que elegir el vecindario por capacidad (posiciones y ítems que dejan espacio libre aprovechable) o usar un modelo de empaquetado más global.
