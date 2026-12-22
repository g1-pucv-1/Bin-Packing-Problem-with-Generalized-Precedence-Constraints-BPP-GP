# Protocolo de la fase B: robustez barata (respuesta a la revisión de seguimiento)

**Estado:** CONGELADO el 21-12-2026, **pendiente de lanzar**. Las corridas completas requieren la confirmación del usuario, porque duran más de 15 min. Scripts escritos, prueba de humo sin fallas (`prueba_humo/`) y huellas en `huellas.txt`. No se ajusta nada después de ver resultados.

Responde a la fase B de `Plan de respuesta a la revisión de seguimiento.md`. El método es la **reparación iterativa guiada** (`Brecha 2-3/reparacion_iterativa.py`), sin cambios.

## B1. CP-SAT sobre el modelo completo con más presupuesto

**Pregunta.** En la fase 2, el control "modelo completo" (CP-SAT con todos los ítems libres, horizonte = LB, 1 worker, 0,75 s) perdió 18–0 y 17–1. ¿Pierde por falta de presupuesto o porque, sin un vecindario guiado, CP-SAT no encuentra la solución?

**Pares** (`seleccionar_b1.py` → `lista_b1.csv`, sin sorteo). Los 36 pares decisivos entre el método y el modelo completo en la fase 2:

| Grupo | Pares |
|---|---:|
| El método certificó y el global no, familia 0–3 (**principal**) | 32 (15 con brecha 1 y 17 con brecha 2–3) |
| El método certificó y el global no, familia 0–1 | 3 |
| El global certificó y el método no (500_237) | 1 |

**Procedimiento** (`b1_global.py`, fuera de PrecPack):
1. Captura el incumbente de PrecPack en el punto de reparación, con el mismo procedimiento de `Familia 0-1/capturar_incumbentes.py` (75 s, 24 GiB, se detiene en la línea REPAIR). Se registra si la LB y la UB coinciden con las de la fase 2.
2. Corre `reparar_global` (`Fase 2/reparacion_fase2.py`) sin cambios, con un presupuesto de **20 s**: horizonte = LB, pista = incumbente, 1 worker, random_seed 1.
3. El modelo es de factibilidad: CP-SAT se detiene en la primera solución, que tiene LB posiciones y certifica. Los cortes a **0,75, 5 y 20 s** se leen en una sola corrida, del tiempo hasta esa solución, incluida la construcción del modelo.

**Lectura prefijada** (grupo principal, 32 pares, a 20 s):
- **≤ 1/3 llega a la LB:** el modelo completo no alcanza al método ni con 27 veces su presupuesto. El vecindario guiado no es solo una cuestión de presupuesto.
- **≥ 2/3 llega a la LB:** con más presupuesto el modelo completo alcanza al método. La ventaja del guiado es de eficiencia, porque llega en ≤ 0,75 s, y así se formula.
- **Entre ambos:** mixta, se informa la fracción.

Se informa además el corte a 0,75 s, como comprobación de la fase 2, y el par 500_237.

**Costo:** 36 pares × (unos 3,5 s de captura + hasta 20 s) / 4 procesos ≈ **5 min** (≤ 15 min en el peor caso).

## B2. Semillas de CP-SAT

**Pregunta.** ¿Se mantiene el resultado si cambia la semilla de CP-SAT en el subproblema de reparación? Hoy está fija en 1 (`piloto_otto.repair`).

**Pares:** los 248 de las evaluaciones (151 con brecha 1 y 97 con brecha 2–3), los mismos de la fase 2.

**Procedimiento** (`ejecutar_b2.py`): el runner de la fase 2 (`ejecutar_fase2.py`) sin cambios, solo con el brazo `iterativa`:
- mismo binario `buildplain`, 75 s, 24 GiB y 4 procesos en los núcleos 0, 2, 4 y 6;
- la semilla de CP-SAT se reemplaza al resolver por la de la variable `SEMILLA_CPSAT`. Se comprobó que llega a CP-SAT, también en los procesos hijos;
- **semillas 2 y 3**. La semilla 1 es la corrida de la fase 2 y no se repite.
- 4 corridas: semilla 2 y 3 × brecha 1 y brecha 2–3.

**Análisis** (`analizar_fase_b.py`). Para cada semilla y cada evaluación, el método frente a cada control por separado:
- controles con brecha 1: original, inicialización ampliada, reparación aleatoria y modelo completo; con brecha 2–3: original, reparación de un paso, iterativa aleatoria y modelo completo. Se reutilizan las corridas de las evaluaciones y de la fase 2;
- casos decisivos, prueba del signo con Holm sobre las 4 comparaciones y ΔRMST(75).

Se informan los certificados por semilla y los pares que cambian de certificado entre las semillas 1, 2 y 3.

**Lectura prefijada:**
- **robusta** si, con cada semilla nueva y en cada evaluación, el método supera a **cada** control con p Holm < 0,05;
- en otro caso, se informa qué comparación falla.

**Costo:** el brazo iterativo de la fase 2 tomó 0,90 h (brecha 1) + 0,71 h (brecha 2–3) en serie. Dos semillas ≈ 3,2 h en serie, es decir **50–60 min con 4 procesos**.

## B3. Réplica fuera de la muestra: 250 ítems, familia 0–3

**Pregunta.** El efecto se concentró en la familia 0–3, una separación hecha después de la evaluación. ¿Se replica en datos donde no se descubrió? Los pares de 250 ítems nunca se cribaron ni se usaron.

**Procedimiento** (`ejecutar_b3.py`):
1. **Cribado:** `Cribado brecha 1/cribar_brecha.py`, sin cambios, sobre los 525 pares n = 250, separation-03. Brecha UB − LB al terminar la inicialización.
2. **Selección:** todos los pares con brecha 1, 2 o 3, sin sorteo y sin conjunto de diseño, porque el método está congelado. El rango de cada par sale de barajar la lista con `random.Random(20261222)`. Ese rango fija el orden de los brazos (`20261211 + rango`) y la semilla de la iterativa aleatoria (`20261211 + rango`), como en la fase 2.
3. **Evaluación:** tres brazos a 75 s, 24 GiB, 4 procesos, binario `buildplain`:
   - **baseline**, PrecPack original sin punto de reparación, como en las evaluaciones;
   - **iterativa**, el método;
   - **aleatoria_iterativa**, el control más fuerte.

**Hipótesis y análisis (fijados antes de correr):**
- **H1:** el método supera al original.
- **H2:** el método supera a la iterativa aleatoria.
- Prueba del signo bilateral sobre los casos decisivos, α = 0,05, Holm sobre las 2 comparaciones, y ΔRMST(75) con bootstrap por instancia base.
- Análisis por intención de tratar: vale la brecha del cribado. Un par que falle se informa como falla.

**Lectura prefijada:**
- **Se replica** si H1 y H2 dan p Holm < 0,05 a favor del método.
- **Potencia insuficiente** si alguna comparación tiene menos de 6 casos decisivos, el mínimo para p < 0,05 con 6–0. Entonces se informa como descriptivo.
- **En otro caso, no se replica**, y se informa tal cual, también en el artículo.

**Riesgo conocido:** con 250 ítems, PrecPack certifica 392 de 525 pares 0–3 a 75 s (tabla 5). En la prueba de humo, 2 de 8 pares tenían brecha 2 y el original los certificó en ~1 s. Puede haber pocos casos decisivos. Se acepta: es el único conjunto nuevo sin generar instancias.

**Costo:**
- cribado: 525 pares × ≤ 3 s / 4 procesos ≈ **5–7 min**;
- evaluación: depende de cuántos pares tengan brecha 1–3. Si son unos 130, con 3 brazos el tope es de 130 × 3 × 75 s / 4 ≈ 2 h, pero con 250 ítems la mayoría termina en segundos; se esperan **20–40 min**.

## Prueba de humo (21-12-2026, `prueba_humo/`)

Sin fallas. No se reutiliza.

| Prueba | Configuración | Resultado |
|---|---|---|
| B1 | 2 pares, 3 s | Ambos incumbentes coinciden con la fase 2; el global no llega (UNKNOWN), igual que en la fase 2 |
| B2, semilla | — | El solucionador usa la semilla de `SEMILLA_CPSAT`, también en los procesos hijos (`prueba_humo/verificar_hijos.py`) |
| B2, corrida | semilla 2, brecha 2–3, 2 pares, 10 s | 500_4 y 500_9 certifican |
| B3 | cribado de 8 pares (2 con brecha 2), evaluación de los 2 con 10 s | Los tres brazos certifican ambos |
| Análisis | — | Se corrió sobre los CSV de humo; la fila de la semilla 1 reproduce las cifras de la fase 2 |

## Comandos (se lanzan solo con confirmación)

```
python -I b1_global.py --work corridas_b1 --results resultados_b1.csv --cores 0 2 4 6 > registro_b1.log 2>&1
python -I ejecutar_b3.py cribado --work corridas_b3_cribado --results cribado_b3.csv --cores 0 2 4 6 > registro_b3_cribado.log 2>&1
python -I ejecutar_b3.py seleccion --cribado cribado_b3.csv --lista lista_b3.csv
python -I ejecutar_b3.py evaluacion --lista lista_b3.csv --work corridas_b3 --results resultados_b3.csv --cores 0 2 4 6 > registro_b3.log 2>&1
python -I ejecutar_b2.py --semilla 2 --evaluacion brecha1  --work corridas_b2_s2_brecha1  --results resultados_b2_s2_brecha1.csv  --cores 0 2 4 6 > registro_b2_s2_brecha1.log 2>&1
python -I ejecutar_b2.py --semilla 2 --evaluacion brecha23 --work corridas_b2_s2_brecha23 --results resultados_b2_s2_brecha23.csv --cores 0 2 4 6 > registro_b2_s2_brecha23.log 2>&1
python -I ejecutar_b2.py --semilla 3 --evaluacion brecha1  --work corridas_b2_s3_brecha1  --results resultados_b2_s3_brecha1.csv  --cores 0 2 4 6 > registro_b2_s3_brecha1.log 2>&1
python -I ejecutar_b2.py --semilla 3 --evaluacion brecha23 --work corridas_b2_s3_brecha23 --results resultados_b2_s3_brecha23.csv --cores 0 2 4 6 > registro_b2_s3_brecha23.log 2>&1
python -I analizar_fase_b.py
```

- **Orden:** B1, luego B3 y luego B2, en serie, en un solo proceso coordinador. Total estimado: **1,5–2 h**.
- **Reanudable:** cada corrida guarda su `telemetry.json` o `b1.json`.
- Conviene no usar el equipo para tareas pesadas mientras corre.
