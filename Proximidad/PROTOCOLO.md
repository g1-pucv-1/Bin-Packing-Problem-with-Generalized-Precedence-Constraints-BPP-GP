# Protocolo: vecindario por proximidad (búsqueda por proximidad adaptada a CP-SAT)

**Estado:** CONGELADO el 17-12-2026; se lanzó la opción completa (74 pares, C + V1 + V2). Prueba de humo: 2 pares con límite de 3 s, sin fallas (`prueba_humo/`). Nota: `diagnostico.csv` conserva la clasificación original (19 A, 33 C); en el análisis 750_18 y 750_286 se cuentan como A, según la actualización del experimento 12.

## Pregunta

En los pares que la reparación actual no certifica, ¿encuentra CP-SAT la solución con menos posiciones si se le deja elegir libremente qué ítems mover, con un objetivo que lo empuja a mantenerse cerca del incumbente, como en Fischetti y Monaci (2014)? La reparación actual, en cambio, fija de antemano un vecindario de 24 a 80 ítems.

## Sondeo previo (16-12-2026, `sondeo.py`; no forma parte de la prueba)

Se probaron cuatro formulaciones en 2 o 3 pares con brecha 1 sin certificar, entre ellos 750_208 y 500_315, que la reparación con todas las posiciones resolvió en 0,5 y 0,3 s.

| Formulación | Punto de partida | Resultado |
|---|---|---|
| Proximidad pura: UB − 1 posiciones, posición eliminada variable, minimizar ítems movidos | Pista infactible (el incumbente desplazado) | **Sin solución** en 15 s, con 1 y con 8 workers |
| La misma con radio (a lo más 24 o 48 ítems movidos) | Pista infactible | **Sin solución** en 10 s |
| Posición eliminada fija, la correcta (bastaba mover 19 ítems) | Pista infactible | **Sin solución** en 10 s, con y sin radio |
| **Vaciar la última posición:** UB posiciones, minimizar la carga de la última | **Incumbente factible** | Con 1 worker no mejora. Con 8 workers resolvió 500_315 en 4,5 s; 750_208 y 500_204 no, en 10 s |

**Lectura del sondeo:**
- La proximidad "pura" no sirve con CP-SAT. Si el modelo arranca de una solución infactible, CP-SAT no encuentra ninguna solución, ni siquiera cuando existe una a 19 ítems de distancia.
- Solo funciona si parte de una solución factible y usa los trabajadores de vecindarios grandes de CP-SAT, que requieren varios workers.
- Por eso la prueba usa la formulación **"vaciar"**, la adaptación viable de la búsqueda por proximidad: la cota superior se mantiene, el incumbente es factible y el objetivo empuja a vaciar las posiciones sobrantes sin alejarse del incumbente.

## Casos (sin sorteo)

74 pares que la reparación no certificó a 75 s, con su asignación final como incumbente:
- **Brecha 1:** los 52 pares del diagnóstico, 31 de evaluación y 21 de diseño. De ellos, 21 son de clase A (existe una solución en la LB) y 31 de clase C (sin decidir).
- **Brecha 2–3:** los 22 pares de la evaluación que la iterativa no certificó.

## Variantes (fuera de PrecPack, `probar_proximidad.py`)

| Variante | Modelo | Workers | Límite |
|---|---|---:|---:|
| **C (control)** | Reparación con todas las posiciones (experimento 12) en brecha 1; iterativa con todas las posiciones en brecha 2–3 | 1 | 20 s |
| **V1 vaciar** | Horizonte UB, pista igual al incumbente; minimizar la carga (peso) en las posiciones por encima de la LB | 8 | 20 s |
| **V2 vaciar + proximidad** | Como V1, más una penalización por ítem movido respecto del incumbente: objetivo = carga · (n + 1) + movidos, es decir, primero vaciar y después mover lo menos posible | 8 | 20 s |

- **Semilla:** CP-SAT con random_seed 1.
- **Validación:** cada solución se valida con `Instance.validate` y se guarda.
- **Registro por par:** si llegó a la LB, la mejor UB alcanzada, el tiempo hasta cada mejora (con cortes leídos a 0,75, 5 y 20 s), el número de ítems movidos y el estado final.

## Análisis y regla de decisión (fijados antes de correr)

1. **Pares rescatados (llegan a la LB) por variante** y su tiempo, separados por brecha y por clase (A o C).
2. **Rescates nuevos:** pares que V1 o V2 resuelven y C no.
3. **Decisión:**
   - **Seguir** (diseñar la integración en PrecPack con reparación multihilo) si V1 o V2 rescatan **al menos 3 pares que C no rescata** dentro de 20 s.
   - **Descartar** la proximidad, como resultado negativo registrado, si rescatan menos de 3 pares nuevos o solo los que C ya resuelve.
   - En los dos casos se informa cuántos rescates ocurren dentro de 0,75 s y de 5 s, porque la integración actual da 0,75 s.

## Limitaciones conocidas de antemano

- **Workers:** la variante necesita varios workers. Dentro de PrecPack, la reparación hoy usa uno, y en las evaluaciones corrían 3 o 4 procesos en paralelo. Integrarla exigiría reservar núcleos durante la reparación.
- **No hay pares nuevos con brecha 1 a 3** para una evaluación confirmatoria: todos se usaron en diseño o evaluación. Cualquier integración posterior sería exploratoria, o requeriría otra población, como otros tamaños de instancia.
- **Sin el incumbente previo a la reparación** de los pares que la guiada sí acepta, no se puede medir si la variante retrasaría esos aciertos. Esto queda para la fase de integración.

## Costo estimado

| Opción | Corridas | Estimado |
|---|---|---|
| **Completa** (74 pares, C + V1 + V2) | 222 | **30–35 min**: C en 4 procesos (unos 6 min); V1 y V2 en 2 procesos de 8 workers (unos 25 min, menos si resuelven antes) |
| **Reducida** (74 pares, C + V1) | 148 | **15–20 min** |

## Resultados (17-12-2026)

222 corridas sin fallas (`resultados_C.csv`, `resultados_V.csv`, `registro_C.log`, `registro_V.log`); análisis con `analizar_proximidad.py`. Cada solución se validó y se guardó en `soluciones/`.

**Pares que llegan a la cota inferior** (acumulado a 0,75 / 5 / 20 s)

| Grupo | Pares | C, control | V1, vaciar | V2, vaciar + proximidad |
|---|---:|---|---|---|
| Brecha 1, clase A | 21 | 2 / 4 / 5 | 0 / 0 / 0 | 0 / 0 / 0 |
| Brecha 1, clase C | 31 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| Brecha 2–3 | 22 | 1 / 2 / 3 | 1 / 5 / 5 | 0 / 4 / 5 |
| **Total** | **74** | **3 / 6 / 8** | **1 / 5 / 5** | **0 / 4 / 5** |

- **Rescates nuevos frente a C:** 3, los mismos con V1 y con V2, todos de brecha 2–3 y de la familia 0–3:
  - 500_237, en 0,43 s con V1;
  - 1000_377, en 1,19 s;
  - 1000_396, en 3,36 s; partía de brecha 2.
- **Pares que C resuelve y V1 no:** 6, entre ellos los 5 de brecha 1.
- **Entre las dos:** C y V1 juntas llegan a la LB en 11 de los 74 pares.
- **V2 no mejora a V1:** resuelve los mismos 5 pares y tarda más (1,0–12,3 s frente a 0,4–3,4 s). La penalización por mover ítems, que es la parte "de proximidad", no aporta.

**Decisión según la regla prefijada:** SEGUIR, porque V1 y V2 rescatan 3 pares nuevos con un umbral de 3. Hay que leerla con cuatro reservas:
- se cumple justo en el umbral y solo en brecha 2–3;
- en brecha 1 la variante no resuelve ninguno de los 21 pares con solución conocida, mientras que los vecindarios pequeños resuelven 5;
- dentro de 0,75 s solo rescata 1 par y necesita 8 workers;
- lo que aporta es el modelo global de CP-SAT, que parte de una solución factible y usa sus vecindarios internos, no la proximidad en sí.

**Lectura:**
- Los dos enfoques son complementarios. Los vecindarios guiados pequeños funcionan cuando basta mover pocos ítems alrededor de una posición, sobre todo con brecha 1. El modelo global ayuda cuando hay que quitar más de una posición o el cambio se reparte por la solución, como en brecha 2–3.
- Una integración razonable sería una fase final con "vaciar" multihilo, de 1 a 4 s, solo con brecha 2–3 y solo después de que falle la iterativa.
- No quedan pares nuevos con brecha 2–3 para confirmarlo, así que cualquier integración sería exploratoria o requeriría otra población.
