# Diagnóstico de los pares que la reparación guiada no certifica

**Fecha:** martes 15 de diciembre de 2026 · **Quién:** Ignacio Carrillo, computadora personal

## Pregunta

En los pares con brecha 1 que la reparación guiada no certifica a 75 s, ¿qué falta para cerrar la brecha?

- **Clase A:** existe una solución en la cota inferior (LB). Faltaba la solución, y la reparación no la encontró.
- **Clase B:** la mejor solución (UB) ya era óptima. Faltaba subir la LB, y ninguna reparación podía ayudar.
- **Clase C:** indeterminado con el presupuesto usado.

## Casos y método

- **52 pares:** las filas `guided` no certificadas de la evaluación (31) y del diseño con brecha 1 (21). En todos, ub = lb + 1. El incumbente es la asignación final de la guiada.
- **Etapa 1:** PrecPack original (`buildplain`, revisión e1c4291) durante 600 s, con un tope de 4 GiB de memoria por proceso. Si certifica en la LB, el par es A; si certifica en la UB, es B.
- **Etapa 2**, solo si el par sigue abierto:
  - CP-SAT con vecindarios de 24 a 480 ítems durante 60 s; una solución lo hace A;
  - luego el modelo completo a horizonte UB − 1 durante 300 s: un infactible lo hace B, una solución lo hace A.
- **Ejecución:** 3 procesos en paralelo (núcleos 0, 2 y 4), 6,8 h de CPU y unas 2,3 h de reloj. Ningún error en `registro.log`.
- **Archivos:** `diagnosticar.py` y `referencia_primal.py`, cuyas huellas están en `huellas.txt`; `diagnostico.csv`; los testigos y resúmenes de cada par, en `corridas/`.

## Resultados

| Conjunto | A | B | C | Total |
|---|---:|---:|---:|---:|
| Evaluación | 9 | 0 | 22 | 31 |
| Diseño | 10 | 0 | 11 | 21 |
| **Total** | **19** | **0** | **33** | **52** |

| Estrato | A | C |
|---|---:|---:|
| 500 · separation-01 | 5 | 4 |
| 500 · separation-03 | 3 | 2 |
| 750 · separation-01 | 3 | 7 |
| 750 · separation-03 | 2 | 3 |
| 1000 · separation-01 | 3 | 13 |
| 1000 · separation-03 | 3 | 4 |

**Qué decidió cada caso**
- **17 A**: PrecPack original certificó en la LB, en un tiempo de 78 a 485 s (mediana: 200 s).
- **2 A**: PrecPack se quedó sin memoria y luego los vecindarios encontraron la solución (500_321 y 750_208, separation-03).
- **33 C**: PrecPack terminó sin memoria en 26 y por tiempo en 7. En los 33, los vecindarios no encontraron solución y el modelo completo terminó UNKNOWN.
- **Memoria pico de PrecPack:** mediana de 1,8 GiB en los A; en los C, mediana de 4,0 GiB, es decir, el tope.

## Interpretación

1. **En todos los casos decididos faltaba la solución, no la cota.** En los 19, la LB a 75 s ya era el óptimo: la guiada no certificó porque no encontró una solución con una posición menos. En esos pares, la reparación todavía tiene margen.
2. **No se demostró ningún caso B, pero el diagnóstico tiene sesgo hacia A.** Para demostrar un B había que probar que el problema con una posición menos es infactible. El modelo completo de CP-SAT nunca lo logró en 300 s, y PrecPack se quedó sin memoria en la mayoría de los abiertos. Encontrar una solución es más fácil que probar que no existe, así que los C pueden esconder tanto A como B.
3. **Encontrar la solución que falta es difícil.** PrecPack necesitó de 1,3 a 8 minutos. Los vecindarios grandes de CP-SAT, durante 60 s, la encontraron en solo 2 de los 35 pares que llegaron a la etapa 2. Agrandar el vecindario de la reparación no basta; harían falta más tiempo o una búsqueda distinta.
4. **Lo indeterminado se concentra en separation-01 grandes:** 13 de 16 pares en 1000-01 y 7 de 10 en 750-01. Allí, el límite práctico del diagnóstico fue la memoria (4 GiB).

## Implicaciones para el trabajo

- El resultado confirmatorio no cambia; este diagnóstico describe sus límites. Al menos 19 de los 52 pares no certificados (37 %) son mejorables por el lado primal.
- **Para el borrador:** en la discusión cabe la frase "en todos los pares no certificados cuyo óptimo pudo determinarse, la LB ya era óptima y faltó la solución". Debe acompañarse del sesgo del punto 2.
- **Si se quiere seguir**, hay dos opciones; las dos superan los 15 minutos y requieren confirmación previa:
  - repetir los 33 C con más memoria o en serie, para decidir más casos;
  - probar una reparación más persistente en los A, por ejemplo reintentar con otro vecindario después de un INFEASIBLE.

## Anexo: distancia entre el incumbente y la solución que faltó (15-12-2026)

Script `distancia.py`, resultados en `distancia.csv`. Se comparó la asignación final de la guiada con la solución de UB − 1 posiciones (testigo) en los 19 pares de clase A. Las medidas fueron tres:
- el número de ítems movidos tras eliminar la mejor posición p, como hace la reparación;
- una alineación monótona optimista;
- con CP-SAT (30 s, 8 workers), la solución de UB − 1 más cercana al incumbente, con la posición eliminada como variable y el testigo como pista.

| Pares | Ítems movidos hasta el testigo | Solución más cercana hallada por CP-SAT | Cota inferior de CP-SAT |
|---|---|---|---|
| 17 testigos de PrecPack | 376–958 (80–96 % de los ítems) | 276–958 | 4–7 |
| 500_321 (testigo de vecindarios) | 43 | **13** | 8 |
| 750_208 (testigo de vecindarios) | 19 | **7** | 4 |

- **Los testigos de PrecPack no miden la distancia necesaria.** PrecPack construye la solución desde cero, así que se parece poco al incumbente. CP-SAT tampoco logró acercarse ni subir la cota más allá de 4–7 ítems. En esos 17 pares, la distancia mínima queda indeterminada, entre unos 5 y varios cientos de ítems.
- **En los dos pares con testigo cercano, la solución estaba al alcance de la reparación por su tamaño:** bastaba mover 13 y 7 ítems, y la ronda más chica de la guiada libera 24. La posición que hubo que eliminar estaba en el lugar 21 y 24 del orden de la reparación, que solo prueba las 12 primeras.
- **El orden de los intentos también limita.** La reparación prueba las 12 posiciones con 24 ítems, luego con 48 y luego con 80. En 50 de las 90 reparaciones no aceptadas de la evaluación, los 0,75 s se agotaron antes de completar la ronda de 80 ítems. En las aceptadas, 45 de 60 acertaron en la primera ronda.
- **Implicación:** al menos una parte de los fallos se debe a qué posiciones e ítems se eligen, no al tamaño del vecindario. Probar más posiciones con vecindarios pequeños es una mejora concreta y barata de evaluar.

**Actualización:** la prueba de reparación con todas las posiciones (`Mejoras de la reparacion/informe_todas_posiciones.md`) encontró soluciones con UB − 1 posiciones en 750_18 y 750_286, que estaban en la clase C. La clasificación queda en 21 A, 0 B y 31 C.
