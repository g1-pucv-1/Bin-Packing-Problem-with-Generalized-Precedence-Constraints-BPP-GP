# Vecindario por proximidad (experimento 19)

**Fecha:** jueves 17 de diciembre de 2026 · **Quién:** Ignacio Carrillo, computadora personal

Este informe resume la prueba congelada en `PROTOCOLO.md`. Las fuentes son:
- `resultados_C.csv` y `resultados_V.csv`: 222 corridas sin fallas;
- `registro_C.log` y `registro_V.log`;
- las soluciones validadas de `soluciones/`.

Las cifras salen de `analizar_proximidad.py`, el análisis fijado antes de correr. Las huellas SHA-256 están en `huellas.txt`, y las de los dos CSV coinciden con los archivos analizados.

## Pregunta

La reparación guiada fija de antemano un vecindario de 24 a 80 ítems alrededor de una posición. En los pares que no certifica, ¿encuentra CP-SAT la solución con menos posiciones si se le deja elegir libremente qué ítems mover, con un objetivo que lo empuja a quedarse cerca del incumbente, como en la búsqueda por proximidad de Fischetti y Monaci (2014)?

## Diseño

- **Casos (sin sorteo):** 74 pares que la reparación no certificó a 75 s, con su asignación final como incumbente:
  - 52 de brecha 1 (31 de evaluación y 21 de diseño). De ellos, 21 son de clase A, con una solución en la LB demostrada, y 31 de clase C, sin decidir. Esto ya incluye a 750_18 y 750_286 como A, según el experimento 12.
  - 22 de brecha 2–3, de la evaluación, que la iterativa no certificó. Todos son de la familia 0–3.
- **Variantes, todas fuera de PrecPack, con 20 s y CP-SAT con random_seed 1:**

| Variante | Modelo | Workers |
|---|---|---:|
| **C, control** | Reparación con todas las posiciones (experimento 12) en brecha 1; iterativa con todas las posiciones en brecha 2–3 | 1 |
| **V1, vaciar** | Horizonte UB y el incumbente factible como pista; minimiza la carga en las posiciones por encima de la LB | 8 |
| **V2, vaciar + proximidad** | V1 más una penalización por ítem movido: carga · (n + 1) + movidos | 8 |

- **Parada:** las tres variantes se detienen al llegar a la LB. Para cada par se registra el tiempo hasta cada mejora y si llegó a la LB a los 0,75, 5 y 20 s.
- **Por qué «vaciar» y no proximidad pura:** en un sondeo previo (`sondeo.py`, 16-12), pedir UB − 1 desde una pista infactible no dio ninguna solución en 10–15 s, ni con radio ni fijando la posición correcta. Solo funcionó partir del incumbente factible con varios workers.
- **Regla de decisión (fijada antes):**
  - seguir si V1 o V2 rescatan al menos 3 pares que C no rescata dentro de 20 s;
  - si no, descartar la variante como resultado negativo.

## Resultados

### 1. Pares que llegan a la cota inferior

Valores acumulados a 0,75 / 5 / 20 s.

| Grupo | Pares | C, control | V1, vaciar | V2, vaciar + proximidad |
|---|---:|---|---|---|
| Brecha 1, clase A | 21 | 2 / 4 / 5 | 0 / 0 / 0 | 0 / 0 / 0 |
| Brecha 1, clase C | 31 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| Brecha 2–3 | 22 | 1 / 2 / 3 | 1 / 5 / 5 | 0 / 4 / 5 |
| **Total** | **74** | **3 / 6 / 8** | **1 / 5 / 5** | **0 / 4 / 5** |

### 2. Detalle de los rescates

Todos son de la familia 0–3. «Movidos» cuenta los ítems cuya posición difiere del incumbente.

| Par | Conjunto | LB → UB inicial | C | V1 | V2 |
|---|---|---|---|---|---|
| 500_315 | brecha 1 (A) | 68 → 69 | 0,35 s | — | — |
| 500_321 | brecha 1 (A) | 71 → 72 | 0,85 s | — | — |
| 750_18 | brecha 1 (A) | 102 → 103 | 2,58 s | — | — |
| 750_208 | brecha 1 (A) | 166 → 167 | 0,46 s | — | — |
| 750_286 (0–1) | brecha 1 (A) | 167 → 168 | 7,53 s | — | — |
| 1000_157 | brecha 2–3 | 140 → 141 | 0,81 s | — | — |
| 750_250 | brecha 2–3 | 117 → 118 | 0,22 s | 1,42 s (26 movidos) | 4,53 s (32) |
| 1000_155 | brecha 2–3 | 139 → 140 | 15,49 s | 3,31 s (50) | 12,35 s (42) |
| **500_237** | brecha 2–3 | 92 → 93 | — | **0,43 s** (59) | 1,00 s (384) |
| **1000_377** | brecha 2–3 | 155 → 156 | — | **1,19 s** (604) | 2,15 s (74) |
| **1000_396** | brecha 2–3 | 145 → 147 | — | **3,36 s** (249) | 4,34 s (190) |

En negrita, los 3 rescates nuevos frente a C. El par 750_286 es el único de la familia 0–1.

- **Las LB indicadas son las del incumbente.** En brecha 2–3, la iterativa ya había bajado la UB dentro de PrecPack, así que la brecha que quedaba al empezar era de 1 en 15 de los 22 pares, de 2 en 2 y de 3 en 5. Los rescates parten todos de brecha 1, salvo 1000_396, que partía de 2 y que V1 cerró en dos pasos (146 a los 3,27 s y 145 a los 3,36 s). Ninguna variante llegó a la LB en los 5 pares que partían de brecha 3.
- **V1 cierra sus rescates con estado OPTIMAL:** demuestra que no queda carga sobre la LB. V2 se detiene en estado FEASIBLE al llegar a la LB.
- **El número de ítems movidos no mide la distancia.** Como la búsqueda se detiene en la primera solución en la LB, V2 no llega a minimizar los movimientos (en 500_237 mueve 384 ítems, frente a 59 de V1). Además, en C, eliminar una posición desplaza todos los ítems que vienen después, lo que infla la cuenta.

### 3. Comparación con el control

- **Rescates nuevos frente a C:** 3 con V1 y los mismos 3 con V2: 500_237, 1000_377 y 1000_396.
- **Pares que C rescata y V1 no:** 6. Son los 5 de brecha 1 y 1000_157, que C resuelve en 0,81 s.
- **C y V1 juntas** llegan a la LB en 11 de los 74 pares; las tres variantes juntas, también en 11.
- **Dentro de 0,75 s,** el presupuesto que hoy tiene la reparación integrada, V1 rescata 1 par y C, 3.
- **Mejoras parciales en brecha 2–3:**
  - C baja la UB sin llegar a la LB en 3 pares más (750_290, 750_292 y 750_296), siempre cerca de los 20 s.
  - V1 y V2 solo bajan la UB en los pares donde llegan a la LB.

### 4. V2 frente a V1

V2 resuelve exactamente los mismos 5 pares que V1 y siempre tarda más: entre 1,0 y 12,3 s, frente a 0,4 y 3,4 s. La penalización por ítem movido, que es la parte «de proximidad», no aporta y frena la búsqueda.

## Decisión según la regla prefijada

**SEGUIR:** V1 y V2 rescatan 3 pares nuevos, y el umbral era 3. La decisión debe leerse con estas reservas:

1. **Se cumple justo en el umbral y solo en brecha 2–3:** 3 de 22 pares, todos de la familia 0–3.
2. **En brecha 1 no aporta nada:** no resuelve ninguno de los 21 pares con solución conocida, mientras que los vecindarios pequeños de C resuelven 5.
3. **La comparación no es pareja en cómputo:** V1 usa 8 workers y C usa 1, y dentro de 0,75 s V1 rescata solo 1 par. No se probó V1 con 1 worker. El sondeo previo indica que así no mejora, pero se hizo en solo 3 pares.
4. **Lo que aporta es el modelo global, no la proximidad:** sirve partir de una solución factible y dejar que los vecindarios internos de CP-SAT elijan qué mover. El término de proximidad (V2) empeora los tiempos.
5. **Es un análisis exploratorio:** los 74 pares son los fallos de la reparación en conjuntos ya usados para diseño y evaluación. No quedan pares nuevos de 500 a 1.000 ítems con brecha 1 a 3 para confirmar una integración.

## Conclusión

- **Los dos enfoques se complementan.** Los vecindarios guiados pequeños funcionan cuando basta mover pocos ítems alrededor de una posición, sobre todo con brecha 1. El modelo global «vaciar» ayuda en algunos pares de brecha 2–3, donde el cambio se reparte por la solución.
- **Integración posible:** una fase final con «vaciar» (V1) multihilo, de 1 a 4 s, solo con brecha 2–3 y solo después de que falle la iterativa. Su costo dentro de PrecPack sería reservar núcleos durante la reparación.
- **Comprobaciones antes de integrarla:** repetir V1 con 1 worker y con 0,75, 2 y 5 s en los 22 pares de brecha 2–3, unos 10 min, para separar el efecto de la idea del de los núcleos.
- **En el artículo:** la proximidad propiamente dicha (V2) se informa como resultado negativo. «Vaciar» se presenta como extensión exploratoria para brecha 2–3, no como parte de la contribución confirmada.
