# Por qué CP-SAT global funcionaba: una regla de lista

**Fecha:** 22-12-2026 · Exploratorio, posterior al experimento 29. Sin protocolo congelado.

## Conclusión

**El resultado del experimento 29 no se debe a CP-SAT.** Una regla de lista de unos milisegundos iguala o supera a CP-SAT global en los mismos pares. Lo que aportaba el brazo era una prioridad que las heurísticas iniciales de PrecPack no logran suplir.

**La regla:** llenar las posiciones en orden; en cada una, poner primero el ítem disponible con la **cola más larga** (desfase máximo acumulado hacia sus sucesores) que quepa y, a igualdad, el más pesado. Se corre en sentido directo e inverso y se toma la mejor. Es la regla clásica de camino crítico, o menor inicio más tardío: **no es una contribución nueva**.

## Evidencia

1. **Registro de CP-SAT** (12 pares). En los 4 pares 0–3 en que llega a la LB lo hace en la primera solución, con unas 730–980 decisiones y 0–3 conflictos: es una construcción voraz, no una búsqueda.
2. **La regla fuera de PrecPack** (`lista.csv`, 37 pares 0–3 del exp. 29): la directa llega a la LB en 18 pares y la inversa en 19; CP-SAT, en 17. Con solo peso o solo índice, en 0: lo que importa es la cola.
3. **La regla integrada en PrecPack**, 75 s (`resultados_integrada.csv`; los otros brazos son los del exp. 29):

| Certificados | Original | CP-SAT global | Haz | Regla |
|---|---:|---:|---:|---:|
| 0–3 (37 pares) | 9 | 26 | 13 | **27** |
| 0–1 (12 pares que el original no certificó) | 0 | 0 | 4 | **4** |

En 0–3 la regla gana 18–0 al original y 1–0 a CP-SAT, con mejor UB final en 8 pares y peor en ninguno. Tarda como máximo 0,02 s. Los 12 pares de 0–1 se eligieron porque el original falla en ellos, así que no miden la ventaja en toda la familia.

## Cuándo funciona (pares con brecha ≥ 1 y 2,5 o más ítems por posición)

| Familia | LB = camino más largo | LB > camino |
|---|---|---|
| 0–3 | llega a la LB en 124 de 169 | 8 de 432 |
| 0–1 | 0 de 2 | 1 de 237 |

Cuando la LB es la del camino más largo, manda la cadena crítica, y dar prioridad a la cola casi basta. Los 17 pares que ganaba CP-SAT son todos de este tipo. En 0–1 casi nunca se da, por eso ahí no se llega a la LB. El umbral de 6 ítems por posición era una aproximación indirecta de esto.

## Qué pasa con la reparación (brecha 1–3)

- La regla llega a la LB en **0 de los 37** pares que ganaba la reparación con brecha 1 y en **3 de los 18** con brecha 2–3.
- De esos 55 pares, solo 2 tienen LB = camino. **La reparación trabaja donde manda la capacidad; la regla, donde manda el camino.** Son complementarias.
- Solo se midió la llegada directa a la LB. Falta ver si PrecPack con la regla cierra alguno más por su cuenta.

## Consecuencias

1. CP-SAT global para brecha ≥ 4 **deja de ser parte de la propuesta**; se reemplaza por la regla.
2. El PrecPack original es un punto de comparación débil en pares con LB = camino. La reparación debe evaluarse también contra **PrecPack + regla**.
3. **Literatura de BPP-GP** (`Fuentes/`): Kramer, Dell'Amico e Iori (2017, sección 5.1) construyen con First Fit en orden de precedencias, llenado máximo por posición y un MILP corto. PrecPack (secciones 2.1 y 2.2) usa orden topológico, por peso y 20 órdenes al azar; después, puntajes de peso y sucesores, y una programación dinámica acotada. Ninguno describe la cola más larga como prioridad para construir la solución, aunque ambos calculan colas para las cotas. En programación de proyectos esa prioridad es habitual, así que se puede presentar como una omisión útil de señalar, no como un método nuevo. No se revisó el resto de la literatura.

## Lo que abre

Si PrecPack partiera de la regla, en los pares con 2,5 o más ítems por posición de la familia 0–3:

- 69 de los 310 pares con brecha ≥ 4 quedarían cerrados al inicio;
- **109 pasarían a brecha 1–3, el rango donde trabaja la reparación**;
- en los de brecha 1–3, 63 de 291 quedarían cerrados y 228 seguirían en ese rango.

La reparación tendría así 337 pares 0–3 en su rango, frente a 291. En 0–1 casi no cambia: 5 pares pasan de brecha ≥ 4 a 1–3. **Probado en el experimento 31** (102 de los 109, sin los reservados): la reparación no cerró ninguno. Ver `../Regla y reparacion/informe.md`.

## Reproducir

```powershell
python ver_log.py      # registros de CP-SAT, 12 pares (~20 s)
python lista.py        # reglas de lista en los 86 pares (~5 s)
python poblacion.py    # regla en los 3.150 pares (~10 s)
python integrada.py --lista lista_integrada.csv --work corridas --results resultados_integrada.csv --cores 0 2 4 6   # ~7 min
```
