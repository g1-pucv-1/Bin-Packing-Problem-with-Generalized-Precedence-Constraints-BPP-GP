# Reparación frente a PrecPack con la regla: resultados

## Brecha 1: 151 pares (18 corridos de nuevo)

Certificados: original 84, original + regla 84, reparación 121, regla + reparación 121.

| Grupo | Pares | Solo con reparación | Solo sin ella | p | ΔRMST [IC 95 %] |
|---|---:|---:|---:|---:|---|
| Total | 151 | 37 | 0 | 1.5e-11 | -20.41 s [-25.44; -15.47] |
| 0–3 | 95 | 33 | 0 | 2.3e-10 | -27.99 s [-34.87; -21.23] |
| 0–1 | 56 | 4 | 0 | 0.12 | -7.56 s [-13.37; -2.73] |

## Brecha 2–3: 97 pares (60 corridos de nuevo)

Certificados: original 57, original + regla 65, reparación 75, regla + reparación 79.

| Grupo | Pares | Solo con reparación | Solo sin ella | p | ΔRMST [IC 95 %] |
|---|---:|---:|---:|---:|---|
| Total | 97 | 14 | 0 | 0.00012 | -10.56 s [-15.74; -5.77] |
| 0–3 | 96 | 14 | 0 | 0.00012 | -10.68 s [-16.04; -5.99] |

p Holm: brecha 1 2.9e-11, brecha 2–3 0.00012.

**Lectura prefijada:** SE SOSTIENE en las dos evaluaciones.

## Notas

- 156 corridas, 0 fallas, 13 min. En ningún par los dos brazos certifican óptimos distintos.
- **Brecha 1:** la regla no quita ninguna de las 37 victorias. Los 18 pares que cierra ya los certificaban tanto el original como la reparación.
- **Brecha 2–3:** la regla sube el control de 57 a 65 certificados y quita 4 de las 18 victorias. En 3 llega sola a la LB; en el otro, PrecPack termina desde su solución.
- También suma 4 certificados al método (de 75 a 79), en pares que la reparación no cerraba.
- En conjunto, sobre los 248 pares: 149 con la regla y 200 con la regla y la reparación.
- **Límites:** son los pares de la fase 2 y parte del resultado se conocía; no es una réplica. 170 pares se reutilizan de corridas anteriores. En 0–1 la ventaja es de 4 pares y no es significativa.
