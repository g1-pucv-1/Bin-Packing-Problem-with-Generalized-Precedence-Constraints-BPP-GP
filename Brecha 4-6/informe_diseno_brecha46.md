# Tiempo hasta certificado · resultados_diseno_brecha46.csv

53 casos × 2 brazos, límite 75 s. Las corridas sin certificado cuentan como censuradas en el límite.

## Por brazo

| Brazo | Certificadas a 5 s | Certificadas a 30 s | Certificadas a 75 s | RMST(75 s) | Media geom. despl. (1 s) |
|---|---:|---:|---:|---:|---:|
| Original | 5/53 | 18/53 | 31/53 | 47.62 s | 36.25 s |
| Reparación iterativa | 4/53 | 21/53 | 33/53 | 45.52 s | 34.29 s |

### 500 ítems · separation-01 (3 casos)

| Brazo | Certificadas a 5 s | Certificadas a 30 s | Certificadas a 75 s | RMST(75 s) | Media geom. despl. (1 s) |
|---|---:|---:|---:|---:|---:|
| Original | 3/3 | 3/3 | 3/3 | 3.67 s | 3.58 s |
| Reparación iterativa | 2/3 | 3/3 | 3/3 | 4.34 s | 4.28 s |

### 500 ítems · separation-03 (12 casos)

| Brazo | Certificadas a 5 s | Certificadas a 30 s | Certificadas a 75 s | RMST(75 s) | Media geom. despl. (1 s) |
|---|---:|---:|---:|---:|---:|
| Original | 1/12 | 3/12 | 7/12 | 50.09 s | 39.93 s |
| Reparación iterativa | 1/12 | 4/12 | 9/12 | 42.41 s | 32.74 s |

### 750 ítems · separation-03 (20 casos)

| Brazo | Certificadas a 5 s | Certificadas a 30 s | Certificadas a 75 s | RMST(75 s) | Media geom. despl. (1 s) |
|---|---:|---:|---:|---:|---:|
| Original | 1/20 | 9/20 | 12/20 | 45.67 s | 35.90 s |
| Reparación iterativa | 1/20 | 10/20 | 12/20 | 45.08 s | 34.94 s |

### 1000 ítems · separation-03 (18 casos)

| Brazo | Certificadas a 5 s | Certificadas a 30 s | Certificadas a 75 s | RMST(75 s) | Media geom. despl. (1 s) |
|---|---:|---:|---:|---:|---:|
| Original | 0/18 | 3/18 | 9/18 | 55.46 s | 49.16 s |
| Reparación iterativa | 0/18 | 4/18 | 9/18 | 54.94 s | 47.90 s |

## Comparación pareada frente a Original

| Brazo | Solo el brazo certifica | Solo la referencia certifica | Prueba del signo (p) | Ambos certifican: Δ mediana | Ninguno | Δ RMST medio [IC 95 % por base] |
|---|---:|---:|---:|---:|---:|---|
| Reparación iterativa | 2 | 0 | 0.500 | +0.34 s | 20 | -2.11 s [-5.25; -0.05] |

Δ negativo significa que el brazo certifica antes que la referencia.

- Reparación iterativa: certifica solo el brazo en instance_n=500_291, instance_n=500_8; solo la referencia en ninguno.

## Costo de la reparación

| Brazo | Intentos con tiempo > 0 | Reparaciones aceptadas | Tiempo medio de reparación |
|---|---:|---:|---:|
| Reparación iterativa | 53 | 41 | 0.726 s |
