# Protocolo: robustez del resultado con límite de 300 s

**Estado:** CONGELADO el 16-12-2026; se lanzó la opción completa (107 pares). No se ajusta nada después de ver resultados.

## Pregunta

¿La reparación certifica casos que el original no certificaría nunca, o solo adelanta lo que el original igual lograría con más tiempo? ¿Cuánto de la ventaja a 75 s se mantiene a 300 s?

## Por qué basta con un subconjunto

- PrecPack fija la inicialización en min(3 s, 0,1 · límite), así que con 75 s y con 300 s dura lo mismo: 3 s.
- El punto de reparación y su presupuesto de 0,75 s también son iguales. Por eso, los primeros 75 s de una corrida a 300 s reproducen la corrida a 75 s, salvo el ruido de tiempo medido en el experimento 7.
- Los pares en que los dos brazos ya certificaron a 75 s no cambian.
- Solo son informativos los pares en que el **original no certificó a 75 s**.

## Pares (`seleccionar_robustez.py`, sin sorteo)

Se incluyen todos los pares de las dos evaluaciones confirmatorias en que el original no certificó a 75 s: 107 en total.

| Conjunto | Método | Decisivo a 75 s (el método certificó y el original no) | Ninguno certificó a 75 s | Total |
|---|---|---:|---:|---:|
| Brecha 1 (evaluación, 151 pares) | Guiada | 36 | 31 | 67 |
| Brecha 2–3 (evaluación, 97 pares) | Iterativa | 18 | 22 | 40 |
| **Total** | | **54** | **53** | **107** |

## Brazos y condiciones (`ejecutar_robustez.py`)

- **Brazos por par:** el original y el método del conjunto (la guiada en brecha 1, la iterativa en brecha 2–3), sin cambios.
- **Corrida:** límite de 300 s, el mismo binario `buildplain` y el mismo punto de reparación. El orden de los brazos se baraja con `random.Random(20261211 + rango)`.
- **Memoria:** 4 GiB por proceso y 3 procesos en paralelo (núcleos 0, 2 y 4), porque el equipo tiene 15 GB. Una corrida que se queda sin memoria cuenta como no certificada; se informa aparte y es simétrica entre brazos.

## Análisis (descriptivo, fijado antes de correr)

1. **Alcance del original en los pares decisivos:** cuántos de los 54 certifica el original antes de 300 s y en qué tiempo. Es la pregunta principal: muestra cuánto de la ventaja es solo adelanto.
2. **Más tiempo para el método en los pares "ninguno":** cuántos de los 53 certifica el método antes de 300 s, frente al original.
3. **Comparación a 300 s, por conjunto:**
   - prueba del signo sobre los casos decisivos a 300 s;
   - RMST(300) del método frente al original.

   Los dos se calculan sobre los 107 pares y, para dar los totales de cada población completa, se suman los pares que ya certificaban ambos a 75 s.
4. **Corridas sin memoria:** se informa la cantidad por brazo.

**Lectura de los resultados:**
- Si el original alcanza a la mayoría de los decisivos antes de 300 s, el aporte se describe como "adelantar la certificación" (de unos 75 s a 3 s), que ya es la métrica principal.
- Si no los alcanza, el método además certifica casos que el original no resuelve en un tiempo razonable.

## Costo estimado

| Opción | Corridas | Máximo serial | Estimado en 3 núcleos |
|---|---:|---:|---|
| **Completa** (107 pares) | 214 | 13,4 h | **3,5–4,5 h** |
| **Reducida** (solo los 54 decisivos) | 108 | 4,6 h | **1–1,5 h** |

- En los pares decisivos, el método certifica en unos 3 s, así que casi todo el tiempo lo consume el original, de hasta 300 s.
- En los pares "ninguno", los dos brazos pueden llegar a 300 s.
- Muchas corridas terminarán antes por el tope de 4 GiB: en el diagnóstico, con 600 s, la mayoría de los pares difíciles se cortó entre 120 y 300 s.

## Prueba de humo (16-12-2026)

Se corrieron 2 pares con límite de 20 s (1000_152 de brecha 1 y 1000_138 de brecha 2–3): 4 corridas y 0 fallas. Están en `prueba_humo/` y no se reutilizan.

## Resultados (16-12-2026)

214 corridas y 0 fallas (`resultados_robustez.csv`, `registro.log`). Análisis con `analizar_robustez.py`, que sigue los cuatro puntos fijados arriba.

**1. El original en los 54 pares decisivos**

| Conjunto | Decisivos | El original certifica antes de 300 s | Tiempo del original (mediana, rango) | El método certifica | Tiempo del método (mediana) |
|---|---:|---:|---|---:|---:|
| Brecha 1 (guiada) | 36 | 8 | 135,7 s (85,9–293,0) | 36 | 3,1 s |
| Brecha 2–3 (iterativa) | 18 | 4 | 100,8 s (80,5–155,1) | 18 | 3,3 s |
| **Total** | **54** | **12** | | **54** | |

En 39 de los 42 decisivos que el original no alcanza, se queda sin memoria (4 GiB) con una mediana de 125 s (entre 89 y 274 s). Los otros 3 llegan al límite de tiempo.

**2. Los 53 pares "ninguno"**

| Conjunto | Pares | El original certifica | El método certifica |
|---|---:|---:|---:|
| Brecha 1 | 31 | 7 (mediana 112,6 s) | 7, los mismos (mediana 113,2 s) |
| Brecha 2–3 | 22 | 7 | 8: dos solo el método (500_14 y 500_237) y uno solo el original (1000_396) |

En los pares "ninguno", más tiempo favorece por igual a los dos brazos; la reparación no aporta nada.

**3. Comparación a 300 s**

| Conjunto | Pares | Certifican (método / original) | Decisivos | p signo | RMST(300) método / original |
|---|---:|---|---|---:|---|
| Brecha 1, pares de la prueba | 67 | 43 / 15 | 28–0 | 7,5e-9 | 123,1 / 265,6 s |
| Brecha 1, población completa | 151 | 127 / 99 | 28–0 | 7,5e-9 | 60,3 / 126,3 s |
| Brecha 2–3, pares de la prueba | 40 | 26 / 11 | 16–1 | 2,7e-4 | 142,3 / 259,5 s |
| Brecha 2–3, población completa | 97 | 83 / 68 | 16–1 | 2,7e-4 | 66,2 / 115,6 s |

En la población completa, los pares que certificaban ambos a 75 s se cuentan con su tiempo a 75 s. En esas evaluaciones no hubo pares en que solo el original certificara.

**4. Corridas sin memoria:** original 70 de 107, guiada 18 de 67, iterativa 11 de 40. El método termina antes en los pares decisivos, así que la asimetría es consecuencia de la certificación, no un sesgo.

**Lectura:** el original no alcanza la mayoría de los decisivos (42 de 54) ni con 300 s, sobre todo porque agota la memoria. Por eso el aporte no es solo adelantar: con 4 GiB, el método certifica casos que el original no resuelve. La ventaja estadística se mantiene en los dos conjuntos.

**Límite:** el tope de 4 GiB lo impuso el equipo. Con más memoria el original podría alcanzar más decisivos, y no sabemos cuántos.
