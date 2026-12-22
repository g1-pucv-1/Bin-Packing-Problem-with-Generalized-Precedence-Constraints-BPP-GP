# Diagnóstico de brecha ≥ 4: análisis complementario (posterior)

## 1. Pares certificados: posición del óptimo en la brecha inicial

Posición = (óptimo − LB0) / (UB0 − LB0): 0 si el óptimo es la LB inicial, 1 si es la UB inicial.

| Familia | Banda | Instancia | LB0..UB0 | Óptimo | Posición | Óptimo − cota de capacidad | Tiempo (s) | Quién certifica |
|---|---|---|---|---:|---:|---:|---:|---|
| 0–1 | 10-29 | instance_n=1000_503 | 224..234 | 226 | 0,20 | 2 | 49 | PrecPack |
| 0–1 | 10-29 | instance_n=750_508 | 167..177 | 169 | 0,20 | 2 | 9 | PrecPack |
| 0–1 | 30+ | instance_n=500_485 | 266..302 | 288 | 0,61 | 33 | 106 | PrecPack |
| 0–1 | 4-9 | instance_n=1000_502 | 224..233 | 224 | 0,00 | 0 | 73 | PrecPack |
| 0–1 | 4-9 | instance_n=500_457 | 74..83 | 79 | 0,56 | 12 | 3 | PrecPack |
| 0–1 | 4-9 | instance_n=500_472 | 75..83 | 81 | 0,75 | 12 | 3 | PrecPack |
| 0–1 | 4-9 | instance_n=500_473 | 77..84 | 81 | 0,57 | 9 | 3 | PrecPack |
| 0–1 | 4-9 | instance_n=500_513 | 115..124 | 118 | 0,33 | 3 | 4 | PrecPack |
| 0–1 | 4-9 | instance_n=500_521 | 108..117 | 110 | 0,22 | 2 | 11 | PrecPack |
| 0–1 | 4-9 | instance_n=750_501 | 170..179 | 171 | 0,11 | 1 | 10 | PrecPack |
| 0–3 | 4-9 | instance_n=1000_276 | 217..226 | 217 | 0,00 | 0 | 160 | PrecPack |
| 0–3 | 4-9 | instance_n=1000_389 | 149..156 | 151 | 0,29 | 15 | 33 | PrecPack |
| 0–3 | 4-9 | instance_n=1000_392 | 151..159 | 151 | 0,00 | 15 | 81 | PrecPack |
| 0–3 | 4-9 | instance_n=1000_517 | 344..352 | 345 | 0,12 | 124 | 3 | PrecPack |
| 0–3 | 4-9 | instance_n=500_127 | 112..119 | 113 | 0,14 | 1 | 10 | PrecPack |
| 0–3 | 4-9 | instance_n=750_229 | 110..118 | 110 | 0,00 | 3 | 380 | CP-SAT (etapa 2) |
| 0–3 | 4-9 | instance_n=750_84 | 121..128 | 121 | 0,00 | 19 | 5 | PrecPack |

- 0–1: 10 certificados; posición mediana del óptimo 0,28; óptimo = LB0 en 1; óptimo = cota de capacidad en 1.

- 0–3: 7 certificados; posición mediana del óptimo 0,00; óptimo = LB0 en 4; óptimo = cota de capacidad en 1.

## 2. Pares abiertos

| Familia | Banda | Pares | Estado (MEM/TIEMPO) | Término mediano (s) | ΔLB mediana | ΔUB mediana | Brecha final mediana | Brecha final / inicial | CP-SAT mejora |
|---|---|---:|---|---:|---:|---:|---:|---:|---:|
| 0–1 | 10-29 | 5 | 5/0 | 403 | 8 | 13 | 7 | 0,24 | 0 |
| 0–1 | 30+ | 6 | 2/4 | 600 | 7 | 15 | 15 | 0,41 | 2 |
| 0–3 | 10-29 | 7 | 7/0 | 150 | 2 | 8 | 7 | 0,38 | 1 |
| 0–3 | 30+ | 7 | 7/0 | 425 | 13 | 18 | 20 | 0,38 | 0 |

CP-SAT global (8 workers, 60 s) mejora la UB de PrecPack en 3 de 25 pares abiertos: instance_n=750_326 0–1 403→402, instance_n=750_401 0–1 400→399, instance_n=1000_381 0–3 157→156.

## 3. Cota inicial y cota de capacidad

| Familia | Banda | Pares | LB0 = capacidad | LB1 − capacidad, mediana | Holgura en LB0, mediana |
|---|---|---:|---:|---:|---:|
| 0–1 | 4-9 | 7 | 4 | 3 | 0,89 |
| 0–1 | 10-29 | 7 | 2 | 5 | 1,54 |
| 0–1 | 30+ | 7 | 2 | 10 | 2,18 |
| 0–3 | 4-9 | 7 | 2 | 15 | 13,78 |
| 0–3 | 10-29 | 7 | 4 | 4 | 0,84 |
| 0–3 | 30+ | 7 | 1 | 15 | 2,05 |

## 4. Régimen de ítems grandes (cribado completo, 3.150 pares)

| Familia | Brecha en el punto de reparación | Pares | Ítems > C/2, mediana | Ítems por posición en LB0, mediana | LB0 − nº de ítems > C/2, mediana |
|---|---|---:|---:|---:|---:|
| 0–1 | 0 | 811 | 0,00 | 7,0 | 104 |
| 0–1 | 1–3 | 96 | 0,07 | 4,5 | 107 |
| 0–1 | 4–9 | 43 | 0,06 | 4,6 | 78 |
| 0–1 | ≥10 | 625 | 0,49 | 2,0 | 7 |
| 0–3 | 0 | 448 | 0,00 | 4,5 | 132 |
| 0–3 | 1–3 | 292 | 0,00 | 5,5 | 107 |
| 0–3 | 4–9 | 236 | 0,07 | 4,6 | 117 |
| 0–3 | ≥10 | 599 | 0,49 | 2,0 | 7 |

## 5. Lectura

1. **La lectura prefijada da MIXTO en las dos familias.** La LB cierra una mediana de 0,24 de la brecha en 0–1 y de 0,17 en 0–3: más que el umbral de "falta la solución" (≤ 0,10) y menos que el de "cota débil" (≥ 0,25). La UB cierra más que la LB en 15 de 21 y 18 de 21 pares. Ninguna línea sola, B1 o B2, explica la brecha ≥ 4.
2. **El resultado es mixto porque la brecha ≥ 4 mezcla dos regímenes de instancias distintos**, que el análisis complementario separa por la estructura de la instancia, no por la brecha:
   - **Régimen habitual** (4,5 a 7 ítems por posición; casi toda la brecha 4–9): 16 de los 17 pares de la muestra certifican, 13 de ellos en menos de 75 s. En 0–3 el óptimo suele ser la LB inicial (posición mediana 0; 4 de 7), así que falta la solución, como en brecha 1–3. En 0–1 el óptimo queda dentro de la brecha (posición mediana 0,28), porque PrecPack sube la LB enseguida. 750_229 (0–3) muestra un fallo primal de PrecPack: queda en 110..118 hasta agotar la memoria a los 380 s, y CP-SAT global encuentra 110 en 1 s.
   - **Régimen de ítems grandes** (la mitad de los ítems pesa más que C/2, 2 ítems por posición y una LB inicial casi igual al número de ítems grandes, + 7 de mediana): solo 1 de los 25 pares de la muestra certifica y 20 agotan los 4 GiB. Las dos cotas se mueven mucho (la LB sube 2–13 y la UB baja 8–18), pero la brecha final sigue en 7–20 posiciones, entre el 24 % y el 41 % de la inicial. Ni la reparación ni CP-SAT global sirven aquí: CP-SAT mejora la UB en solo 2 de estos pares, en una posición.
3. **Tamaño de cada régimen en la población.** El de ítems grandes reúne 1.224 de los 3.150 pares (el 39 %) y casi toda la brecha ≥ 10. Es la parte más grande del problema que hoy no se certifica, y tiene una estructura propia: cada ítem grande ocupa su posición y el problema se parece a asignar los ítems chicos a esas posiciones, respetando capacidad y separaciones.

**Consecuencias para las líneas B:**
- en el régimen habitual con brecha 4–9, PrecPack ya certifica casi todo en segundos, así que el margen es pequeño;
- en el régimen de ítems grandes hacen falta las dos cotas a la vez. Se justifica explorar una formulación que aproveche la estructura de un ítem grande por posición (asignación o emparejamiento con separaciones), tanto para la cota como para la solución, en vez de una mejora genérica de un solo lado.

**Limitaciones:**
- con 4 GiB, 22 de 42 corridas terminaron por memoria, así que el cierre por la LB es un mínimo;
- con una muestra de 7 pares por estrato y una separación por régimen hecha después de correr, estas conclusiones son indicios para elegir dirección, no resultados confirmados.
