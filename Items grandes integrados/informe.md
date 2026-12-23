# Ítems grandes con PrecPack integrado: resultados

48 pares; 0 sin los tres brazos (excluidos del análisis).

## Brecha final y cierres

| Grupo | Pares | PrecPack: brecha mediana (cerrados) | Cota + haz: brecha mediana (cerrados) | Cota + ventanas: brecha mediana (cerrados) |
|---|---:|---:|---:|---:|
| **Total** | 48 | 14 (0) | 5.5 (0) | 4 (2) |
| Familia 0–1 | 24 | 14.5 (0) | 6.5 (0) | 4.5 (1) |
| Familia 0–3 | 24 | 13.5 (0) | 5 (0) | 4 (1) |
| 500 ítems | 16 | 7 (0) | 3 (0) | 2.5 (2) |
| 750 ítems | 16 | 15 (0) | 7 (0) | 4.5 (0) |
| 1000 ítems | 16 | 20.5 (0) | 10 (0) | 6 (0) |

## Ventanas frente a cada control

| Medida | Control | Menor / igual / mayor | p | Diferencia media [IC 95 %] |
|---|---|---|---:|---|
| **Brecha final (principal)** | PrecPack | 47 / 0 / 1 | 3.5e-13 | -9.77 [-11.94; -7.81] |
| **Brecha final (principal)** | Cota + haz | 38 / 9 / 1 | 1.5e-10 | -2.25 [-2.96; -1.60] |
| UB | PrecPack | 46 / 2 / 0 | 2.8e-14 | -7.85 [-9.48; -6.33] |
| UB | Cota + haz | 38 / 9 / 1 | 1.5e-10 | -2.25 [-2.96; -1.60] |
| LB (mayor es mejor) | PrecPack | 1 / 19 / 28 | 1.1e-07 | +1.92 [+0.94; +3.25] |
| LB (mayor es mejor) | Cota + haz | 0 / 48 / 0 | 1 | +0.00 [+0.00; +0.00] |

p Holm de la medida principal: 7e-13 frente a PrecPack y 1.5e-10 frente al haz.

**Lectura prefijada:** SUPERA A LOS DOS CONTROLES.

Cerrados solo con ventanas y no por PrecPack: 2; al revés: 0. Pico de memoria: 2.4 GiB.

## Lectura complementaria (posterior, descriptiva)

- **Cierres:** 500_252 (0–1) en 271, a los 9 s, y 500_257 (0–3) en 266, a los 6 s. PrecPack terminó en 270..276 y 265..273. Con brecha de 1 o menos quedan 5 pares, frente a 1 de PrecPack y 3 con el haz.
- **Con la misma LB para los tres brazos** (la mejor de cada par), la brecha mediana es 12,5, 5,5 y 4: la mejora no viene solo de la cota.
- **La búsqueda exacta aporta poco después del punto externo:** en 46 pares abiertos, mejora la UB en 1 y la LB en 4 durante los ~64 s restantes.
- **Único par en contra:** 500_476 (0–1). PrecPack llega a 273..274 y las ventanas a 272..274; la diferencia está en la LB.
- **Dónde falta más:** 1.000 ítems (brecha mediana 6) y pares como 750_488 y 750_485, donde las ventanas quedan a 11–16 posiciones de la cota.

## Incidencia

El primer lanzamiento falló en los 48 pares antes de resolver nada (0xC0000139: `precpack.exe` cargó las DLL de Git Bash). Se corrigió la ruta en `lanzar.sh`, que no está entre las huellas, y se relanzó sin cambiar protocolo, lista ni scripts. El registro del fallo está en `registro_fallo_dll.log`.

## Límites

- Una sola corrida por par y brazo, con una semilla. No se midió la variación entre semillas en estos pares.
- La ventaja es de brecha. Los 2 cierres frente a 0 no bastan para afirmar una ventaja en certificados (p = 0,5).
- Límite de 4 GiB por proceso; el pico fue de 2,4 GiB, así que no llegó a actuar.
- Vale para ítems grandes de Otto con 500 a 1.000 ítems y brecha inicial de 4 o más.
