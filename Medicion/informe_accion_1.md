# Tiempo hasta certificado · accion_1_precpack_75s.csv

12 casos × 4 brazos, límite 75 s. Las corridas sin certificado cuentan como censuradas en el límite.

## Por brazo

| Brazo | Certificadas a 5 s | Certificadas a 30 s | Certificadas a 75 s | RMST(75 s) | Media geom. despl. (1 s) |
|---|---:|---:|---:|---:|---:|
| Original | 4/12 | 5/12 | 6/12 | 44.16 s | 21.22 s |
| Inicialización ampliada | 4/12 | 5/12 | 6/12 | 44.44 s | 21.90 s |
| Reparación aleatoria | 4/12 | 5/12 | 6/12 | 44.62 s | 21.33 s |
| Reparación guiada | 6/12 | 7/12 | 8/12 | 32.49 s | 12.64 s |

### 500 ítems · separation-03 (4 casos)

| Brazo | Certificadas a 5 s | Certificadas a 30 s | Certificadas a 75 s | RMST(75 s) | Media geom. despl. (1 s) |
|---|---:|---:|---:|---:|---:|
| Original | 4/4 | 4/4 | 4/4 | 2.18 s | 1.83 s |
| Inicialización ampliada | 4/4 | 4/4 | 4/4 | 2.55 s | 2.06 s |
| Reparación aleatoria | 4/4 | 4/4 | 4/4 | 1.99 s | 1.75 s |
| Reparación guiada | 4/4 | 4/4 | 4/4 | 1.96 s | 1.70 s |

### 750 ítems · separation-03 (4 casos)

| Brazo | Certificadas a 5 s | Certificadas a 30 s | Certificadas a 75 s | RMST(75 s) | Media geom. despl. (1 s) |
|---|---:|---:|---:|---:|---:|
| Original | 0/4 | 1/4 | 1/4 | 61.90 s | 55.72 s |
| Inicialización ampliada | 0/4 | 1/4 | 1/4 | 62.04 s | 56.06 s |
| Reparación aleatoria | 0/4 | 1/4 | 1/4 | 62.64 s | 57.44 s |
| Reparación guiada | 1/4 | 2/4 | 2/4 | 44.44 s | 27.24 s |

### 1000 ítems · separation-03 (4 casos)

| Brazo | Certificadas a 5 s | Certificadas a 30 s | Certificadas a 75 s | RMST(75 s) | Media geom. despl. (1 s) |
|---|---:|---:|---:|---:|---:|
| Original | 0/4 | 0/4 | 1/4 | 68.42 s | 67.33 s |
| Inicialización ampliada | 0/4 | 0/4 | 1/4 | 68.73 s | 67.76 s |
| Reparación aleatoria | 0/4 | 0/4 | 1/4 | 69.22 s | 68.41 s |
| Reparación guiada | 1/4 | 1/4 | 2/4 | 51.08 s | 32.34 s |

## Comparación pareada frente a Original

| Brazo | Solo el brazo certifica | Solo la referencia certifica | Prueba del signo (p) | Ambos certifican: Δ mediana | Ninguno | Δ RMST medio [IC 95 % por base] |
|---|---:|---:|---:|---:|---:|---|
| Inicialización ampliada | 0 | 0 | 1.000 | +0.68 s | 6 | +0.28 s [+0.06; +0.53] |
| Reparación aleatoria | 0 | 0 | 1.000 | +0.13 s | 6 | +0.45 s [-0.14; +1.23] |
| Reparación guiada | 2 | 0 | 0.500 | +0.02 s | 4 | -11.67 s [-29.66; +0.57] |

Δ negativo significa que el brazo certifica antes que la referencia.

- Reparación guiada: certifica solo el brazo en instance_n=1000_369, instance_n=750_23; solo la referencia en ninguno.

## Costo de la reparación

| Brazo | Intentos con tiempo > 0 | Reparaciones aceptadas | Tiempo medio de reparación |
|---|---:|---:|---:|
| Reparación aleatoria | 10 | 3 | 0.372 s |
| Reparación guiada | 10 | 4 | 0.341 s |

## Avisos

- instance_n=750_23 separation-03 random: 76.16 s supera el límite de 75 s
