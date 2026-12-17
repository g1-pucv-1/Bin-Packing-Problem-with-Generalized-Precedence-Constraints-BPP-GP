# Tiempo hasta certificado · resultados_diseno_brecha1.csv

92 casos × 4 brazos, límite 75 s. Las corridas sin certificado cuentan como censuradas en el límite.

## Por brazo

| Brazo | Certificadas a 5 s | Certificadas a 30 s | Certificadas a 75 s | RMST(75 s) | Media geom. despl. (1 s) |
|---|---:|---:|---:|---:|---:|
| Original | 22/92 | 44/92 | 49/92 | 41.81 s | 22.96 s |
| Inicialización ampliada | 20/92 | 45/92 | 50/92 | 41.26 s | 22.87 s |
| Reparación aleatoria | 42/92 | 59/92 | 63/92 | 29.88 s | 13.04 s |
| Reparación guiada | 55/92 | 68/92 | 71/92 | 22.69 s | 9.06 s |

### 500 ítems · separation-01 (11 casos)

| Brazo | Certificadas a 5 s | Certificadas a 30 s | Certificadas a 75 s | RMST(75 s) | Media geom. despl. (1 s) |
|---|---:|---:|---:|---:|---:|
| Original | 5/11 | 5/11 | 6/11 | 40.28 s | 20.30 s |
| Inicialización ampliada | 3/11 | 5/11 | 6/11 | 41.51 s | 22.04 s |
| Reparación aleatoria | 6/11 | 7/11 | 7/11 | 29.73 s | 12.10 s |
| Reparación guiada | 5/11 | 7/11 | 7/11 | 29.90 s | 12.49 s |

### 500 ítems · separation-03 (17 casos)

| Brazo | Certificadas a 5 s | Certificadas a 30 s | Certificadas a 75 s | RMST(75 s) | Media geom. despl. (1 s) |
|---|---:|---:|---:|---:|---:|
| Original | 9/17 | 12/17 | 13/17 | 24.43 s | 11.10 s |
| Inicialización ampliada | 8/17 | 12/17 | 13/17 | 24.94 s | 12.24 s |
| Reparación aleatoria | 12/17 | 14/17 | 15/17 | 15.71 s | 7.16 s |
| Reparación guiada | 15/17 | 15/17 | 16/17 | 10.31 s | 5.01 s |

### 750 ítems · separation-01 (20 casos)

| Brazo | Certificadas a 5 s | Certificadas a 30 s | Certificadas a 75 s | RMST(75 s) | Media geom. despl. (1 s) |
|---|---:|---:|---:|---:|---:|
| Original | 0/20 | 13/20 | 14/20 | 32.81 s | 19.55 s |
| Inicialización ampliada | 0/20 | 13/20 | 14/20 | 33.33 s | 20.63 s |
| Reparación aleatoria | 1/20 | 13/20 | 14/20 | 32.92 s | 19.50 s |
| Reparación guiada | 3/20 | 13/20 | 14/20 | 32.65 s | 18.39 s |

### 750 ítems · separation-03 (25 casos)

| Brazo | Certificadas a 5 s | Certificadas a 30 s | Certificadas a 75 s | RMST(75 s) | Media geom. despl. (1 s) |
|---|---:|---:|---:|---:|---:|
| Original | 7/25 | 10/25 | 11/25 | 46.28 s | 24.08 s |
| Inicialización ampliada | 6/25 | 10/25 | 11/25 | 46.52 s | 24.76 s |
| Reparación aleatoria | 16/25 | 17/25 | 18/25 | 25.64 s | 9.27 s |
| Reparación guiada | 23/25 | 23/25 | 23/25 | 8.69 s | 3.85 s |

### 1000 ítems · separation-01 (8 casos)

| Brazo | Certificadas a 5 s | Certificadas a 30 s | Certificadas a 75 s | RMST(75 s) | Media geom. despl. (1 s) |
|---|---:|---:|---:|---:|---:|
| Original | 1/8 | 1/8 | 2/8 | 64.72 s | 50.75 s |
| Inicialización ampliada | 1/8 | 1/8 | 2/8 | 64.80 s | 50.78 s |
| Reparación aleatoria | 2/8 | 2/8 | 3/8 | 56.15 s | 35.21 s |
| Reparación guiada | 3/8 | 3/8 | 4/8 | 47.32 s | 24.18 s |

### 1000 ítems · separation-03 (11 casos)

| Brazo | Certificadas a 5 s | Certificadas a 30 s | Certificadas a 75 s | RMST(75 s) | Media geom. despl. (1 s) |
|---|---:|---:|---:|---:|---:|
| Original | 0/11 | 3/11 | 3/11 | 59.78 s | 51.66 s |
| Inicialización ampliada | 2/11 | 4/11 | 4/11 | 51.62 s | 34.29 s |
| Reparación aleatoria | 5/11 | 6/11 | 6/11 | 36.95 s | 16.81 s |
| Reparación guiada | 6/11 | 7/11 | 7/11 | 30.40 s | 12.51 s |

## Comparación pareada frente a Original

| Brazo | Solo el brazo certifica | Solo la referencia certifica | Prueba del signo (p) | Ambos certifican: Δ mediana | Ninguno | Δ RMST medio [IC 95 % por base] |
|---|---:|---:|---:|---:|---:|---|
| Inicialización ampliada | 1 | 0 | 1.000 | +0.74 s | 42 | -0.55 s [-2.51; +0.56] |
| Reparación aleatoria | 14 | 0 | 0.000 | +0.19 s | 29 | -11.93 s [-17.46; -6.80] |
| Reparación guiada | 22 | 0 | 0.000 | +0.02 s | 21 | -19.12 s [-25.57; -13.05] |

Δ negativo significa que el brazo certifica antes que la referencia.

- Inicialización ampliada: certifica solo el brazo en instance_n=1000_23; solo la referencia en ninguno.
- Reparación aleatoria: certifica solo el brazo en instance_n=1000_146, instance_n=1000_151, instance_n=1000_23, instance_n=1000_369, instance_n=500_167, instance_n=500_172, instance_n=500_235, instance_n=750_155, instance_n=750_17, instance_n=750_170, instance_n=750_22, instance_n=750_303, instance_n=750_316, instance_n=750_366; solo la referencia en ninguno.
- Reparación guiada: certifica solo el brazo en instance_n=1000_146, instance_n=1000_151, instance_n=1000_160, instance_n=1000_173, instance_n=1000_23, instance_n=1000_369, instance_n=500_158, instance_n=500_167, instance_n=500_172, instance_n=500_235, instance_n=750_15, instance_n=750_151, instance_n=750_155, instance_n=750_17, instance_n=750_170, instance_n=750_2, instance_n=750_209, instance_n=750_22, instance_n=750_23, instance_n=750_303, instance_n=750_316, instance_n=750_366; solo la referencia en ninguno.

## Costo de la reparación

| Brazo | Intentos con tiempo > 0 | Reparaciones aceptadas | Tiempo medio de reparación |
|---|---:|---:|---:|
| Reparación aleatoria | 89 | 26 | 0.284 s |
| Reparación guiada | 89 | 41 | 0.390 s |
