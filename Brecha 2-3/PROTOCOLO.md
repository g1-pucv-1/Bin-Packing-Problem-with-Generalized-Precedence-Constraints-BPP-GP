# Protocolo: reparación iterativa con brecha inicial de 2 o 3 posiciones

**Estado:** CONGELADO el 15-12-2026, antes de correr la evaluación. Las huellas de `huellas.txt` se verificaron sin cambios respecto del diseño.

## Pregunta

En los pares Otto de 500 a 1.000 ítems con brecha 2 o 3 al terminar la inicialización, ¿una reparación guiada iterativa adelanta la certificación del óptimo en PrecPack frente al original y frente a la reparación guiada actual, con el mismo tiempo total?

## Población y selección (`seleccionar_brecha23.py`)

- **Población:** los 145 pares con brecha 2 (66) o 3 (79) en `Cribado brecha 1/cribado_completo.csv`. Son 145 bases distintas, 144 de ellas de separation-03. El análisis es por intención de tratar: la brecha es la medida en el cribado.
- **Diseño:** los 23 pares cuya base ya tiene resultados vistos en algún experimento anterior van a diseño. El resto se baraja por base con `random.Random(20261217)`. Van round(2/3 · 145) = 97 pares a evaluación y los otros 25 se suman al diseño.
- **Resultado:** 48 pares de diseño (24 con brecha 2 y 24 con brecha 3) y 97 de evaluación (42 y 55). Las huellas están en `huellas.txt`.

## Brazos (`ejecutar_brecha23.py`)

Todos usan 75 s, el binario `buildplain` (SHA-256 76c8bb55…a565c3), 24 GiB y un único punto de reparación al terminar la inicialización, el mismo de `evaluar_75.py`.

| Brazo | Qué hace |
|---|---|
| `baseline` | PrecPack original. |
| `guided` | La reparación guiada actual (`run_arm`): 12 posiciones, rondas de 24, 48 y 80 ítems y un solo paso UB → UB − 1, con 0,75 s. |
| `iterativa` | El mismo vecindario y subproblema que la guiada (`reparacion_iterativa.py`). Primero repite exactamente la secuencia de `run_arm` y después prueba el resto de las posiciones. Cada solución aceptada se vuelve a reparar, hasta llegar a la LB o agotar los mismos 0,75 s en total. |

- **Orden de los brazos:** se baraja por par con `random.Random(20261211 + rango)`.
- **Ejecución:** 4 procesos, fijados a los núcleos 0, 2, 4 y 6.
- **Por qué no se incluye la inicialización ampliada:** las dos reparaciones tienen el mismo presupuesto, así que la comparación entre ellas no necesita ese control. Además, en los experimentos anteriores la inicialización ampliada no se diferenció del original.

## Métricas y análisis (`analizar_certificacion.py`, copia con el brazo `iterativa`)

- **Métrica principal:** el tiempo hasta el primer certificado, censurado a 75 s. Se resume con RMST(75).
- **Hipótesis:**
  - **H1:** la iterativa supera al original;
  - **H2:** la iterativa supera a la guiada.

  Ambas se prueban con la prueba del signo sobre los casos decisivos, con α = 0,05 y corrección de Holm para 2 comparaciones. El ΔRMST lleva un intervalo bootstrap del 95 % por base.
- **Métricas secundarias:**
  - fracción certificada a 5, 30 y 75 s;
  - UB final y brecha final;
  - pasos de reparación aceptados;
  - costo cuando ningún paso se acepta o cuando todos los brazos certifican.
- **Fallas:** se reportan como fallas, sin reemplazo.

## Uso del diseño

El diseño sirve para comprobar que la implementación funciona y estimar el efecto, sin ajustar parámetros. Antes de la evaluación solo se podría cambiar algo por un error de implementación, y se documentaría.

## Costo estimado

| Conjunto | Pares | Corridas | Máximo serial | Estimado en 4 núcleos |
|---|---:|---:|---:|---|
| Diseño | 48 | 144 | 3,0 h | 25–45 min |
| Evaluación | 97 | 291 | 6,1 h | 1–1,5 h |

## Prueba de humo (15-12-2026)

Se corrieron 2 pares de diseño (500_15 y 500_16), con 6 corridas y 0 fallas. Esas corridas están en `prueba_humo/` y no se reutilizan.

## Resultado del diseño (15-12-2026)

Se hicieron 144 corridas, sin fallas. El máximo de `solver_s` fue 75,14 s. Los informes están en `informe_diseno_brecha23.md` (referencia: original) e `informe_diseno_brecha23_ref_guiada.md`.

| Brazo | Certificados a 5 s | Certificados a 30 s | Certificados a 75 s | RMST(75) |
|---|---:|---:|---:|---:|
| Original | 13 | 23 | 31 | 39,90 s |
| Guiada | 14 | 26 | 34 | 34,95 s |
| Iterativa | 18 | 30 | 38 | 28,08 s |

- **Frente al original:** casos decisivos 7–0 (p = 0,016), ΔRMST −11,8 s [−19,0; −5,5].
- **Frente a la guiada:** casos decisivos 4–0 (p = 0,125), ΔRMST −6,9 s [−13,0; −1,8].
- **Brecha al correr:** fue de 2 en 24 pares y de 3 en 24, igual en todos los brazos.
  - Con brecha 2 certificaron 15, 17 y 21 pares (original, guiada, iterativa).
  - Con brecha 3, 16, 17 y 17.
- **Pasos aceptados por la iterativa:** 1 en 13 pares, 2 en 13 y 3 en 2. En 8 pares llegó a la LB, y los 8 certificaron.
- **Cota superior:** la iterativa nunca dejó una UB peor. Mejoró la del original en 11 pares y la de la guiada en 5.
- **Costo cuando los tres certifican (31 pares):** frente al original, +0,21 s de mediana (máximo +1,03 s); frente a la guiada, +0,17 s (máximo +0,92 s).
- **Decisión:** no se encontró ningún error de implementación, así que el protocolo se mantiene sin cambios para la evaluación.

## Resultado de la evaluación (15-12-2026)

Se hicieron 291 corridas, sin fallas, con el protocolo y las huellas congelados. El máximo de `solver_s` fue 75,16 s. Los informes están en `informe_evaluacion_brecha23.md` (referencia: original) e `informe_evaluacion_brecha23_ref_guiada.md`.

| Brazo | Certificados a 5 s | Certificados a 30 s | Certificados a 75 s | RMST(75) | Media geométrica desplazada |
|---|---:|---:|---:|---:|---:|
| Original | 18 | 49 | 57/97 | 39,54 s | 23,52 s |
| Guiada | 18 | 51 | 59/97 | 39,08 s | 23,09 s |
| Iterativa | 36 | 70 | 75/97 | 25,94 s | 12,99 s |

| Hipótesis | Casos decisivos | p | p Holm | ΔRMST [IC 95 %] |
|---|---:|---:|---:|---|
| H1: iterativa frente al original | 18–0 | 7,6·10⁻⁶ | 1,5·10⁻⁵ | −13,6 s [−19,2; −8,5] |
| H2: iterativa frente a la guiada | 16–0 | 3,1·10⁻⁵ | 3,1·10⁻⁵ | −13,1 s [−18,7; −8,0] |

**Las dos hipótesis se confirman.** La guiada frente al original queda en 2–0 (p = 0,5).

**Controles adicionales**
- **Brecha al correr:**
  - Fue de 2 en 40 pares y de 3 en 55, según el brazo guiado.
  - En 2 pares la brecha resultó 0 y certificaron en la inicialización en los tres brazos.
  - En 750_98 la brecha fue 2 en el brazo guiado y 1 en el iterativo. Ninguno de los dos certificó, así que este par no cambia los conteos.
- **Por brecha** (original, guiada, iterativa):
  - brecha 2: 23, 23 y 34 de 40;
  - brecha 3: 32, 34 y 39 de 55.
- **Por estrato** (original, guiada, iterativa):
  - 500 · separation-03: 24, 24 y 29 de 31;
  - 750 · separation-03: 17, 18 y 27 de 41;
  - 1000 · separation-03: 15, 16 y 18 de 24;
  - 500 · separation-01: 1, 1 y 1 de 1.
- **Pasos aceptados por la iterativa:** 1 en 35 pares, 2 en 28 y 3 en 8. Llegó a la LB en 26 pares, y los 26 certificaron.
- **Cota superior:** ninguna UB empeoró. La iterativa mejoró la del original en 31 pares y la de la guiada en 24.
- **Costo cuando los tres certifican (57 pares):** frente al original, +0,21 s de mediana (p90 +0,78 s, máximo +1,04 s); frente a la guiada, +0,27 s de mediana (máximo +1,57 s).
- **Pares que la iterativa no certifica (22):** la brecha final es de 1 en 15, de 2 en 2 y de 3 en 5.
