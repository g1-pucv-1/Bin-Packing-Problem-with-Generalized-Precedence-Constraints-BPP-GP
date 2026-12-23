# Réplica con desfases nuevos: resultados

## Brecha 1

155 pares; 0 con falla. Óptimos discordantes entre brazos: 0.

| Grupo | Pares | Con regla | Con regla y reparación | Solo con reparación | Solo sin ella | p | ΔRMST [IC 95 %] |
|---|---:|---:|---:|---:|---:|---:|---|
| **Total** | 155 | 91 | 134 | 43 | 0 | 2.3e-13 | -23.28 s [-28.45; -18.39] |
| Bases sin brecha 1–3 original | 68 | 41 | 62 | 21 | 0 | 9.5e-07 | -27.20 s [-34.86; -19.43] |
| Bases con brecha 1–3 original | 87 | 50 | 72 | 22 | 0 | 4.8e-07 | -20.23 s [-27.02; -13.78] |
| 500 ítems | 58 | 50 | 52 | 2 | 0 | 0.5 | -5.63 s [-10.55; -1.62] |
| 750 ítems | 62 | 32 | 55 | 23 | 0 | 2.4e-07 | -28.58 s [-37.19; -20.13] |
| 1000 ítems | 35 | 9 | 27 | 18 | 0 | 7.6e-06 | -43.16 s [-53.87; -32.16] |

## Brecha 2–3

136 pares; 0 con falla. Óptimos discordantes entre brazos: 0.

| Grupo | Pares | Con regla | Con regla y reparación | Solo con reparación | Solo sin ella | p | ΔRMST [IC 95 %] |
|---|---:|---:|---:|---:|---:|---:|---|
| **Total** | 136 | 94 | 103 | 9 | 0 | 0.0039 | -4.58 s [-7.60; -1.93] |
| Bases sin brecha 1–3 original | 61 | 48 | 49 | 1 | 0 | 1 | -1.16 s [-3.67; +0.19] |
| Bases con brecha 1–3 original | 75 | 46 | 54 | 8 | 0 | 0.0078 | -7.37 s [-12.43; -2.95] |
| 500 ítems | 47 | 40 | 42 | 2 | 0 | 0.5 | -2.72 s [-7.32; +0.40] |
| 750 ítems | 57 | 34 | 39 | 5 | 0 | 0.062 | -6.35 s [-12.53; -1.33] |
| 1000 ítems | 32 | 20 | 22 | 2 | 0 | 0.5 | -4.16 s [-9.74; -0.28] |

p Holm: brecha 1 4.5e-13 (43 casos decisivos), brecha 2–3 0.0039 (9 casos decisivos).

**Lectura prefijada:** SE CONFIRMA en las dos.

## Notas (posteriores al análisis prefijado)

- Cribado de 1.575 instancias en 16 min y 582 corridas en 66 min; 0 fallas. En ningún par el método termina con peor UB que el control; en 61 termina con mejor.
- **Brecha 1:** el efecto se repite (43–0; en el experimento 32, familia 0–3, 33–0 en 95 pares). También aparece en las bases que antes no tenían brecha 1–3 (21–0).
- **Brecha 2–3:** se confirma, pero con un efecto menor: 9–0 en 136 pares (6,6 %), frente a 14–0 en 96 (14,6 %). Se esperaban unos 20 casos decisivos.
  - De los 9, 8 vienen de bases que ya tenían brecha 1–3 con los desfases originales. En las 61 bases restantes hay un solo caso: ahí no hay evidencia propia.
- Con 500 ítems el control ya cierra casi todo y casi no hay casos decisivos; la ventaja está sobre todo en 750 y 1.000 ítems.
- Los subgrupos son descriptivos, sin corrección por comparaciones múltiples.
- **Límite:** los ítems y los arcos son los de Otto; solo los desfases son nuevos. Cubre la familia 0–3.
