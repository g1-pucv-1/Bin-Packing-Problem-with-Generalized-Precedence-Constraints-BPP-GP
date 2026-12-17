# Tiempo hasta certificado · resultados_diseno_brecha23.csv

48 casos × 3 brazos, límite 75 s. Las corridas sin certificado cuentan como censuradas en el límite.

## Por brazo

| Brazo | Certificadas a 5 s | Certificadas a 30 s | Certificadas a 75 s | RMST(75 s) | Media geom. despl. (1 s) |
|---|---:|---:|---:|---:|---:|
| Original | 13/48 | 23/48 | 31/48 | 39.90 s | 24.12 s |
| Reparación guiada | 14/48 | 26/48 | 34/48 | 34.95 s | 19.88 s |
| Reparación iterativa | 18/48 | 30/48 | 38/48 | 28.08 s | 14.59 s |

### 500 ítems · separation-03 (19 casos)

| Brazo | Certificadas a 5 s | Certificadas a 30 s | Certificadas a 75 s | RMST(75 s) | Media geom. despl. (1 s) |
|---|---:|---:|---:|---:|---:|
| Original | 6/19 | 11/19 | 16/19 | 29.87 s | 17.20 s |
| Reparación guiada | 6/19 | 13/19 | 17/19 | 23.74 s | 13.15 s |
| Reparación iterativa | 6/19 | 13/19 | 17/19 | 22.65 s | 12.36 s |

### 750 ítems · separation-03 (16 casos)

| Brazo | Certificadas a 5 s | Certificadas a 30 s | Certificadas a 75 s | RMST(75 s) | Media geom. despl. (1 s) |
|---|---:|---:|---:|---:|---:|
| Original | 7/16 | 9/16 | 9/16 | 37.44 s | 18.70 s |
| Reparación guiada | 8/16 | 10/16 | 10/16 | 32.54 s | 15.07 s |
| Reparación iterativa | 10/16 | 12/16 | 12/16 | 22.21 s | 9.25 s |

### 1000 ítems · separation-03 (13 casos)

| Brazo | Certificadas a 5 s | Certificadas a 30 s | Certificadas a 75 s | RMST(75 s) | Media geom. despl. (1 s) |
|---|---:|---:|---:|---:|---:|
| Original | 0/13 | 3/13 | 6/13 | 57.60 s | 53.27 s |
| Reparación guiada | 0/13 | 3/13 | 7/13 | 54.28 s | 49.92 s |
| Reparación iterativa | 2/13 | 5/13 | 9/13 | 43.25 s | 31.71 s |

## Comparación pareada frente a Original

| Brazo | Solo el brazo certifica | Solo la referencia certifica | Prueba del signo (p) | Ambos certifican: Δ mediana | Ninguno | Δ RMST medio [IC 95 % por base] |
|---|---:|---:|---:|---:|---:|---|
| Reparación guiada | 3 | 0 | 0.250 | +0.04 s | 14 | -4.96 s [-9.85; -1.02] |
| Reparación iterativa | 7 | 0 | 0.016 | +0.21 s | 10 | -11.82 s [-18.95; -5.52] |

Δ negativo significa que el brazo certifica antes que la referencia.

- Reparación guiada: certifica solo el brazo en instance_n=1000_296, instance_n=500_25, instance_n=750_4; solo la referencia en ninguno.
- Reparación iterativa: certifica solo el brazo en instance_n=1000_170, instance_n=1000_2, instance_n=1000_296, instance_n=500_25, instance_n=750_163, instance_n=750_166, instance_n=750_4; solo la referencia en ninguno.

## Costo de la reparación

| Brazo | Intentos con tiempo > 0 | Reparaciones aceptadas | Tiempo medio de reparación |
|---|---:|---:|---:|
| Reparación guiada | 48 | 22 | 0.266 s |
| Reparación iterativa | 48 | 28 | 0.606 s |
