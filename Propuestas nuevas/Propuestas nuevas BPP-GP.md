# Propuestas nuevas para BPP-GP: más allá de la brecha 1–3

**Fecha:** 21-12-2026 · **Estado:** exploración, no confirmatoria. No reemplaza a la propuesta actual (reparación iterativa guiada); busca líneas con mayor alcance sobre los 3.150 pares de 500 a 1.000 ítems.

## 1. Resumen

- La propuesta actual actúa sobre el **12,3 %** de los pares (brecha 1–3 en el punto de reparación). El 40 % ya está resuelto al terminar la inicialización y el **47,7 %** tiene brecha ≥ 4, donde la reparación no sirve (experimentos 16–17).
- Esa brecha ≥ 4 no es una población homogénea. **Dos tercios (1.050 de 1.503) son las instancias Otto con pesos de pico al medio**: peso medio ≈ C/2, unos 2 ítems por posición. En ellas *todos* los pares menos 40 tienen brecha ≥ 4 (mediana ≈ 25 posiciones), y en la muestra aleatoria de 60 pares PrecPack no certifica ninguno a 75 s (22 de 22). Son el ~76 % de lo que PrecPack deja abierto.
- En ese régimen **la cota inicial de PrecPack es débil por razones elementales**: en 365 de 1.090 pares la LB del punto de reparación es menor que el número de ítems con peso > C/2, que nunca pueden compartir posición. La cota L2 de Martello y Toth la supera en 827 de 1.050 pares (mediana +5, máximo +36), y en 16 de 22 pares de la sonda queda a ≤ 1 posición de la LB que PrecPack logra tras 75 s de búsqueda. Y CP-SAT con el modelo de scheduling **no encuentra ninguna solución** en 30 s en 21 de 22 pares, ni siquiera con restricciones redundantes. Ninguno de los dos lados está resuelto: es un régimen distinto, que pide un método propio.
- En el resto de la brecha ≥ 4 (453 pares con 4–7 ítems por posición), **CP-SAT global con el modelo cumulative es complementario a PrecPack**: en 9 pares de la sonda certifica uno que PrecPack deja en 112..119 a 75 s (en 1,1 s) y baja la UB en otros tres (p. ej. 154 → 139), donde la búsqueda de PrecPack nunca mejoró la UB inicial.
- Propuesta principal: **un método para el régimen de ítems medianos basado en emparejamiento** (cotas y heurística), más **una cartera PrecPack + CP-SAT** para el régimen de ítems pequeños. Juntas apuntan a ~47 % de los pares, frente al 12 % actual.
- **Prueba de P1 (21-12, exploratoria):** la cota de emparejamiento supera a L2 y a la LB del punto de reparación en el 80 % de los pares de M de 500 ítems, y una heurística simple de emparejar y secuenciar (2 s, un hilo) mejora la UB de PrecPack a 75 s en 16 de 22 pares. Integrada en PrecPack, la brecha final mediana baja de 12 a 7,5, **pero no certifica ningún par**. Detalle en P1.

## 2. Mapa de la población

Régimen M: n / LB < 2,5 (≈ 2 ítems por posición, peso medio ≈ 0,50·C). Régimen S: n / LB ≥ 2,5 (4–7 ítems por posición, peso medio ≈ 0,14–0,22·C). Datos: cribado de los 3.150 pares (`Familia 0-1/estructura_pares.csv`).

| Régimen | Familia | Brecha 0 | Brecha 1–3 | Brecha ≥ 4 | Brecha restante si ≥ 4, mediana* |
|---|---|---:|---:|---:|---:|
| M (pico al medio) | 0–1 | 0 | 0 | **525** | 25 |
| M (pico al medio) | 0–3 | 39 | 1 | **525** | 26 |
| S | 0–1 | 811 | 96 | 143 | 11 |
| S | 0–3 | 409 | 291 | 310 | 7 |
| **Total** | | 1.259 (40,0 %) | 388 (12,3 %) | 1.503 (47,7 %) | |

\* UB − max(LB, L2) en el punto de reparación.

- **La propuesta actual** vive en la columna "Brecha 1–3", casi toda en S.
- **El régimen M es un tercio de todos los pares**: exactamente 525 bases por familia, 175 por tamaño. Por su histograma (pesos casi normales en torno a C/2, unos 250 ítems > C/2 de 500) corresponde a la distribución de tiempos "con pico al medio" del generador de Otto et al. (2013); conviene confirmarlo con los metadatos de las instancias. Es una clase bien definida *a priori*, no un subgrupo encontrado en los datos, lo que evita el problema del subgrupo a posteriori que señaló la revisión.
- Referencia externa: en el artículo de PrecPack (tabla 5) quedan abiertos a 75 s 576 de 1.575 pares 0–1 y 759 de 1.575 pares 0–3 de 500 a 1.000 ítems (42 %). En la muestra aleatoria de 60 pares (`Medicion/diseno`), de los 29 abiertos, 22 son de M y 7 de S.

## 3. Lo que muestran las sondas (21-12-2026)

Sondas baratas, fuera de PrecPack y sin protocolo congelado; sirven para elegir líneas, no como evidencia confirmatoria. Scripts en `sondas/`.

### 3.1 Cotas elementales en el régimen M (`cota_jackson.py`, `cota_l2.py`, `cota_match.py`)

| Cota | Qué usa | Resultado frente a la LB del punto de reparación |
|---|---|---|
| Ítems > C/2 | Nunca comparten posición | Mayor en **365 de 1.090** pares de M. Ej.: 500_116, LB 254 y 260 ítems > C/2; 500_50, LB 256 y 267 ítems (PrecPack llega a 268 tras 20 s de búsqueda) |
| Una máquina (Jackson) | Los ítems > C/2 como trabajos unitarios con cabezas y colas por los desfases | Igual al conteo anterior salvo en 65 pares: las precedencias por sí solas aportan poco |
| L2 (Martello y Toth) | Solo pesos | Mayor en **827 de 1.050** pares con brecha ≥ 4 (mediana +5, máximo +36). No cierra ninguno |
| Emparejamiento con conflictos | Sin los ítems ≤ C/3, cada posición tiene ≤ 2 ítems: LB = (ítems grandes) − ν(G), con G = pares que caben y sin camino de desfase ≥ 1 entre ellos | En 8 pares de 500 ítems: +0 a +3 sobre L2, en 1–2 s (aristas: 17–36 mil) |

**Por qué PrecPack no lo ve.** Antes del punto de reparación solo calcula la cota de capacidad, la de camino y la *window-DFF* (`window_dff.cpp`), que recorre la familia de funciones de Fekete y Schepers por ventanas. La cota por generación de columnas, que sí capturaría esto, solo se activa con ≤ 100 ítems. Conviene confirmar en el código por qué la *window-DFF* no alcanza siquiera el conteo de ítems > C/2 (posible salida temprana cuando el camino más largo es corto).

### 3.2 CP-SAT con el modelo de scheduling (`sonda_cpsat.py`)

Modelo: posición entera por ítem, `add_cumulative` con intervalos de largo 1 y capacidad C, desfases como restricciones lineales, minimizar el máximo. Desde cero, horizonte = UB del punto de reparación, 30 s, **8 workers** (PrecPack usa 1 hilo: la comparación no es justa, solo orienta). 31 pares con brecha ≥ 4 de `Medicion/diseno`, comparados con PrecPack a 75 s.

| Régimen | Pares | CP-SAT encuentra solución | LB de CP-SAT frente a PrecPack 75 s | Resultado |
|---|---:|---:|---|---|
| M | 22 | **1 de 22** (y peor que PrecPack) | mayor en 6, menor en 9 | CP-SAT puro no sirve en M |
| S | 9 | 9 de 9 | igual o mayor en 9 | Certifica 750_249 en 1,1 s (PrecPack: 112..119); UB mejor en 1000_100 (139 frente a 154), 1000_133 (230 frente a 239) y 1000_127 (224 frente a 228). Peor en los 3 que PrecPack certifica (500_523, 500_140, 750_145) |

En los cuatro pares de S donde gana CP-SAT, **la UB final de PrecPack es la misma del punto de reparación**: su búsqueda exacta no mejora la solución en 75 s.

### 3.3 CP-SAT reforzado para el régimen M (`sonda_v2.py`)

Mismos 31 pares, 30 s y 8 workers, agregando al modelo restricciones redundantes válidas en M: `AllDifferent` sobre los ítems > C/2, "a lo más 2 por posición" para los > C/3 y "a lo más 3" para los > C/4, y max(LB, L2) como cota inferior del objetivo.

| Medida (22 pares de M) | Resultado |
|---|---|
| Encuentra solución | 1 de 22, igual que sin refuerzo |
| LB frente al modelo sin refuerzo | igual en 20, menor en 2 (−1 y −10) |
| LB frente a PrecPack 75 s | mayor en 6, menor en 10 |
| En S (9 pares) | prácticamente idéntico al modelo sin refuerzo |

**Lectura:** las restricciones redundantes no le dan a CP-SAT lo que le falta en M, que es un mecanismo para *construir* soluciones. Resultado negativo para la idea P3 (ver 4).

**Dato lateral importante:** la cota L2, que se calcula en milisegundos, queda **a 1 posición o menos de la LB que PrecPack alcanza tras 75 s en 16 de los 22 pares de M** (y la iguala o supera en 6). En la mediana, PrecPack sube la LB 10 posiciones desde el punto de reparación y L2 ya da 5 de ellas sin búsqueda. En los otros 6 pares PrecPack sube 5 a 16 posiciones más que L2: ahí las precedencias sí pesan, y es donde una cota por ventanas (P1) tendría que aportar.

## 4. Propuestas

Ordenadas por alcance esperado sobre costo. Cada una lleva una prueba de "seguir o parar" barata, a congelar antes de correr como en los experimentos anteriores.

### P1. Emparejar y secuenciar: un método para el régimen de ítems medianos (alcance: 1.050 pares, 33 %)

**Idea.** Con pesos alrededor de C/2, salvo unos 30–45 ítems chicos (≤ C/3), cada posición contiene **un ítem o un par**. El problema se parece mucho más a *P2 | prec, p = 1 | Cmax* con incompatibilidades (dos máquinas, tareas unitarias) que a un empaquetado. Para dos máquinas y precedencias simples, Fujii, Kasami y Ninomiya (1969) resuelven el problema con un **emparejamiento máximo** en el grafo de incomparabilidad, y Coffman y Graham (1972) con una lista de prioridades. Ninguna de esas herramientas aparece en PrecPack ni en la literatura de BPP-GP que conocemos.

**Componentes.**
1. **Cotas (lado dual), en el punto de reparación o antes:**
   - el máximo de L2 y del emparejamiento con conflictos (ya probado: 1–2 s en 500 ítems);
   - una **cota de emparejamiento por ventanas**: para un horizonte K, cada ítem tiene una ventana [cabeza, K − cola]; si en algún intervalo [a, b] los ítems obligados a caer en él necesitan, por emparejamiento, más de b − a + 1 posiciones, K es infactible. Es el análogo de la *window-DFF* de PrecPack, pero con emparejamiento en lugar de funciones duales, y se usa de forma destructiva (subir K hasta que pase).
2. **Heurística (lado primal):** elegir los pares con un emparejamiento de peso máximo que **respete el orden** (que el grafo contraído siga siendo acíclico y no fuerce posiciones vacías), y luego secuenciar los pares como tareas unitarias en una máquina con desfases, con una lista tipo Coffman–Graham. Después, mejora local sobre los pares (intercambiar compañeros, cadenas alternantes del emparejamiento) o un LNS de CP-SAT sobre ventanas de posiciones contiguas, que en este régimen sí debería tener solución porque el problema es casi unidimensional.
3. **Integración:** las cotas y la solución entran a PrecPack por el mismo punto de reparación. El parche actual solo devuelve UB; habría que permitir también devolver una LB.

**Por qué debería funcionar.** Las sondas muestran que en M las dos cotas son débiles por motivos estructurales (L2 ya sube la LB, y PrecPack sube luego otras 10–20 posiciones con su búsqueda) y que los métodos genéricos (BBR por enumeración de subconjuntos, CP-SAT con *cumulative*) no explotan que las posiciones tienen a lo más dos ítems grandes.

**Riesgo principal.** Que ni la cota ni la heurística basten para *certificar*: con brechas finales de 6 a 48 en PrecPack, puede que lo alcanzable sea reducir la brecha y no cerrarla. Por eso la métrica de M debería ser la **brecha final** (o el número de pares con brecha ≤ 1), además de los certificados.

**Prueba de seguir o parar (~1 día).**
- Cotas: calcular L2, emparejamiento y emparejamiento por ventanas en los 1.050 pares (minutos). Seguir si la cota por ventanas supera a L2 en al menos un tercio de los pares.
- Heurística: en los 22 pares de M de `Medicion/diseno`, comparar la UB de emparejar y secuenciar (≤ 5 s, 1 hilo) con la UB de PrecPack a 75 s. Seguir si la iguala o mejora en al menos la mitad.

#### Resultado de la prueba de seguir o parar (21-12-2026)

Exploratoria, sin protocolo congelado. Scripts: `cota_ventanas.py`, `cota_match.py`, `emparejar_secuenciar.py` e `integrada_p1.py`.

**Cotas.**

| Cota | Pares | Supera a max(LB del punto de reparación, L2) | Ganancia | Tiempo |
|---|---:|---:|---|---|
| Ventanas con DFF (f₀^λ y Fekete–Schepers, destructiva) | 1.050 (M, brecha ≥ 4) | 121 (12 %) | mediana 0, máx. +6 | 0,1 s |
| Emparejamiento con conflictos de precedencia | 315 (M de 500 ítems, brecha ≥ 4) | **252 (80 %)**, también sobre la de ventanas | mediana +2, máx. +18 | 1–2 s |

- La cota por ventanas con DFF **no pasa** el criterio (un tercio). La de emparejamiento **sí**, y por mucho.
- La de emparejamiento es válida en todo lo verificable: nunca supera la UB del punto de reparación (315 pares), ni las soluciones de la heurística o de PrecPack a 75 s. Las precedencias aportan: la versión sin conflictos da en la mediana 1 posición menos.
- En 3 de los 8 pares de 500 ítems de la prueba integrada, la cota de emparejamiento (1–2 s) **supera la LB que PrecPack alcanza en 75 s** (500_490 0–1: 280 frente a 278; 0–3: 283 frente a 281; 500_328 0–1 y 0–3: 253 frente a 251).
- Validación de la de ventanas: en los 1.220 pares de S con brecha 0 nunca supera el óptimo.
- Falta llevar la de emparejamiento a 750 y 1.000 ítems (con networkx es lenta; un emparejamiento en C++ o el *blossom* de LEMON lo resuelve).

**Heurística, fuera de PrecPack** (22 pares de M de `Medicion/diseno`, 2 s, Python, 1 hilo):
- **Mejora la UB de PrecPack a 75 s en 16 de 22 pares** y empeora en 6. Ejemplos: 1000_101 0–1, 521 frente a 542; 1000_192 0–3, 515 frente a 530; 750_196 0–1, 393 frente a 403 (con LB 391).
- Los 6 en que pierde (500_490, 750_419 y 1000_479, ambas familias) son justo aquellos donde las precedencias pesan: PrecPack sube la LB de 5 a 16 posiciones por encima de L2.
- La brecha mediana frente a la mejor LB conocida baja de 12 (PrecPack 75 s) a 8,5. Agregar 3 s de la reparación iterativa actual no cambia ninguna UB.
- **Pasa el criterio** (al menos la mitad).

**Heurística integrada en PrecPack** (punto de reparación, 2 s de heurística dentro de los 75 s, 4 procesos, 22 pares × 2 brazos):

| Medida | Original | Con la heurística |
|---|---:|---:|
| Certificados | 0 | 0 |
| UB final mejor / igual / peor | — | 16 / 5 / 1 |
| LB final distinta del original | — | 0 de 22 |
| Brecha final, mediana | 12 | **7,5** |

- PrecPack **no mejora la solución que recibe** y su LB no cambia: toda la ganancia viene de la heurística.
- El único caso peor es 1000_479 0–3 (576 frente a 575): la heurística dio 584 y la búsqueda de PrecPack, que desde la suya llegaba a 575, ya no bajó de ahí.
- Juntando la cota de emparejamiento con la UB de la heurística, en los 8 pares de 500 ítems la brecha queda entre 2 y 7 (PrecPack a 75 s: 6 a 15).

**Lectura.** Las dos piezas de P1 funcionan por separado y en minutos o segundos hacen lo que PrecPack no logra en 75 s. **Todavía no certifican**: la brecha restante (2–7 en 500 ítems) es demasiado grande para la reparación y para la búsqueda exacta de PrecPack. Para certificar en M falta subir la cota hasta la solución o la solución hasta la cota en los últimos pasos. Siguientes pasos razonables:
1. **Mejor heurística en los pares con precedencias fuertes:** usar el emparejamiento (que ya los ve, p. ej. 500_490) para guiar la construcción, con una mejora local sobre los pares (cadenas alternantes, intercambio de compañeros).
2. **Cota de emparejamiento por ventanas:** la versión destructiva con emparejamiento en lugar de DFF, que es la que sí pesa. Es más cara, pero se puede limitar a las ventanas que cruzan cadenas largas.
3. **Devolver la LB por el punto de reparación:** el parche solo acepta una UB. Con la LB de emparejamiento, la búsqueda de PrecPack podría podar más.
4. **Métrica de M:** brecha final o pares con brecha ≤ 1, además de certificados. Con certificados solamente, M daría 0 a 0 en ambos brazos.

**Continuación (22-12):** cota por emparejamiento fraccionario en los 1.090 pares y búsqueda en haz en C++; ver `emparejamiento/informe.md` (experimento 27).

### P2. Cartera PrecPack + CP-SAT global para el régimen de ítems pequeños con brecha ≥ 4 (alcance: 453 pares, 14 %)

**Idea.** Cuando la brecha en el punto de reparación es ≥ 4 en S, dar a CP-SAT (modelo *cumulative*, con la solución de PrecPack como pista y la LB como cota del objetivo) un presupuesto acotado, y devolver a PrecPack la mejor solución y, si CP-SAT sube la LB, la cota. Es la generalización natural de la línea "proximidad" (experimento 19), que ya había dado 3 rescates en brecha 2–3, y del *stage 2* del diagnóstico de brecha ≥ 4.

**Evidencia.** Sonda 3.2: en S, CP-SAT gana justo donde PrecPack se estanca (la UB de PrecPack no se mueve en 75 s) y pierde donde PrecPack certifica. Ese patrón es el que hace útil una cartera.

**Cuestión de diseño.** El presupuesto. PrecPack es de un hilo; con 8 workers la comparación no es justa. Dos opciones honestas: (a) CP-SAT con 1 worker y una fracción fija del tiempo, o (b) declarar el método como paralelo y comparar con PrecPack que también tenga 8 hilos de presupuesto total (p. ej. 8 réplicas con semillas distintas).

**Prueba de seguir o parar (~2 h).** En los 9 pares de S de la sonda más una muestra nueva de ~40 pares de S con brecha ≥ 4: CP-SAT con 1 worker y 15 s desde la pista de PrecPack, y luego PrecPack con el tiempo que quede. Seguir si hay al menos 5 casos decisivos a favor y ninguno en contra.

### P3. CP-SAT reforzado para M: descartada por la sonda

Era la variante más barata: agregar al modelo *cumulative* restricciones redundantes propias de M. La sonda 3.3 muestra que no cambia nada (1 de 22 con solución, LB igual o peor). Si se usa CP-SAT en M, tiene que ser **partiendo de una solución** que construya P1 (como LNS), no como solucionador desde cero.

### P4. Más largo plazo: una relajación con posiciones para n grande

La cota por generación de columnas de PrecPack ignora las posiciones y solo corre con ≤ 100 ítems. Una relajación que las incluya (por ejemplo, flujo en arcos por capacidad con capas por posición, o un modelo de patrones de dos ítems en M, donde los patrones son O(n²) y se pueden enumerar) podría cerrar la brecha dual en M y S. Es la línea "B2" del diagnóstico de brecha ≥ 4 y la más costosa; conviene esperar a P1 y al diagnóstico.

## 5. Qué no se recomienda

- **Estirar la reparación actual** a brecha ≥ 4: los experimentos 16 y 17 ya mostraron que más presupuesto no la lleva a la LB.
- **CP-SAT desde cero en M, con o sin restricciones redundantes:** las sondas 3.2 y 3.3 muestran que ni siquiera encuentra soluciones.
- **Tratar 0–1 y 0–3 por separado en M:** en ese régimen ambas familias se comportan igual (525 y 525 pares con brecha ≥ 4); la diferencia de familias del análisis A4 es propia de S.

## 6. Orden sugerido

| Paso | Qué | Costo | Depende de |
|---|---|---|---|
| 1 | Correr el diagnóstico de brecha ≥ 4 ya congelado (fase C), informando por régimen M/S además de por familia | ~3 h | — |
| 2 | ~~P1, prueba de cotas~~ Hecha: emparejamiento sí, ventanas con DFF no | — | — |
| 3 | ~~P1, prueba de la heurística~~ Hecha: pasa, reduce la brecha pero no certifica | — | — |
| 3b | P1: heurística guiada por emparejamiento, cota de emparejamiento por ventanas y devolver la LB por el punto de reparación | 1–2 días | 3 |
| 4 | P2, prueba de cartera en S | ~2 h | — |
| 5 | Si 3 o 4 siguen: protocolo congelado con pares nuevos, como en los experimentos 9–10 | — | 3, 4 |

El diagnóstico de la fase C ya separa las brechas por familia y banda; agregar el régimen como estrato no cambia el protocolo congelado (es un análisis adicional), pero hay que declararlo como posterior.

## 7. Reproducir las sondas

Desde `Propuestas nuevas/sondas/`, con OR-Tools 9.15 y networkx 3.6 (en `<TRABAJO>/pydeps`). Las rutas de datos están en `comun.py`.

```powershell
python cota_l2.py            # L2 frente a la LB del punto de reparación, 3.150 pares (~1 min)
python cota_jackson.py       # ítems > C/2 y cota de una máquina (~1 min)
python cota_match.py 8       # emparejamiento con conflictos en 8 pares de M de 500 ítems
python sonda_cpsat.py 30 8   # CP-SAT cumulative, 31 pares, 30 s y 8 workers (~16 min)
python sonda_v2.py 30 8      # CP-SAT reforzado, mismos pares (~16 min)
python cota_ventanas.py      # P1: cota por ventanas con DFF, 1.090 pares de M (~3 min); --validar para S con brecha 0
python cota_match.py 1000    # P1: emparejamiento con conflictos, todos los pares de M de 500 ítems (~10 min)
python emparejar_secuenciar.py 2 3   # P1: heurística 2 s (+ 3 s de reparación iterativa), 22 pares
python integrada_p1.py 2 --cores 0 2 4 6   # P1 integrada en PrecPack, 44 corridas de 75 s (~15 min)
```

Las salidas (`*.csv`, `*.jsonl`) están junto a los scripts.
