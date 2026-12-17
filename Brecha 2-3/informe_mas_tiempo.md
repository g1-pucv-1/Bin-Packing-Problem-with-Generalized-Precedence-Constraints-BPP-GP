# ¿Avanza la reparación iterativa con más tiempo? (16-12-2026)

Análisis posterior a la evaluación, fuera de PrecPack. Script `verificar_mas_tiempo.py`, resultados en `verificar_mas_tiempo.csv`.

## Método

- **Casos:** los 22 pares de la evaluación con brecha 2–3 que la iterativa no certificó.
  - 14 pares *con avance*: la iterativa ya había quitado al menos una posición. Se parte de la última solución reparada.
  - 8 pares *sin avance*: se parte de la asignación final del brazo.
- **Prueba:** se sigue reparando hacia la LB del punto de reparación con `run_iterative`, con presupuestos de 0,75 s (control), 5 s y 20 s.

## Resultados

| Grupo | Pares | 0,75 s: mejora / llega a la LB | 5 s | 20 s |
|---|---:|---|---|---|
| Con avance | 14 | 0 / 0 | 1 / 1 | 2 / 2 |
| Sin avance | 8 | 1 / 0 | 2 / 0 | 3 / 0 |

- **Los que llegan a la LB:**
  - 1000_157 lo logra en 0,78 s, apenas por encima del presupuesto actual;
  - 1000_155 lo logra en 15,2 s.
- **Por qué los demás no avanzan:**
  - En 6 pares la reparación recorre toda la lista de vecindarios sin encontrar solución, en 0,1 a 11 s: ningún vecindario de hasta 80 ítems sirve.
  - En el resto, se agotan los 20 s.

## Conclusión

- El presupuesto fijo no es el cuello de botella. Más tiempo rescata como mucho 2 de 22 pares, y solo con 20 s.
- Lo que frena es el último paso hasta la LB. En esos pares, o la LB no es el óptimo, o la solución exige cambios fuera de los vecindarios locales.
- Un presupuesto renovable no daría una mejora evidente, así que no se justifica evaluarlo integrado.
- Los pasos iniciales suelen ser rápidos. Por eso, para brechas de 4 a 6, conviene probar primero la iterativa tal como está, con 0,75 s.
