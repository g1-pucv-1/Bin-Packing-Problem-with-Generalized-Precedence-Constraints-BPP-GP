# Protocolo: reparación iterativa con brecha inicial de 4 a 6 posiciones

**Estado:** borrador para el diseño (16-12-2026). Se congela, con huellas, antes de correr la evaluación.

## Pregunta

En los pares Otto de 500 a 1.000 ítems con brecha de 4 a 6 posiciones al terminar la inicialización, ¿la reparación iterativa, sin cambios respecto de la evaluada con brecha 2–3, adelanta la certificación del óptimo en PrecPack frente al original, con el mismo tiempo total?

## Motivación

- Con brecha 2–3, la iterativa certificó 75 de 97 pares, frente a 57 del original (experimento 14).
- Darle más tiempo no ayudó (experimento 15): el tiempo se gasta en el último paso, y los primeros pasos son rápidos. Por eso se prueba con brechas mayores tal como está, con 0,75 s.

## Población y selección (`seleccionar_brecha46.py`)

- **Población:** los 160 pares con brecha 4 (68), 5 (43) o 6 (49) en `Cribado brecha 1/cribado_completo.csv`. Son 160 bases distintas, 148 de ellas de separation-03. El análisis es por intención de tratar.
- **Diseño:** van a diseño los 43 pares cuya base ya tiene resultados vistos: las 94 bases de pilotos y del primer diseño, y las bases de los pares con brecha 1 y con brecha 2–3. El resto se baraja por base con `random.Random(20261218)`. Van round(2/3 · 160) = 107 pares a evaluación y los otros 10 se suman al diseño.
- **Resultado:**
  - diseño: 53 pares (brechas 4, 5 y 6: 20, 14 y 19);
  - evaluación: 107 pares (48, 29 y 30).

  Las huellas están en `huellas.txt`.

## Brazos (`ejecutar_brecha46.py`)

`ejecutar_brecha46.py` es una copia de `Brecha 2-3/ejecutar_brecha23.py` con solo dos brazos. Usa 75 s, el binario `buildplain`, 24 GiB y el mismo punto de reparación.

| Brazo | Qué hace |
|---|---|
| `baseline` | PrecPack original. |
| `iterativa` | `Brecha 2-3/reparacion_iterativa.py`, sin cambios: secuencia de la guiada, luego el resto de las posiciones, y repetición desde cada solución aceptada hasta la LB, con 0,75 s en total. |

- **Orden de los brazos:** se baraja por par con `random.Random(20261211 + rango)`.
- **Ejecución:** 4 procesos.
- **Por qué no se incluyen la guiada de un paso ni la inicialización ampliada:**
  - con brecha 2–3, la guiada de un paso no se diferenció del original (2 a 0), y con brechas mayores un solo paso tampoco puede certificar;
  - el presupuesto de reparación es el mismo de siempre, así que la inicialización ampliada no hace falta.

## Métricas y análisis (`analizar_certificacion.py`, la misma copia que en brecha 2–3)

- **Métrica principal:** el tiempo hasta el primer certificado, censurado a 75 s y resumido con RMST(75).
- **Hipótesis H1:** la iterativa supera al original. Es una sola comparación, así que no requiere Holm. Se usa la prueba del signo sobre los casos decisivos con α = 0,05, y el ΔRMST lleva un intervalo bootstrap del 95 % por base.
- **Métricas secundarias:**
  - fracción certificada a 5, 30 y 75 s;
  - UB final y brecha final;
  - pasos aceptados;
  - costo cuando ambos certifican.
- **Fallas:** se reportan sin reemplazo.
- **Uso del diseño:** sirve para comprobar la implementación y estimar el efecto, sin ajustar parámetros.

## Costo estimado

| Conjunto | Pares | Corridas | Máximo serial | Estimado en 4 núcleos |
|---|---:|---:|---:|---|
| Diseño | 53 | 106 | 2,2 h | 20–35 min |
| Evaluación | 107 | 214 | 4,5 h | 45–70 min |

## Prueba de humo (16-12-2026)

Se corrieron 2 pares de diseño, con 4 corridas y 0 fallas. Esas corridas están en `prueba_humo/` y no se reutilizan.

- **500_8**, brecha 6 al correr: la iterativa quitó 3 posiciones (de 74 a 71) y PrecPack certificó 70 en 9,9 s. El original terminó en 70..74 a 75 s.
- **500_99**, brecha 4: la iterativa quitó 1 posición y los dos brazos certificaron en unos 3,5 s.

## Resultado del diseño (16-12-2026)

Se hicieron 106 corridas, sin fallas. El máximo de `solver_s` fue 75,17 s. El informe está en `informe_diseno_brecha46.md`.

| Brazo | Certificados a 5 s | Certificados a 30 s | Certificados a 75 s | RMST(75) |
|---|---:|---:|---:|---:|
| Original | 5 | 18 | 31/53 | 47,62 s |
| Iterativa | 4 | 21 | 33/53 | 45,52 s |

- **H1 en el diseño:** casos decisivos 2–0 (p = 0,5), ΔRMST −2,1 s [−5,3; −0,05]. El efecto es pequeño.
- **Pasos aceptados por la iterativa:** 0 en 12 pares, 1 en 16, 2 en 12, 3 en 11 y 4–5 en 2. No llegó a la LB en ningún par.
- **Presupuesto:** en 38 de los 53 pares la reparación avanzaba cuando se agotaron los 0,75 s, y la UB reparada quedó a entre 1 y 5 posiciones de la LB (mediana 3).
- **Dónde estaba el óptimo:** en los pares certificados era la LB inicial en 20 de 31 (original), así que la LB suele ser buena. Lo que falta es bajar la UB lo suficiente.
- **Cota superior:** la iterativa mejoró la del original en 10 pares y no la empeoró en ninguno. La brecha final media fue de 0,58 posiciones con la iterativa y de 1,06 con el original.
- **Costo cuando ambos certifican (31 pares):** +0,34 s de mediana, con un máximo de +1,77 s.
- **A diferencia de la brecha 2–3, aquí el presupuesto sí limita.** Antes de evaluar conviene comprobar, fuera de PrecPack, si más tiempo por reparación lleva la UB hasta la LB. La evaluación de 107 pares sigue sin usarse.

## Comprobación con más tiempo (16-12-2026)

Análisis fuera de PrecPack, con el script `verificar_mas_tiempo46.py` y resultados en `verificar_mas_tiempo46.csv`. En los 53 pares de diseño se partió de la última solución reparada por la iterativa, o de su asignación final si no aceptó pasos, y se siguió reparando hacia la LB.

| Presupuesto | Pares en que baja la UB | Pares que llegan a la LB | Brecha restante media |
|---|---:|---:|---:|
| 0,75 s | 1 | 0 nuevos | 2,57 |
| 5 s | 13 | 0 nuevos | 2,32 |
| 20 s | 22 | 0 nuevos | 2,09 |

- Los 7 pares que aparecen en la LB ya partían de ella: en esos, la búsqueda exacta de PrecPack había encontrado la solución.
- Con 20 s, la UB baja en promedio media posición, pero ningún par llega a la LB.
- En 12 de los 33 pares certificados, el óptimo está por encima de la LB inicial. Ahí la reparación no puede certificar, porque falta subir la LB.

**Conclusión:** más presupuesto no lleva la UB hasta la LB. Con brecha 4–6, la reparación iterativa mejora la cota superior, pero no adelanta la certificación de forma clara.

**Decisión:** no se corre la evaluación de 107 pares. La extensión queda acotada a brechas de 1 a 3, y la brecha 4–6 se informa como resultado negativo del diseño.
