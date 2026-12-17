# Tiempo hasta certificado · resultados_diseno.csv

60 casos × 4 brazos, límite 75 s. Las corridas sin certificado cuentan como censuradas en el límite.

## Por brazo

| Brazo | Certificadas a 5 s | Certificadas a 30 s | Certificadas a 75 s | RMST(75 s) | Media geom. despl. (1 s) |
|---|---:|---:|---:|---:|---:|
| Original | 29/60 | 31/60 | 31/60 | 37.40 s | 10.96 s |
| Inicialización ampliada | 29/60 | 31/60 | 31/60 | 37.45 s | 11.05 s |
| Reparación aleatoria | 30/60 | 32/60 | 32/60 | 36.20 s | 10.39 s |
| Reparación guiada | 30/60 | 32/60 | 32/60 | 36.21 s | 10.41 s |

### 500 ítems · separation-01 (10 casos)

| Brazo | Certificadas a 5 s | Certificadas a 30 s | Certificadas a 75 s | RMST(75 s) | Media geom. despl. (1 s) |
|---|---:|---:|---:|---:|---:|
| Original | 6/10 | 6/10 | 6/10 | 30.52 s | 6.29 s |
| Inicialización ampliada | 6/10 | 6/10 | 6/10 | 30.59 s | 6.37 s |
| Reparación aleatoria | 6/10 | 6/10 | 6/10 | 30.52 s | 6.29 s |
| Reparación guiada | 6/10 | 6/10 | 6/10 | 30.53 s | 6.30 s |

### 500 ítems · separation-03 (10 casos)

| Brazo | Certificadas a 5 s | Certificadas a 30 s | Certificadas a 75 s | RMST(75 s) | Media geom. despl. (1 s) |
|---|---:|---:|---:|---:|---:|
| Original | 5/10 | 6/10 | 6/10 | 32.11 s | 7.93 s |
| Inicialización ampliada | 5/10 | 6/10 | 6/10 | 32.17 s | 7.93 s |
| Reparación aleatoria | 5/10 | 6/10 | 6/10 | 32.12 s | 7.93 s |
| Reparación guiada | 5/10 | 6/10 | 6/10 | 32.10 s | 7.92 s |

### 750 ítems · separation-01 (10 casos)

| Brazo | Certificadas a 5 s | Certificadas a 30 s | Certificadas a 75 s | RMST(75 s) | Media geom. despl. (1 s) |
|---|---:|---:|---:|---:|---:|
| Original | 6/10 | 7/10 | 7/10 | 24.80 s | 5.32 s |
| Inicialización ampliada | 6/10 | 7/10 | 7/10 | 24.81 s | 5.35 s |
| Reparación aleatoria | 6/10 | 7/10 | 7/10 | 24.77 s | 5.31 s |
| Reparación guiada | 6/10 | 7/10 | 7/10 | 24.88 s | 5.35 s |

### 750 ítems · separation-03 (10 casos)

| Brazo | Certificadas a 5 s | Certificadas a 30 s | Certificadas a 75 s | RMST(75 s) | Media geom. despl. (1 s) |
|---|---:|---:|---:|---:|---:|
| Original | 4/10 | 4/10 | 4/10 | 45.96 s | 20.08 s |
| Inicialización ampliada | 4/10 | 4/10 | 4/10 | 46.12 s | 20.72 s |
| Reparación aleatoria | 5/10 | 5/10 | 5/10 | 38.78 s | 14.76 s |
| Reparación guiada | 5/10 | 5/10 | 5/10 | 38.78 s | 14.76 s |

### 1000 ítems · separation-01 (10 casos)

| Brazo | Certificadas a 5 s | Certificadas a 30 s | Certificadas a 75 s | RMST(75 s) | Media geom. despl. (1 s) |
|---|---:|---:|---:|---:|---:|
| Original | 5/10 | 5/10 | 5/10 | 38.17 s | 12.18 s |
| Inicialización ampliada | 5/10 | 5/10 | 5/10 | 38.17 s | 12.17 s |
| Reparación aleatoria | 5/10 | 5/10 | 5/10 | 38.17 s | 12.20 s |
| Reparación guiada | 5/10 | 5/10 | 5/10 | 38.18 s | 12.20 s |

### 1000 ítems · separation-03 (10 casos)

| Brazo | Certificadas a 5 s | Certificadas a 30 s | Certificadas a 75 s | RMST(75 s) | Media geom. despl. (1 s) |
|---|---:|---:|---:|---:|---:|
| Original | 3/10 | 3/10 | 3/10 | 52.82 s | 24.54 s |
| Inicialización ampliada | 3/10 | 3/10 | 3/10 | 52.83 s | 24.59 s |
| Reparación aleatoria | 3/10 | 3/10 | 3/10 | 52.83 s | 24.61 s |
| Reparación guiada | 3/10 | 3/10 | 3/10 | 52.83 s | 24.60 s |

## Comparación pareada frente a Original

| Brazo | Solo el brazo certifica | Solo la referencia certifica | Prueba del signo (p) | Ambos certifican: Δ mediana | Ninguno | Δ RMST medio [IC 95 % por base] |
|---|---:|---:|---:|---:|---:|---|
| Inicialización ampliada | 0 | 0 | 1.000 | -0.00 s | 29 | +0.05 s [+0.01; +0.10] |
| Reparación aleatoria | 1 | 0 | 1.000 | +0.00 s | 28 | -1.20 s [-3.60; +0.01] |
| Reparación guiada | 1 | 0 | 1.000 | +0.00 s | 28 | -1.18 s [-3.60; +0.04] |

Δ negativo significa que el brazo certifica antes que la referencia.

- Reparación aleatoria: certifica solo el brazo en instance_n=750_155; solo la referencia en ninguno.
- Reparación guiada: certifica solo el brazo en instance_n=750_155; solo la referencia en ninguno.

## Costo de la reparación

| Brazo | Intentos con tiempo > 0 | Reparaciones aceptadas | Tiempo medio de reparación |
|---|---:|---:|---:|
| Reparación aleatoria | 34 | 18 | 0.246 s |
| Reparación guiada | 34 | 18 | 0.353 s |

## Ruido: original repetido

24 casos con dos corridas del original. Certificado distinto entre repeticiones: 0.
Con ambos certificados (11 casos), |Δ| mediana 0.01 s y máxima 0.66 s.
