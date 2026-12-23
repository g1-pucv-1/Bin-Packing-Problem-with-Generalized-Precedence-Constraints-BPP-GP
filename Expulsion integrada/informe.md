# Expulsión integrada en PrecPack: resultados

96 pares; 0 sin los tres brazos (excluidos del análisis).

| Grupo | Pares | PrecPack: cerrados / brecha mediana | Cotas + haz: cerrados / brecha mediana | Cotas + expulsión: cerrados / brecha mediana |
|---|---:|---:|---:|---:|
| **Total** | 96 | 0 / 14 | 2 / 5 | 22 / 2 |
| Familia 0–1 | 48 | 0 / 13 | 1 / 5 | 9 / 1 |
| Familia 0–3 | 48 | 0 / 16 | 1 / 5 | 13 / 2 |
| 500 ítems | 32 | 0 / 8 | 2 / 2 | 10 / 1 |
| 750 ítems | 32 | 0 / 14.5 | 0 / 5 | 9 / 2 |
| 1000 ítems | 32 | 0 / 25 | 0 / 8.5 | 3 / 3 |

## Comparaciones confirmatorias (Holm sobre las cuatro)

| Medida | Control | A favor / en contra | p | p Holm | Diferencia [IC 95 %] |
|---|---|---:|---:|---:|---|
| Certificados a 75 s | PrecPack | 22 / 0 | 4.8e-07 | 9.5e-07 | ΔRMST -14.32 s [-19.84; -9.03] |
| Brecha final | PrecPack | 96 / 0 | 2.5e-29 | 1e-28 | media -12.79 [-14.25; -11.38] |
| Certificados a 75 s | Cotas + haz | 21 / 1 | 1.1e-05 | 1.1e-05 | ΔRMST -13.02 s [-18.56; -7.74] |
| Brecha final | Cotas + haz | 86 / 2 | 2.5e-23 | 7.6e-23 | media -3.33 [-3.86; -2.82] |

**Lectura prefijada, certificados:** SUPERA A LOS DOS CONTROLES.

**Lectura prefijada, brecha:** SUPERA A LOS DOS CONTROLES.

## Descriptivo

| Medida | Control | Menor / igual / mayor | Diferencia media [IC 95 %] |
|---|---|---|---|
| UB | PrecPack | 95 / 0 / 1 | -10.96 [-12.43; -9.53] |
| UB | Cotas + haz | 86 / 8 / 2 | -3.33 [-3.86; -2.82] |
| LB (mayor es mejor) | PrecPack | 0 / 23 / 73 | +1.83 [+1.36; +2.38] |
| LB (mayor es mejor) | Cotas + haz | 0 / 96 / 0 | +0.00 [+0.00; +0.00] |

Pico de memoria: 2.7 GiB.

## Verificación posterior (no prefijada)

- Huellas correctas antes y después; 288 corridas, 0 fallas.
- Los 24 certificados (22 del método y 2 del haz) se comprobaron aparte: factibilidad de la solución y cota con un testigo entero. 23 con el testigo de emparejamiento (`verificar.py`) y 750_344 (0–1) con el dual del LP y CP-SAT (`verificar_344.py`).
- El método tiene brecha menor que PrecPack en los 96 pares. Frente al haz pierde en dos: 500_117 (0–1), 4 contra 3, y 500_341 (0–3), 1 contra 0; este último es el único par que cierra el haz y no el método.
- La LB final es idéntica en los dos brazos con cotas: la ventaja sobre el haz viene solo de la búsqueda.

## Límites

- Una semilla, 75 s y una población concreta: pares Otto con 500 ítems o más y brecha inicial de 4 o más.
- La expulsión usa hasta 30 de los 75 s; no se midió otra duración ni un PrecPack con más tiempo.
- El mecanismo de expulsión viene del ruteo de vehículos; falta revisar la novedad en este problema.
