# Tiempo hasta certificado · resultados_evaluacion_brecha23.csv

97 casos × 3 brazos, límite 75 s. Las corridas sin certificado cuentan como censuradas en el límite.

## Por brazo

| Brazo | Certificadas a 5 s | Certificadas a 30 s | Certificadas a 75 s | RMST(75 s) | Media geom. despl. (1 s) |
|---|---:|---:|---:|---:|---:|
| Original | 18/97 | 49/97 | 57/97 | 39.54 s | 23.52 s |
| Reparación guiada | 18/97 | 51/97 | 59/97 | 39.08 s | 23.09 s |
| Reparación iterativa | 36/97 | 70/97 | 75/97 | 25.94 s | 12.99 s |

### 500 ítems · separation-01 (1 casos)

| Brazo | Certificadas a 5 s | Certificadas a 30 s | Certificadas a 75 s | RMST(75 s) | Media geom. despl. (1 s) |
|---|---:|---:|---:|---:|---:|
| Original | 1/1 | 1/1 | 1/1 | 2.80 s | 2.80 s |
| Reparación guiada | 1/1 | 1/1 | 1/1 | 2.82 s | 2.82 s |
| Reparación iterativa | 1/1 | 1/1 | 1/1 | 3.37 s | 3.37 s |

### 500 ítems · separation-03 (31 casos)

| Brazo | Certificadas a 5 s | Certificadas a 30 s | Certificadas a 75 s | RMST(75 s) | Media geom. despl. (1 s) |
|---|---:|---:|---:|---:|---:|
| Original | 9/31 | 20/31 | 24/31 | 27.81 s | 15.15 s |
| Reparación guiada | 9/31 | 21/31 | 24/31 | 27.61 s | 15.10 s |
| Reparación iterativa | 16/31 | 27/31 | 29/31 | 14.06 s | 7.61 s |

### 750 ítems · separation-03 (41 casos)

| Brazo | Certificadas a 5 s | Certificadas a 30 s | Certificadas a 75 s | RMST(75 s) | Media geom. despl. (1 s) |
|---|---:|---:|---:|---:|---:|
| Original | 8/41 | 17/41 | 17/41 | 47.55 s | 28.92 s |
| Reparación guiada | 8/41 | 17/41 | 18/41 | 47.50 s | 28.85 s |
| Reparación iterativa | 17/41 | 27/41 | 27/41 | 30.30 s | 14.10 s |

### 1000 ítems · separation-03 (24 casos)

| Brazo | Certificadas a 5 s | Certificadas a 30 s | Certificadas a 75 s | RMST(75 s) | Media geom. despl. (1 s) |
|---|---:|---:|---:|---:|---:|
| Original | 0/24 | 11/24 | 15/24 | 42.54 s | 31.32 s |
| Reparación guiada | 0/24 | 12/24 | 16/24 | 41.02 s | 29.33 s |
| Reparación iterativa | 2/24 | 15/24 | 18/24 | 34.78 s | 23.09 s |

## Comparación pareada frente a Original

| Brazo | Solo el brazo certifica | Solo la referencia certifica | Prueba del signo (p) | Ambos certifican: Δ mediana | Ninguno | Δ RMST medio [IC 95 % por base] |
|---|---:|---:|---:|---:|---:|---|
| Reparación guiada | 2 | 0 | 0.500 | +0.02 s | 38 | -0.46 s [-0.91; -0.10] |
| Reparación iterativa | 18 | 0 | 0.000 | +0.21 s | 22 | -13.61 s [-19.21; -8.46] |

Δ negativo significa que el brazo certifica antes que la referencia.

- Reparación guiada: certifica solo el brazo en instance_n=1000_434, instance_n=750_279; solo la referencia en ninguno.
- Reparación iterativa: certifica solo el brazo en instance_n=1000_153, instance_n=1000_171, instance_n=1000_434, instance_n=500_152, instance_n=500_160, instance_n=500_162, instance_n=500_166, instance_n=500_21, instance_n=750_153, instance_n=750_156, instance_n=750_157, instance_n=750_158, instance_n=750_159, instance_n=750_160, instance_n=750_161, instance_n=750_19, instance_n=750_241, instance_n=750_279; solo la referencia en ninguno.

## Costo de la reparación

| Brazo | Intentos con tiempo > 0 | Reparaciones aceptadas | Tiempo medio de reparación |
|---|---:|---:|---:|
| Reparación guiada | 95 | 58 | 0.219 s |
| Reparación iterativa | 95 | 71 | 0.566 s |
