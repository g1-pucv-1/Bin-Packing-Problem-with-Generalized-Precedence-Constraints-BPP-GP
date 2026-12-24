# BM-ILS como control de la expulsión: resultados

96 pares; 0 sin los cuatro brazos (excluidos).

| Grupo | Pares | PrecPack: cerrados / brecha mediana | Cotas + haz: cerrados / brecha mediana | Cotas + BM-ILS: cerrados / brecha mediana | Cotas + expulsión: cerrados / brecha mediana |
|---|---:|---:|---:|---:|---:|
| **Total** | 96 | 0 / 14 | 2 / 5 | 7 / 3 | 22 / 2 |
| Familia 0–1 | 48 | 0 / 13 | 1 / 5 | 2 / 3 | 9 / 1 |
| Familia 0–3 | 48 | 0 / 16 | 1 / 5 | 5 / 3 | 13 / 2 |
| 500 ítems | 32 | 0 / 8 | 2 / 2 | 6 / 2 | 10 / 1 |
| 750 ítems | 32 | 0 / 14.5 | 0 / 5 | 1 / 3 | 9 / 2 |
| 1000 ítems | 32 | 0 / 25 | 0 / 8.5 | 0 / 5 | 3 / 3 |

## Confirmatorio: expulsión frente a BM-ILS (Holm sobre las dos)

| Medida | A favor / en contra | p | p Holm | Diferencia [IC 95 %] |
|---|---:|---:|---:|---|
| Certificados a 75 s | 15 / 0 | 6.1e-05 | 6.1e-05 | ΔRMST -9.56 s [-14.15; -5.36] |
| Brecha final | 72 / 1 (23 iguales) | 1.6e-20 | 3.1e-20 | media -1.45 [-1.73; -1.18] |

**Lectura prefijada, certificados:** GANA LA EXPULSIÓN.

**Lectura prefijada, brecha:** GANA LA EXPULSIÓN.

## Descriptivo

| BM-ILS frente a | UB menor / igual / mayor | Brecha menor / igual / mayor |
|---|---|---|
| PrecPack | 91 / 4 / 1 | 95 / 1 / 0 |
| Cotas + haz | 69 / 19 / 8 | 69 / 19 / 8 |

## Verificación posterior (no prefijada)

- 96 corridas, 0 fallas, huellas correctas.
- Los 7 certificados de BM-ILS se comprobaron con `../Expulsion integrada/verificar.py` (`verificacion.txt`). La expulsión también cierra esos 7 pares, y otros 15.
- La LB final es idéntica en los dos brazos en los 96 pares: la diferencia viene solo de la búsqueda.
- La expulsión usa menos posiciones en 72 pares, las mismas en 23 y una más en uno (750_275, 0–1).

## Límites

- BM-ILS es una versión propia, no el código de los autores. En ítems grandes reproduce las brechas publicadas, pero no se ajustó a este equipo ni a 30 s.
- Una semilla, 75 s, y solo pares con brecha inicial ≥ 4 y 500 ítems o más.
- Los pares son los del experimento 38, donde el resultado de la expulsión ya se conocía.
