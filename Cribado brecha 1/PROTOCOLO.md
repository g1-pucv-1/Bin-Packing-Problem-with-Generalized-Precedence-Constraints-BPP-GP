# Protocolo del cribado de brecha 1

**Escrito el 14 de diciembre de 2026, antes de correr el cribado.** Reemplaza la selección de 120 pares de `Evaluacion reservada/`.

## Por qué se cambia el diseño

En el conjunto de diseño (60 pares), la reparación solo certificó casos cuya brecha UB − LB era de **1 posición al terminar la inicialización**. Esos casos son alrededor del 3 % del total. Con 120 pares tomados al azar se esperarían 3 o 4 casos decisivos, y la prueba del signo necesita al menos 6. El detalle está en `Medicion/diseno/hallazgos_diseno.md`.

La brecha al terminar la inicialización:

- **se conoce antes de reparar**;
- **es la misma en los cuatro brazos**, porque la inicialización es idéntica hasta ese punto;
- **es reproducible**: en los 72 pares con dos corridas independientes coincidió siempre.

Por eso es una característica del caso y no un resultado. Seleccionar por ella no revela cómo le va a ningún brazo. La pregunta confirmatoria queda así:

> Cuando la brecha al terminar la inicialización es de 1 posición, ¿la reparación guiada certifica el óptimo más y antes que el original, la inicialización ampliada y la reparación aleatoria?

## Medición

- **Universo:** las 1.575 bases Otto de 500, 750 y 1.000 ítems, cada una con sus dos familias. Son **3.150 pares**.
  - Se incluyen las bases ya usadas, que sirven de control: ver el último paso.
- **Configuración:** la misma de los brazos.
  - Binario `buildplain/precpack.exe` (PrecPack `e1c4291` con el parche de revisión).
  - Límite de 75 s, con lo que la inicialización dura hasta 3 s.
  - Memoria de 24.576 MiB, un hilo por corrida y 4 corridas simultáneas en los núcleos 0, 2, 4 y 6.
- **Procedimiento:** se activa el punto de reparación (`PRECPACK_PILOT_REPAIR_PIPE`).
  - Cuando PrecPack termina la inicialización, imprime la LB y la UB. En ese momento se registran y se **detiene el proceso**. No se repara ni se corre la búsqueda exacta.
  - Si PrecPack termina antes de ese punto, la inicialización ya certificó el óptimo y la brecha es 0.
- **Se registra:** `n`, `family`, `instance`, `lb_init`, `ub_init`, `gap_init` y el tiempo hasta ese punto.

## Selección, fijada de antemano

1. **Población:** los pares con `gap_init = 1`.
2. **Bases con resultados ya vistos:** son las 64 de los pilotos y la acción 2 y las 30 del conjunto de diseño. Sus pares de brecha 1 van **solo al conjunto de diseño**.
3. **Resto de bases con algún par de brecha 1:** se reparten **por instancia base** con la semilla `20261216`.
   - **Dos tercios a evaluación**, redondeando hacia arriba, y un tercio a diseño.
   - Los pares de brecha 1 de una misma base van siempre al mismo lado.
4. Las 60 bases del antiguo conjunto reservado entran en el paso 3 como cualquier otra. Nunca se corrieron.
5. **Si la evaluación queda con menos de 40 pares,** se informa y se decide con el equipo antes de seguir. No se cambian las reglas para agrandarla.

## Controles

- **Reproducibilidad:** los 72 pares ya corridos (acción 1 y diseño) deben dar en el cribado la misma LB y UB que registraron.
  - Si alguno difiere, el cribado se detiene y se informa.
- **Qué se mira:** en este paso solo se mira `gap_init`. No se corre ningún brazo sobre los pares de evaluación hasta congelar el protocolo de la evaluación.

### Resultado del control (14 de diciembre, antes del cribado completo)

Se cribaron los 72 pares ya corridos (`control_72_resultados.csv`): 43 s en 4 núcleos, sin fallas.

- **70 de 72 coinciden** con la LB y la UB registradas antes.
- **2 difieren en 1 posición de UB**, con la misma LB:

  | Par | Antes (LB/UB) | Cribado (LB/UB) |
  |---|---|---|
  | 750_145, familia 0–3 | 170/177 | 170/178 |
  | 1000_23, familia 0–3 | 136/138 | 136/137 |

- El caso 1000_23 **cruza el umbral**: antes tenía brecha 2 y en el cribado tiene brecha 1.

Conclusión: la inicialización tiene heurísticas con límite de tiempo y no es del todo determinista entre sesiones. Según la regla de este protocolo, el cribado completo queda **detenido** hasta decidir cómo tratar esta variación.

### Enmienda (14 de diciembre, decidida por el equipo antes del cribado completo)

**La población se define por la brecha medida en este cribado.**

- **Qué cuenta:** el `gap_init` del cribado completo es el que vale. Para los 72 pares de control se usa el valor de `control_72_resultados.csv`, que se reutiliza.
- **Intención de tratar:** en la evaluación se analizan **todos** los pares seleccionados, aunque su brecha al correr los brazos ya no sea 1. No se excluye ni se reemplaza ninguno.
- **Lectura del sesgo:** los cuatro brazos de un mismo par corren en la misma sesión con la misma inicialización. Por eso la variación no favorece a ninguno; solo diluye el efecto.
- **Qué se reporta:** cuántos pares seleccionados tuvieron una brecha distinta de 1 al correr los brazos, y el análisis principal tanto con ellos como sin ellos (este último, como análisis secundario).

## Resultado del cribado (14 de diciembre)

- **Cribado:** 3.150 pares, sin fallas, en unos 30 minutos.
  - Los 72 pares de control se reutilizaron con los valores de `control_72_resultados.csv`.
  - Datos en `cribado_completo.csv`.
- **Pares con brecha 1:** **243** (7,7 %).

  | Brecha inicial | Pares |
  |---|---:|
  | 0 | 1.259 |
  | 1 | 243 |
  | 2 o 3 | 145 |
  | 4 o más | 1.503 |

- **Selección** (`seleccionar_brecha1.py`):

  | Lista | Pares | Bases | SHA-256 |
  |---|---:|---:|---|
  | `lista_evaluacion_brecha1.csv` | **151** | 150 | `3b149acf3e970eeb300cad39bb27c36168bed4d1a96f55ad0ac8067077b35033` |
  | `lista_diseno_brecha1.csv` | **92** | 90 | `f1726b976508aa9b95bdd85046dd76f9db96dacdaee809b6bee4c3345b2d1c92` |

- **Mínimo de 40 pares de evaluación:** cumplido.

## Umbrales de decisión para la corrida de diseño

Fijados el 14 de diciembre, antes de correr los brazos sobre `lista_diseno_brecha1.csv`.

**Casos decisivos:** los pares donde la reparación guiada certifica a 75 s y el original no.

| Casos decisivos a favor (sin derrotas) | Decisión |
|---|---|
| 6 o más | Congelar el protocolo y pasar a la evaluación. |
| Entre 3 y 5 | Decidir con el equipo: evaluar aceptando menor potencia, o probar la reparación durante la búsqueda exacta. |
| Menos de 3 | Reorientar a un artículo de caracterización: dónde sirve reparar, su costo y el cuello de botella en la cota inferior. |

Se reportan también:

- la comparación frente a la inicialización ampliada y frente a la reparación aleatoria;
- el costo en tiempo en los pares que certifican todos los brazos;
- cuántos pares tuvieron al correr los brazos una brecha inicial distinta de 1.

## Resultado de la corrida de diseño (14 de diciembre)

Se corrieron los 92 pares de `lista_diseno_brecha1.csv` con los 4 brazos a 75 s: 368 corridas, sin fallas. Datos en `resultados_diseno_brecha1.csv` e informe en `informe_diseno_brecha1.md`.

| Brazo | Certificadas a 5 s | A 30 s | A 75 s | RMST(75 s) |
|---|---:|---:|---:|---:|
| Original | 22/92 | 44/92 | 49/92 | 41,81 s |
| Inicialización ampliada | 20/92 | 45/92 | 50/92 | 41,26 s |
| Aleatoria | 42/92 | 59/92 | 63/92 | 29,88 s |
| **Guiada** | **55/92** | **68/92** | **71/92** | **22,69 s** |

Comparación pareada de la guiada:

| Guiada frente a | Casos decisivos a favor | En contra | Prueba del signo (p) | Δ RMST [IC 95 % por base] |
|---|---:|---:|---:|---|
| Original | **22** | 0 | < 0,001 | −19,1 s [−25,6; −13,1] |
| Inicialización ampliada | 21 | 0 | < 0,001 | −18,6 s [−25,0; −12,5] |
| Aleatoria | 8 | 0 | 0,008 | −7,2 s [−11,8; −3,3] |

- **Umbral de decisión:** 22 casos decisivos y ninguno en contra superan los 6 exigidos. Según el protocolo, corresponde **congelar el protocolo y pasar a la evaluación**.
- **Brecha al correr los brazos:** 89 de 92 pares tuvieron brecha 1; los otros 3 tuvieron brecha 0. Todos se analizaron, por intención de tratar.
- **Sin empeoramientos:** ningún brazo terminó con una UB peor que la del original.
- **Costo cuando la reparación no hace falta** (49 pares certificados por la guiada y por el original): +0,02 s de mediana, +0,83 s en el percentil 90 y +4,56 s como máximo.
- **Casos que la guiada no certifica:** 21, todos con brecha final 1. En ellos el óptimo podría ser la UB, con la cota inferior como límite.
- **Advertencia:** la lista de diseño incluye pares de bases ya vistas, como 750_23, 1000_369, 750_155 y 1000_23. La confirmación debe venir de la lista de evaluación.

## Protocolo congelado para la evaluación (14 de diciembre)

El equipo decidió congelarlo **sin ajustes** respecto de la corrida de diseño.

- **Reparación:** hasta 0,75 s, con los mismos vecindarios.
- **Brazos:** los 4 brazos a 75 s, con 24.576 MiB de memoria, un hilo por corrida y 4 corridas simultáneas en los núcleos 0, 2, 4 y 6.
- **Se corre una sola vez.** Si un caso falla, se reporta como falla y no se reemplaza.

**Archivos congelados (SHA-256):**

| Archivo | SHA-256 |
|---|---|
| `Cribado brecha 1/lista_evaluacion_brecha1.csv` | `3b149acf3e970eeb300cad39bb27c36168bed4d1a96f55ad0ac8067077b35033` |
| `Medicion/ejecutar_brazos.py` | `1cffc12a477f95f2e416fe0a788da12b01062de335d90f4f4675c7dfb651dddd` |
| `Medicion/evaluar_75.py` | `999276019b944fb1ddcba1c0ee7b19ec95660047b53ef2d6cb933a9d89033947` |
| `Prueba Piloto/piloto_otto.py` | `c2b5683711721f1ed0abe4b0b7d2229ddb56168c6db0cf9ac085f4533004c04c` |
| `Medicion/analizar_certificacion.py` | `17a46994203aed43900788e08bf333597d94e2c4a097939aeef68d45657c7954` |
| `buildplain/precpack.exe` | `76c8bb55e37c7fa59b99b0859c3f9df4475d8a8bc1311877044ef8db51a565c3` |

**Análisis principal:**

- **Hipótesis:** la guiada supera a cada control.
- **Prueba:** prueba del signo sobre los casos decisivos a 75 s, con α = 0,05.
- **Comparaciones:** se hacen 3. Se reportan sin corregir y con corrección de Holm.
- **Además se reporta:**
  - Δ RMST con IC 95 % por base;
  - las tablas por tamaño y por familia;
  - el costo en los pares que certifican todos los brazos;
  - los empeoramientos de UB;
  - un análisis secundario que excluye los pares sin brecha 1 al correr los brazos.

## Después del cribado (requiere confirmación aparte)

- Correr los 4 brazos a 75 s en los pares de diseño de brecha 1, para cerrar el punto 4.
- Después, correrlos una sola vez en los pares de evaluación.
- Se analiza con `Medicion/analizar_certificacion.py`.

## Resultado de la evaluación (14-12-2026)

Corrida única según el protocolo congelado: 151 pares × 4 brazos = 604 corridas, **0 fallas**, sin reemplazos. Antes de analizar se verificó que las huellas de la lista y de los scripts siguen iguales. Ninguna corrida pasó de 75,5 s (máximo 75,19 s).

**Certificados y RMST (75 s):**

| Brazo | A 5 s | A 30 s | A 75 s | RMST |
|---|---:|---:|---:|---:|
| Original | 32 | 71 | 84 | 41,75 s |
| Inicialización ampliada | 26 | 71 | 86 | 41,23 s |
| Reparación aleatoria | 58 | 94 | 104 | 30,71 s |
| Reparación guiada | 83 | 111 | **120** | **21,79 s** |

**Análisis principal (guiada contra cada control, prueba del signo, Holm sobre 3 comparaciones):**

| Control | Solo guiada / solo control | p sin corregir | p Holm | Δ RMST [IC 95 % por base] |
|---|---:|---:|---:|---|
| Original | 36 / 0 | 2,9·10⁻¹¹ | 8,7·10⁻¹¹ | −19,96 s [−24,85; −15,23] |
| Inicialización ampliada | 34 / 0 | 1,2·10⁻¹⁰ | 2,3·10⁻¹⁰ | −19,45 s [−24,26; −14,79] |
| Reparación aleatoria | 16 / 0 | 3,1·10⁻⁵ | 3,1·10⁻⁵ | −8,92 s [−12,68; −5,55] |

Las tres hipótesis se cumplen con α = 0,05 después de Holm. En ningún par un control certificó y la guiada no.

**Por estrato:** la guiada certifica al menos tanto como cada control en los 6 estratos. La mayor ganancia está en la familia 0–3 (750: 36/39 contra 22/39 del original; 1.000: 16/19 contra 5/19). En 750 con 0–1 (10 pares) no hay diferencia a 75 s (6/10 en todos los brazos).

**Controles adicionales:**

- **Brecha al correr:** 150 pares con brecha 1 y 1 con brecha 0. La brecha al reparar fue idéntica en los 4 brazos de cada par. El análisis secundario (150 pares) da los mismos conteos: 36–0, 34–0 y 16–0.
- **UB:** ninguna reparación empeoró la cota superior. La UB final de la guiada es mejor que la del original en 36 pares y nunca peor.
- **Costo cuando todos certifican (84 pares):** guiada menos original, mediana +0,05 s, percentil 90 +0,82 s, máximo +2,22 s.
- **Reparaciones:** la guiada aceptó 60 de 150 intentos (0,37 s de media); la aleatoria aceptó 30 (0,30 s).
- **Sin certificar:** la guiada no certifica 31 pares, todos con brecha final 1.

**Archivos:** `resultados_evaluacion_brecha1.csv`, `informe_evaluacion_brecha1.md` (referencia: original), `informe_evaluacion_brecha1_ref_aleatoria.md`, `informe_evaluacion_brecha1_ref_ampliada.md`, `curva_evaluacion_brecha1.csv`, `analisis_complementario.py` (brecha al correr, UB, costo y análisis secundario) y `registro_evaluacion.log`.
