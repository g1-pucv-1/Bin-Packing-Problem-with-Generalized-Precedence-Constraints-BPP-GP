# Tiempo hasta certificado · resultados_evaluacion_brecha1.csv

151 casos × 4 brazos, límite 75 s. Las corridas sin certificado cuentan como censuradas en el límite.

## Por brazo

| Brazo | Certificadas a 5 s | Certificadas a 30 s | Certificadas a 75 s | RMST(75 s) | Media geom. despl. (1 s) |
|---|---:|---:|---:|---:|---:|
| Original | 32/151 | 71/151 | 84/151 | 41.75 s | 24.41 s |
| Inicialización ampliada | 26/151 | 71/151 | 86/151 | 41.23 s | 24.61 s |
| Reparación aleatoria | 58/151 | 94/151 | 104/151 | 30.71 s | 14.81 s |
| Reparación guiada | 83/151 | 111/151 | 120/151 | 21.79 s | 9.45 s |

### 500 ítems · separation-01 (21 casos)

| Brazo | Certificadas a 5 s | Certificadas a 30 s | Certificadas a 75 s | RMST(75 s) | Media geom. despl. (1 s) |
|---|---:|---:|---:|---:|---:|
| Original | 4/21 | 10/21 | 14/21 | 36.11 s | 21.44 s |
| Inicialización ampliada | 1/21 | 10/21 | 14/21 | 36.55 s | 22.60 s |
| Reparación aleatoria | 4/21 | 12/21 | 15/21 | 31.08 s | 16.83 s |
| Reparación guiada | 4/21 | 13/21 | 16/21 | 27.80 s | 14.98 s |

### 500 ítems · separation-03 (37 casos)

| Brazo | Certificadas a 5 s | Certificadas a 30 s | Certificadas a 75 s | RMST(75 s) | Media geom. despl. (1 s) |
|---|---:|---:|---:|---:|---:|
| Original | 15/37 | 24/37 | 26/37 | 29.64 s | 13.33 s |
| Inicialización ampliada | 12/37 | 23/37 | 26/37 | 30.43 s | 14.54 s |
| Reparación aleatoria | 17/37 | 26/37 | 28/37 | 26.17 s | 11.70 s |
| Reparación guiada | 25/37 | 32/37 | 33/37 | 13.97 s | 6.17 s |

### 750 ítems · separation-01 (10 casos)

| Brazo | Certificadas a 5 s | Certificadas a 30 s | Certificadas a 75 s | RMST(75 s) | Media geom. despl. (1 s) |
|---|---:|---:|---:|---:|---:|
| Original | 0/10 | 6/10 | 6/10 | 40.31 s | 29.15 s |
| Inicialización ampliada | 0/10 | 5/10 | 6/10 | 40.76 s | 30.06 s |
| Reparación aleatoria | 0/10 | 6/10 | 6/10 | 40.49 s | 29.63 s |
| Reparación guiada | 1/10 | 5/10 | 6/10 | 39.72 s | 26.47 s |

### 750 ítems · separation-03 (39 casos)

| Brazo | Certificadas a 5 s | Certificadas a 30 s | Certificadas a 75 s | RMST(75 s) | Media geom. despl. (1 s) |
|---|---:|---:|---:|---:|---:|
| Original | 13/39 | 20/39 | 22/39 | 38.97 s | 19.19 s |
| Inicialización ampliada | 11/39 | 20/39 | 22/39 | 39.37 s | 20.33 s |
| Reparación aleatoria | 25/39 | 30/39 | 30/39 | 20.96 s | 8.22 s |
| Reparación guiada | 33/39 | 36/39 | 36/39 | 9.20 s | 4.57 s |

### 1000 ítems · separation-01 (25 casos)

| Brazo | Certificadas a 5 s | Certificadas a 30 s | Certificadas a 75 s | RMST(75 s) | Media geom. despl. (1 s) |
|---|---:|---:|---:|---:|---:|
| Original | 0/25 | 8/25 | 11/25 | 53.23 s | 45.16 s |
| Inicialización ampliada | 0/25 | 8/25 | 11/25 | 53.33 s | 45.57 s |
| Reparación aleatoria | 2/25 | 10/25 | 12/25 | 48.38 s | 36.35 s |
| Reparación guiada | 6/25 | 11/25 | 13/25 | 43.66 s | 26.62 s |

### 1000 ítems · separation-03 (19 casos)

| Brazo | Certificadas a 5 s | Certificadas a 30 s | Certificadas a 75 s | RMST(75 s) | Media geom. despl. (1 s) |
|---|---:|---:|---:|---:|---:|
| Original | 0/19 | 3/19 | 5/19 | 62.93 s | 58.33 s |
| Inicialización ampliada | 2/19 | 5/19 | 7/19 | 55.59 s | 43.39 s |
| Reparación aleatoria | 10/19 | 10/19 | 13/19 | 30.74 s | 13.56 s |
| Reparación guiada | 14/19 | 14/19 | 16/19 | 17.98 s | 7.26 s |

## Comparación pareada frente a Original

| Brazo | Solo el brazo certifica | Solo la referencia certifica | Prueba del signo (p) | Ambos certifican: Δ mediana | Ninguno | Δ RMST medio [IC 95 % por base] |
|---|---:|---:|---:|---:|---:|---|
| Inicialización ampliada | 2 | 0 | 0.500 | +0.75 s | 65 | -0.52 s [-2.01; +0.51] |
| Reparación aleatoria | 20 | 0 | 0.000 | +0.12 s | 47 | -11.04 s [-15.20; -7.19] |
| Reparación guiada | 36 | 0 | 0.000 | +0.05 s | 31 | -19.96 s [-24.85; -15.23] |

Δ negativo significa que el brazo certifica antes que la referencia.

- Inicialización ampliada: certifica solo el brazo en instance_n=1000_166, instance_n=1000_351; solo la referencia en ninguno.
- Reparación aleatoria: certifica solo el brazo en instance_n=1000_158, instance_n=1000_166, instance_n=1000_22, instance_n=1000_222, instance_n=1000_223, instance_n=1000_351, instance_n=1000_441, instance_n=1000_6, instance_n=1000_8, instance_n=500_302, instance_n=500_312, instance_n=500_365, instance_n=750_164, instance_n=750_168, instance_n=750_205, instance_n=750_224, instance_n=750_310, instance_n=750_320, instance_n=750_323, instance_n=750_9; solo la referencia en ninguno.
- Reparación guiada: certifica solo el brazo en instance_n=1000_152, instance_n=1000_158, instance_n=1000_164, instance_n=1000_166, instance_n=1000_175, instance_n=1000_22, instance_n=1000_222, instance_n=1000_223, instance_n=1000_351, instance_n=1000_441, instance_n=1000_449, instance_n=1000_6, instance_n=1000_8, instance_n=500_163, instance_n=500_232, instance_n=500_302, instance_n=500_312, instance_n=500_314, instance_n=500_322, instance_n=500_323, instance_n=500_365, instance_n=500_7, instance_n=750_11, instance_n=750_14, instance_n=750_16, instance_n=750_164, instance_n=750_168, instance_n=750_205, instance_n=750_224, instance_n=750_24, instance_n=750_301, instance_n=750_310, instance_n=750_320, instance_n=750_323, instance_n=750_63, instance_n=750_9; solo la referencia en ninguno.

## Costo de la reparación

| Brazo | Intentos con tiempo > 0 | Reparaciones aceptadas | Tiempo medio de reparación |
|---|---:|---:|---:|
| Reparación aleatoria | 150 | 30 | 0.299 s |
| Reparación guiada | 150 | 60 | 0.369 s |
