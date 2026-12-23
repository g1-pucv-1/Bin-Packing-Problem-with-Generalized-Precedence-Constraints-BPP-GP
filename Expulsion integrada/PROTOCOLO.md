# Cota por masa dual y expulsión integradas en PrecPack (ítems grandes)

**Fecha:** 23-12-2026 · **Estado:** congelado, sin lanzar (experimento 38)

## Pregunta

En pares con ítems grandes, ¿PrecPack con las cotas nuevas y la búsqueda por expulsión certifica más óptimos y termina con menos brecha que PrecPack solo, en el mismo tiempo total? ¿Aporta la expulsión algo más que una búsqueda simple (haz) con las mismas cotas y el mismo tiempo?

## Pares

96 pares nuevos (`lista.csv`): 16 por familia (0–1, 0–3) y tamaño (500, 750, 1.000), con brecha inicial de 4 o más, sorteados con semilla fija (`seleccionar.py`).

- Las 96 bases son distintas entre sí. Se excluyen, en las dos familias, las bases de ajuste, las de comprobación y las 48 del experimento 35.
- En estos pares solo se ha calculado antes la cota de emparejamiento (experimento 27). Ninguna búsqueda se ha corrido en ellos.

## Brazos (75 s, 1 núcleo por proceso, 4 procesos, límite de 4 GiB)

| Brazo | Al terminar la inicialización de PrecPack |
|---|---|
| `original` | Nada |
| `haz` | Cotas y haz, hasta 30 s |
| `expulsion` (método) | Cotas, 0,5 s de haz y expulsión, hasta 30 s |

- En `haz` y `expulsion`: primero la cota de emparejamiento; después la búsqueda, que se detiene si llega a esa cota; y, si el par sigue abierto, la cota por masa dual (hasta unos 10 s). Las dos búsquedas usan la semilla 1 y parten de la solución de PrecPack si es mejor que la del haz.
- Todo corre dentro del reloj de PrecPack. Después sigue su búsqueda exacta con la mejor LB y la mejor UB.
- Los parámetros de la expulsión son los del experimento 37. El tiempo pasa de 8 a 30 s porque PrecPack casi no mejora después del punto externo (experimento 35); se decidió antes de ver estos pares.
- Mismo binario en los tres brazos (`parche/precpack_cota_externa.patch`). El límite de 4 GiB protege el equipo de 16 GB.
- Toda solución se revisa con `Instance.validate`, y el análisis se detiene si la cota de un brazo supera la solución de otro.

## Análisis prefijado

Método frente a cada control, con dos medidas: **certificados a 75 s** y **brecha final** (UB − LB de cada brazo). Prueba del signo bilateral, con Holm sobre las cuatro comparaciones. Una lectura por medida:

- **Supera a los dos controles:** p Holm < 0,05 a favor en las dos.
- **Supera a PrecPack, no al haz:** la ganancia viene de las cotas o del tiempo extra de búsqueda, no de la expulsión.
- **Solo supera al haz**, o **no supera a ninguno**.

**Descriptivo:** familia, tamaño, UB y LB por separado, ΔRMST(75) e intervalos bootstrap. Los pares sin los tres brazos se excluyen y se informan.

## Lo que se espera

En pares ya usados, la expulsión cerró cerca del 12 % (6 de 48) y PrecPack ninguno. Con esa tasa se esperan unos 12 cierres. Hacen falta 7 a favor y 0 en contra para que los certificados sean significativos si las comparaciones de brecha también lo son; la probabilidad de llegar a 7 es alta con esa tasa (0,96) y menor si es del 8 % (0,66). Se espera que pierda en algunos pares con precedencias fuertes.

## Prueba de humo

4 pares de ajuste, 12 corridas con límite de 45 s, 0 fallas (`prueba_humo/`).

## Duración

288 corridas; como máximo ~92 min.

```bash
bash lanzar.sh
```

Reanudable con el mismo comando. Huellas en `huellas.txt`.
