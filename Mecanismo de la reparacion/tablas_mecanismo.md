
## Conjunto: evaluacion (150 pares con brecha 1 en el punto de reparación)

### 1. Cómo certifica cada brazo

| Brazo | Solución en la LB, sin reparación | Solución en la LB, por reparación | Sube la LB hasta la UB | Sin certificar |
|---|---:|---:|---:|---:|
| Original | 79 | 0 | 4 | 67 |
| Inic. ampliada | 81 | 0 | 4 | 65 |
| Aleatoria | 69 | 30 | 4 | 47 |
| Guiada | 55 | 60 | 4 | 31 |

### 2. Qué pasa cuando la reparación se acepta y cuando no

| Brazo | Aceptadas | Certifican | Tiempo mediano (máx.) | Original en esos pares: certifica / mediana | No aceptadas: mismo estado que el original | Δ tiempo mediano (p90) frente al original, ambos certifican |
|---|---:|---:|---|---|---:|---|
| Aleatoria | 30 | 30 | 3,10 s (3,41 s) | 10 / 75,00 s | 120/120 | 0,19 s (0,89 s) |
| Guiada | 60 | 60 | 3,09 s (3,60 s) | 24 / 75,00 s | 90/90 | 0,59 s (0,91 s) |

### 3. Guiada frente a aleatoria

- Aceptadas por ambas: 30; solo por la guiada: 30; solo por la aleatoria: 0.
- La guiada certifica y la aleatoria no: 16 pares; en 16 de ellos solo la guiada aceptó una reparación. Al revés: 0.

| Estrato | Pares | Aceptadas guiada | Aceptadas aleatoria | Guiada gana a aleatoria |
|---|---:|---:|---:|---:|
| 500 · separation-01 | 21 | 3 | 2 | 1 |
| 500 · separation-03 | 36 | 16 | 4 | 5 |
| 750 · separation-01 | 10 | 1 | 0 | 0 |
| 750 · separation-03 | 39 | 20 | 12 | 6 |
| 1000 · separation-01 | 25 | 6 | 2 | 1 |
| 1000 · separation-03 | 19 | 14 | 10 | 3 |

### 4. Resultado de los intentos de vecindario

| Brazo | Intentos | WINDOW_INFEASIBLE | CAPACITY_INFEASIBLE | INFEASIBLE (CP-SAT) | UNKNOWN | BUILD_LIMIT | Solución | Intentos hasta aceptar, mediana |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Aleatoria | 4481 | 50 % | 12 % | 35 % | 2 % | 0 % | 30 | 10 |
| Guiada | 2550 | 45 % | 3 % | 45 % | 4 % | 1 % | 60 | 3 |

### 5. Reparaciones guiadas no aceptadas

| Grupo | Pares | Agotan el presupuesto de 0,75 s | Agotan los 36 intentos | Intentos, mediana | INFEASIBLE | WINDOW_INFEASIBLE | UNKNOWN o BUILD_LIMIT |
|---|---:|---:|---:|---:|---:|---:|---:|
| Certifica igual (BBR) | 59 | 34 | 25 | 26 | 38 % | 56 % | 4 % |
| Sin certificar, clase A | 9 | 8 | 1 | 17 | 55 % | 34 % | 8 % |
| Sin certificar, clase C | 22 | 22 | 0 | 20 | 82 % | 6 % | 10 % |

## Conjunto: diseno (89 pares con brecha 1 en el punto de reparación)

### 1. Cómo certifica cada brazo

| Brazo | Solución en la LB, sin reparación | Solución en la LB, por reparación | Sube la LB hasta la UB | Sin certificar |
|---|---:|---:|---:|---:|
| Original | 44 | 0 | 2 | 43 |
| Inic. ampliada | 45 | 0 | 2 | 42 |
| Aleatoria | 32 | 26 | 2 | 29 |
| Guiada | 25 | 41 | 2 | 21 |

### 2. Qué pasa cuando la reparación se acepta y cuando no

| Brazo | Aceptadas | Certifican | Tiempo mediano (máx.) | Original en esos pares: certifica / mediana | No aceptadas: mismo estado que el original | Δ tiempo mediano (p90) frente al original, ambos certifican |
|---|---:|---:|---|---|---:|---|
| Aleatoria | 26 | 26 | 3,09 s (3,47 s) | 12 / 75,00 s | 63/63 | 0,29 s (0,71 s) |
| Guiada | 41 | 41 | 3,09 s (3,38 s) | 19 / 75,00 s | 48/48 | 0,73 s (0,88 s) |

### 3. Guiada frente a aleatoria

- Aceptadas por ambas: 26; solo por la guiada: 15; solo por la aleatoria: 0.
- La guiada certifica y la aleatoria no: 8 pares; en 8 de ellos solo la guiada aceptó una reparación. Al revés: 0.

| Estrato | Pares | Aceptadas guiada | Aceptadas aleatoria | Guiada gana a aleatoria |
|---|---:|---:|---:|---:|
| 500 · separation-01 | 11 | 3 | 3 | 0 |
| 500 · separation-03 | 17 | 11 | 7 | 1 |
| 750 · separation-01 | 20 | 3 | 1 | 0 |
| 750 · separation-03 | 23 | 16 | 9 | 5 |
| 1000 · separation-01 | 7 | 2 | 1 | 1 |
| 1000 · separation-03 | 11 | 6 | 5 | 1 |

### 4. Resultado de los intentos de vecindario

| Brazo | Intentos | WINDOW_INFEASIBLE | CAPACITY_INFEASIBLE | INFEASIBLE (CP-SAT) | UNKNOWN | BUILD_LIMIT | Solución | Intentos hasta aceptar, mediana |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Aleatoria | 2463 | 42 % | 14 % | 41 % | 1 % | 0 % | 26 | 8 |
| Guiada | 1233 | 29 % | 3 % | 58 % | 5 % | 1 % | 41 | 1 |

### 5. Reparaciones guiadas no aceptadas

| Grupo | Pares | Agotan el presupuesto de 0,75 s | Agotan los 36 intentos | Intentos, mediana | INFEASIBLE | WINDOW_INFEASIBLE | UNKNOWN o BUILD_LIMIT |
|---|---:|---:|---:|---:|---:|---:|---:|
| Certifica igual (BBR) | 27 | 22 | 5 | 17 | 58 % | 33 % | 7 % |
| Sin certificar, clase A | 10 | 10 | 0 | 20 | 87 % | 3 % | 8 % |
| Sin certificar, clase C | 11 | 11 | 0 | 19 | 83 % | 5 % | 8 % |
