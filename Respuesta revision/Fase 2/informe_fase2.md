# Fase 2: resultados

Generado por `analizar_fase2.py`. Método = corrida de esta sesión.

## Brecha 1 (151 pares)

Certificados a 75 s: método 120, original 84, inicialización ampliada 86, reparación aleatoria 104, CP-SAT modelo completo 102.

**Familia total (151 pares)**

| Control | Solo método | Solo control | p | p Holm | ΔRMST [IC 95 %] |
|---|---:|---:|---:|---:|---|
| original | 36 | 0 | 2.9e-11 | 1.2e-10 | -19.94 s [-24.89; -14.97] |
| inicialización ampliada | 34 | 0 | 1.2e-10 | 3.5e-10 | -19.42 s [-24.30; -14.62] |
| reparación aleatoria | 16 | 0 | 3.1e-05 | 3.1e-05 | -8.89 s [-12.62; -5.45] |
| CP-SAT modelo completo | 18 | 0 | 7.6e-06 | 1.5e-05 | -10.99 s [-15.01; -7.26] |

**Familia 0–3 (95 pares)**

| Control | Solo método | Solo control | p | p Holm | ΔRMST [IC 95 %] |
|---|---:|---:|---:|---:|---|
| original | 32 | 0 | 4.7e-10 | 1.9e-09 | -27.27 s [-34.14; -20.50] |
| inicialización ampliada | 30 | 0 | 1.9e-09 | 5.6e-09 | -26.27 s [-33.03; -19.85] |
| reparación aleatoria | 14 | 0 | 0.00012 | 0.00012 | -12.09 s [-17.56; -7.18] |
| CP-SAT modelo completo | 15 | 0 | 6.1e-05 | 0.00012 | -13.56 s [-19.24; -8.33] |

**Familia 0–1 (56 pares)**

| Control | Solo método | Solo control | p | p Holm | ΔRMST [IC 95 %] |
|---|---:|---:|---:|---:|---|
| original | 4 | 0 | 0.12 | 0.5 | -7.50 s [-13.32; -2.69] |
| inicialización ampliada | 4 | 0 | 0.12 | 0.5 | -7.79 s [-13.55; -3.02] |
| reparación aleatoria | 2 | 0 | 0.5 | 0.5 | -3.48 s [-7.66; -0.48] |
| CP-SAT modelo completo | 3 | 0 | 0.25 | 0.5 | -6.63 s [-11.86; -2.37] |

**Un solo método (iterativa − guiada de esta sesión)**

- Iterativa certifica 121; guiada 120.
- Decisivos: 1 a favor de la iterativa, 0 en contra (p = 1).
- ΔRMST = -0.51 s [-1.52; +0.01].
- **Regla (a) 0 pérdidas y (b) límite superior ≤ 1 s: SE CUMPLE → un solo método.**

**Reproducibilidad del método**

- Pares que cambian de certificado entre esta sesión y la evaluación: 0.
- Diferencia de tiempo en los certificados por ambas: mediana +0.00 s, rango -0.71 a +2.47 s.

**Brazo global (CP-SAT, modelo completo)**

- Reparaciones aceptadas: 44 de 151. Estados de CP-SAT: {'UNKNOWN': 103, 'OPTIMAL': 44, 'INFEASIBLE': 3}.

## Brecha 2–3 (97 pares)

Certificados a 75 s: método 75, original 57, reparación de un paso 59, iterativa aleatoria 61, CP-SAT modelo completo 59.

**Familia total (97 pares)**

| Control | Solo método | Solo control | p | p Holm | ΔRMST [IC 95 %] |
|---|---:|---:|---:|---:|---|
| original | 18 | 0 | 7.6e-06 | 3.1e-05 | -13.41 s [-18.98; -8.20] |
| reparación de un paso | 16 | 0 | 3.1e-05 | 9.2e-05 | -12.95 s [-18.56; -7.69] |
| iterativa aleatoria | 14 | 0 | 0.00012 | 0.00024 | -10.33 s [-15.30; -5.82] |
| CP-SAT modelo completo | 17 | 1 | 0.00014 | 0.00024 | -11.56 s [-17.15; -6.21] |

**Familia 0–3 (96 pares)**

| Control | Solo método | Solo control | p | p Holm | ΔRMST [IC 95 %] |
|---|---:|---:|---:|---:|---|
| original | 18 | 0 | 7.6e-06 | 3.1e-05 | -13.56 s [-19.18; -8.31] |
| reparación de un paso | 16 | 0 | 3.1e-05 | 9.2e-05 | -13.09 s [-18.78; -7.84] |
| iterativa aleatoria | 14 | 0 | 0.00012 | 0.00024 | -10.44 s [-15.53; -5.82] |
| CP-SAT modelo completo | 17 | 1 | 0.00014 | 0.00024 | -11.68 s [-17.49; -6.24] |

Familia 0–1: 1 par(es), sin análisis.

**Reproducibilidad del método**

- Pares que cambian de certificado entre esta sesión y la evaluación: 0.
- Diferencia de tiempo en los certificados por ambas: mediana +0.02 s, rango -0.57 a +7.02 s.

**Brazo global (CP-SAT, modelo completo)**

- Reparaciones aceptadas: 23 de 97. Estados de CP-SAT: {'UNKNOWN': 69, 'OPTIMAL': 23, 'INFEASIBLE': 3}.
