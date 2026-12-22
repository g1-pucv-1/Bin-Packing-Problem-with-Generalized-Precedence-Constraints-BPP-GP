# Plan de respuesta a la revisión de la guía de seguimiento

**Fecha:** 21-12-2026 · **Revisión:** sobre la guía de seguimiento _3 · **Estado:** fase A aplicada el 21-12 (guía de seguimiento _4, borrador _14, guía de factibilidad _11 y README), incluido el punto A10: la revista objetivo es INFORMS Journal on Computing (decidido el 21-12). FFSS-LS-LNS y la referencia de Kramer et al. en SBPO 2015 no se pudieron verificar y se retiraron; el antecedente de 2015 es Ciscal-Terry et al. (INCOM 2015). Fase B corrida el 21-12 (experimentos 23–25, `Fase B seguimiento/informe_fase_b.md`): B1 y B2 confirman, B3 sin casos decisivos (potencia insuficiente); documentos en guía de seguimiento _5, borrador _15 y guía de factibilidad _12. Fase C pendiente de autorización.

El diagnóstico de brecha ≥ 4 (`Diagnostico brecha 4+/`, congelado y pendiente de lanzar) se corre **después** de las fases A y B.

## Lo que ya se pudo verificar

Se buscó en el preprint de PrecPack, en `Fuentes/`, lo que el revisor no pudo leer en arXiv.

| Punto | Qué dice la fuente | Consecuencia |
|---|---|---|
| Umbral de Gurobi | Sección 2.4: el procedimiento de generación de columnas «is invoked only when \|I\| ≤ 100». En el código es `kMaximumPositionFreeRootItems = 100`, en `root_column_generation.hpp`. | Se cita la frase del artículo y la línea del código, no solo la prueba en 20 pares. |
| 75 s en la tabla 5 | Sección 4.3.3: «CPLEX and BM-ILS use a 300-second limit, BCP22 uses 3600 seconds, and PrecPack uses 75 seconds». | Confirmado para BPP-GP en todos los tamaños. Los 1.000 s del repositorio corresponden a las tablas de SALBP-I. Se cita la frase. |
| BCP22 | Sección 4.3.3: en BPP-GP, sus resultados están disponibles «for weights in {0, 1} and n ∈ {20, 50, 100}». | Hay que precisar que eso describe la comparación de la tabla 5, no el alcance del artículo de BCP22, que trata otras instancias de *time lags*. |
| INCOM 2015 | Ciscal-Terry, Dell’Amico e Iori, INCOM 2015, se publicó en IFAC-PapersOnLine 48(3), 2027–2029. La guía de factibilidad y el borrador ya lo citan, pero la guía de seguimiento no. | Se agrega a la guía de seguimiento y se verifica su contenido (cotas y búsqueda local iterada). |
| FFSS-LS-LNS | No se encontró en ninguna fuente disponible. | Se busca en las actas de SBPO 2015; si no aparece, se quita de todos los documentos. |
| Familia 0–1 | El experimento 22 (21-12) descartó los vecindarios por capacidad: suman como mucho 2 de 38 pares. | La exploración de 0–1 ya está cerrada como trabajo futuro. |

## Fase A. Correcciones de texto, sin corridas (~3 h)

Se aplican a la guía de seguimiento (_4) y, donde corresponda, al borrador (_14), a la guía de factibilidad (_11) y al README.

1. **Titular sobre el análisis registrado (1.1, 6.3).**
   - Primero va el efecto global confirmatorio: brecha 1, 120 frente a 84 y ΔRMST −20,0 s; brecha 2–3, 75 frente a 57 y −13,6 s.
   - Después, la diferencia entre familias, presentada como heterogeneidad exploratoria explicada por A4.
   - Se quitan el «68 %» y la cifra de 0–3 como titular.
2. **Cifras frente a cada control por separado y número real de controles.**
   - Con brecha 1 hay tres controles: inicialización ampliada, aleatoria y modelo completo. Con brecha 2–3 también tres: un paso, aleatoria iterativa y modelo completo.
   - Se aclara que Holm se aplica sobre cuatro comparaciones porque incluye al original.
   - Se dan las diferencias frente al control más fuerte. En 0–3: brecha 1, 14 pares y ≈ 12,1 s; brecha 2–3, 14 pares y ≈ 10,4 s.
3. **Una sola formulación para la familia 0–1**, coherente con la métrica principal: «en 0–1 el RMST baja 7,5 s [−13,3; −2,7], pero el número de certificados no cambia de forma significativa». Se aplica en 1.1, 3.3, 6.2 y 6.3, y se aclara que los intervalos bootstrap no están corregidos por multiplicidad.
4. **Quitar «determinista» (5.1).** En su lugar se dice que al repetir el método ningún par cambió de certificado y que la brecha del cribado se reproduce en 70 de 72 pares.
5. **Reformular el control del modelo completo (8.2).**
   - La conclusión válida es: «con el mismo presupuesto, el vecindario pequeño es lo que hace viable a CP-SAT». No vale decir que el modelo completo no sirve.
   - El control que aísla el guiado es la aleatoria (14–0 en ambas brechas).
   - La afirmación más fuerte queda pendiente de B2.
6. **Agregar a la 8.10 el riesgo del subgrupo definido a posteriori**, y que A4 también es exploratorio.
7. **Describir el guiado** (pregunta abierta crítica), en 2.1 o en una nota. Los textos de la guía de factibilidad _10 y del borrador _13 sirven de base. Hay que cubrir:
   - qué posiciones se eliminan y en qué orden;
   - qué ítems se liberan (los de la posición, los extremos de los arcos tensos y los vecinos);
   - las rondas de 24, 48 y 80 ítems y el presupuesto de 0,75 s;
   - las diferencias con RINS, local branching, el LNS interno de CP-SAT y la prueba de una posición menos de PrecPack.
8. **Congelar el alcance.** La familia 0–1 (con A4 y el experimento 22) y la proximidad pasan a trabajo futuro. En 8.6 y 7.4 se corrige «no quedan pares nuevos»: los pares de 250 ítems nunca se cribaron (ver B3).
9. **Menores.**
   - Nota de la tabla 6.A con la cifra de la iterativa en brecha 1 (121 / 21,30 s).
   - Fecha de la 4.2.
   - Citas textuales de Gurobi y de los 75 s.
   - BCP22 precisado, INCOM 2015 agregado y FFSS-LS-LNS verificado o quitado.
10. **Revista objetivo** (la elige el usuario, ver «Decisiones»). Se menciona en la guía.

## Fase B. Robustez barata, con protocolo congelado antes de correr (~4 h de cómputo)

| Paso | Qué | Pares | Costo |
|---|---|---|---|
| **B1** | Modelo completo con más presupuesto: CP-SAT sobre el modelo completo, 1 worker, 5 s y 20 s, fuera de PrecPack, desde el incumbente del punto de reparación (con `capturar_incumbentes.py` de `Familia 0-1`). ¿Llega a la LB donde el método sí llegó? | 33 de 0–3: los 15 decisivos frente al modelo completo con brecha 1, los 17 con brecha 2–3 y la pérdida 500_237 | ~15 min |
| **B2** | Dos semillas más de CP-SAT (2 y 3) para el método integrado, a 75 s. | 248 pares, 496 corridas, 4 procesos | ~2,6 h |
| **B3** | Réplica fuera de la muestra en 250 ítems, familia 0–3. Primero se criba la brecha de los 525 pares; después, con brecha 1–3, se comparan el original, el método y la aleatoria a 75 s. Hipótesis y análisis prefijados: global y prueba del signo con Holm. | Según el cribado; se esperan unas decenas | Cribado ~5 min; evaluación ≤ 1 h |

- **B3 es el paso que más pesa contra la crítica del subgrupo**, porque confirma 0–3 en datos donde no se descubrió.
- Se preregistra que vale lo que dé, también si no hay efecto: en 250 ítems PrecPack certifica más, así que puede haber pocos pares.

La prueba a 300 s con 24 GiB pasa a ser opcional y va al material suplementario con 12 GiB, si no se consigue un equipo.

## Fase C. Diagnóstico de brecha ≥ 4 (después de A y B)

- Se lanza como está congelado: 42 pares, ~3,1 h, con 3 × 4 GiB. Se puede correr de noche, después de B2.
- Su resultado alimenta solo el **trabajo futuro** (líneas B1 o B2 del protocolo) y no se suma a la contribución, para no ampliar el alcance.
- Hay que declarar que, con 4 GiB, algunas corridas terminarán por memoria antes de 600 s.

## Orden y tiempos

| Día | Qué |
|---|---|
| 1 | Fase A completa, B1 y el cribado de B3 (con protocolos congelados) |
| 1, de noche | B2 y luego la fase C, en serie (~6 h sin supervisión) |
| 2 | Evaluación de B3, análisis de B1–B3, nuevas versiones de los documentos (guía _4, borrador _14, factibilidad _11, README) y registro de los experimentos 23–26 |

## Decisiones del usuario

1. ~~**Revista objetivo.**~~ Decidido: INFORMS Journal on Computing.
2. **Si se hace B3.** Se recomienda.
3. **Si se lanza la fase C ahora o se deja directamente como trabajo futuro.** Ya está congelada y no bloquea nada.
