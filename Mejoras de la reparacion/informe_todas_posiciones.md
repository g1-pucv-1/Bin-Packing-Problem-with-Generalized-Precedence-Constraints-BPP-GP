# Reparación guiada con todas las posiciones (prueba fuera de PrecPack)

**Fecha:** martes 15 de diciembre de 2026 · **Quién:** Ignacio Carrillo, computadora personal

## Pregunta

En los pares que la guiada no certificó, ¿encuentra la solución que falta una reparación que pruebe todas las posiciones y no solo las 12 primeras del orden?

## Método

- **Casos:** los 52 pares con brecha 1 que la guiada no certificó a 75 s (31 de evaluación y 21 de diseño). El incumbente es la asignación final de la guiada (UB = LB + 1).
- **Control (`actual`):** el `run_arm` original de `piloto_otto.py`, con 12 posiciones, rondas de 24, 48 y 80 ítems y 0,75 s.
- **Variante (`todas`):** el mismo vecindario guiado y el mismo subproblema de CP-SAT (hasta 0,25 s por llamada), pero recorriendo todas las posiciones en el mismo orden, con rondas de 24, 48 y 80 ítems y hasta 20 s.
- **Ejecución:** fuera de PrecPack, en 4 procesos, durante unos 5 minutos. Cada solución se validó con UB − 1 posiciones y se guardó en `soluciones/`.
- **Archivos:** el script `probar_todas_posiciones.py`, los resultados en `todas_posiciones.csv` y el avance en `registro.log`.

## Resultados

- **Control:** no encontró solución en ninguno de los 52 pares, igual que dentro de PrecPack.
- **Variante:** la encontró en 5 de los 52 pares, todos de la evaluación.

| Par | Clase en el diagnóstico | Tiempo | Ronda | Lugar de la posición eliminada |
|---|---|---:|---:|---:|
| 500_315 · separation-03 | A | 0,32 s | 48 ítems | 50 de 69 |
| 500_321 · separation-03 | A | 0,76 s | 48 ítems | 15 de 72 |
| 750_208 · separation-03 | A | 0,50 s | 24 ítems | 23 de 167 |
| 750_18 · separation-03 | C → **A** | 2,49 s | 48 ítems | 58 de 103 |
| 750_286 · separation-01 | C → **A** | 6,70 s | 48 ítems | 59 de 168 |

- En todos los casos la posición que había que eliminar estaba fuera de las 12 que prueba la reparación actual.
- 3 de las soluciones aparecieron en menos de 0,8 s, es decir, dentro del presupuesto actual si se cambia el orden de los intentos.
- **Dos pares cambian de clase en el diagnóstico,** de C a A: 750_18 y 750_286. El total pasa a 21 A, 0 B y 31 C.
- **Dónde fallan los otros 47:** 26 llegaron a la ronda de 80 ítems y 6 agotaron toda la lista sin éxito. Del resto, casi todos los intentos llegaron a CP-SAT y resultaron infactibles (13.948 de 16.912).

## Interpretación

- **Recorrer todas las posiciones rescata una parte pequeña de los fallos:** 5 de 52, alrededor del 10 %. En la evaluación serían hasta 5 certificaciones más (de 120 a 125 de 151); con el presupuesto de 0,75 s, unas 3.
- **El límite principal no es la posición elegida.** En la mayoría de los pares, ningún vecindario de hasta 80 ítems alrededor de una posición tiene solución.
- **Costo posible en los pares que hoy sí acepta:** 15 de las 60 reparaciones aceptadas en la evaluación llegaron en las rondas de 48 u 80 ítems, en una de las 12 primeras posiciones. Si la ronda de 24 ítems recorre todas las posiciones, esos aciertos se retrasan. Este efecto no se pudo medir fuera de PrecPack, porque no se guardó el incumbente previo a la reparación de esos pares. Un orden intercalado, por ejemplo 12 posiciones en las tres rondas y luego el resto, evitaría el retraso.

## Implicaciones

- Es una mejora barata y segura en principio: cuando falla, el solver sigue igual. Pero su efecto es pequeño, y ya no hay pares nuevos con brecha 1 para confirmarlo sin sesgo.
- Lo más razonable es incorporarla, con el orden intercalado, a la versión iterativa para brecha 2–3. Allí hay pares sin usar y se puede evaluar con el esquema de diseño, protocolo congelado y evaluación.
- Para los fallos restantes haría falta otro tipo de vecindario, no solo más posiciones.
