# Diagnóstico de brecha ≥ 4

42 pares. Estados de la etapa 1: {'MEMORY_LIMIT': 22, 'OPTIMAL': 16, 'TIME_LIMIT': 4} 

| Familia | Banda | Pares | Brecha inicial, mediana | ΔLB mediana | ΔUB mediana | Brecha final, mediana | Cierre por LB | Cierre por UB | Abierto | Certifican | Óptimo = LB0 | CP-SAT mejora la UB |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0–1 | 4-9 | 7 | 9 | 3.0 | 6.0 | 0.0 | 0,33 | 0,67 | 0,00 | 7 | 1 | 0 |
| 0–1 | 10-29 | 7 | 25 | 3.0 | 12.0 | 6.0 | 0,20 | 0,52 | 0,24 | 2 | 0 | 0 |
| 0–1 | 30+ | 7 | 36 | 8.0 | 14.0 | 13.0 | 0,24 | 0,39 | 0,38 | 1 | 0 | 2 |
| 0–3 | 4-9 | 7 | 8 | 0.0 | 7.0 | 0.0 | 0,00 | 1,00 | 0,00 | 7 | 4 | 1 |
| 0–3 | 10-29 | 7 | 19 | 2.0 | 8.0 | 7.0 | 0,18 | 0,41 | 0,38 | 0 | 0 | 1 |
| 0–3 | 30+ | 7 | 50 | 13.0 | 18.0 | 20.0 | 0,25 | 0,37 | 0,38 | 0 | 0 | 0 |
| 0–1 | todas | 21 | 25 | 4.0 | 10.0 | 6.0 | 0,24 | 0,46 | 0,21 | 10 | 1 | 2 |
| 0–3 | todas | 21 | 19 | 2.0 | 9.0 | 6.0 | 0,17 | 0,48 | 0,27 | 7 | 4 | 2 |
| todas | todas | 42 | 25 | 4.0 | 9.0 | 6.0 | 0,20 | 0,46 | 0,22 | 17 | 5 | 4 |

## Lectura prefijada (por familia)

- 0–1: cierre mediano por LB 0,24, por UB 0,46; la UB cierra más que la LB en 15/21 pares → **MIXTO: ninguna de las dos reglas se cumple**.
- 0–3: cierre mediano por LB 0,17, por UB 0,48; la UB cierra más que la LB en 18/21 pares → **MIXTO: ninguna de las dos reglas se cumple**.
