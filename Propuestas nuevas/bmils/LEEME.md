# BM-ILS reimplementada

Versión propia del algoritmo de Kramer, Dell'Amico e Iori (2017, *IJPR* 55(21), 6288–6304), escrita a partir del artículo para usarla como control. No es el código de los autores.

## Fidelidad

Sigue los algoritmos 1 a 3: búsqueda local por lotes con Relocate, Swap(2,1) y Push, aptitud ΣL², perturbación con ρ en [1, max(8, n/15)] y parada al llegar a la LB o al tiempo. Diferencias:

- Sin el arranque corto con el modelo exacto en CPLEX.
- Sin el refuerzo de pesos SSPC, que en el artículo solo se usa con n ≤ 100.
- El llenado de posiciones de la solución inicial usa una enumeración con tope de nodos en lugar de CPLEX.
- Elecciones donde el artículo no detalla: un movimiento del lote se descarta si alguno de sus ítems ya cambió de posición; al bajar el número de posiciones se vuelve a explorar; las posiciones vacías que las precedencias permiten quitar se quitan también tras la búsqueda local.

## Comprobaciones

- `verificar.py`: 1.272.194 movimientos iguales a los de una enumeración por fuerza bruta (240 instancias) y óptimo exacto en 150 de 150 instancias de 16 ítems.
- Todas las soluciones se validan en C++ y de nuevo en Python.

## Contraste con lo publicado

El procesador del artículo tiene un CPUmark de 1.086 por hilo; el nuestro es varias veces más rápido, así que 60 s aquí equivalen a más tiempo allí. No se midió el factor.

**Ítems grandes, 1.000 ítems, SALBP-I (`tabla3.py`, 5 de 25 pares por clase, 60 s):** brecha media 0,93 %, frente a 1,07 % (180 s) y 0,96 % (300 s) publicadas. Las siete clases quedan cerca de su cifra (`tabla3.txt`).

**Todas las clases (`tabla1.py`, los mismos 42 pares de la tabla 1):**

| Grupo | Nuestra: óptimos / brecha | Publicada (300 s) |
|---|---|---|
| 100, SALBP-I (20 s) | 40 / 0,15 % | 39 / 0,24 % |
| 100, BPP-P (20 s) | 39 / 0,22 % | 39 / 0,22 % |
| 100, 0–1 (20 s) | 39 / 0,24 % | 36 / 0,42 % |
| 100, 0–3 (20 s) | 33 / 0,60 % | 34 / 0,51 % |
| 1.000, 0–1 (60 s) | 20 / 0,56 % | 18 / 0,66 % |
| 1.000, 0–3 (60 s) | 5 / 2,24 % | 4 / 1,92 % |

Las cotas inferiores no son las mismas: aquí se usa la mejor entre las nuestras y la de PrecPack (`cotas_precpack.py`). En 0–3 con 1.000 ítems nuestra versión rinde algo peor; en varias clases de ítems pequeños (peso medio ≤ 0,23 C) queda por detrás de PrecPack. **Es un control válido para ítems grandes, no para ítems pequeños.**
