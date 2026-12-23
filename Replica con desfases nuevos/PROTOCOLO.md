# Réplica con desfases nuevos (familia 0–3)

**Fecha:** 22-12-2026 · **Estado:** congelado, sin lanzar

## Pregunta

En instancias que nadie ha corrido, ¿la reparación guiada certifica más pares con brecha 1–3 que PrecPack con la regla de cola? El método y el control quedan como en el experimento 32; no se ajusta nada.

## Instancias

`revision.md` explica por qué hacen falta: no quedan pares originales sin usar, y los originales comparten la secuencia de desfases.

- 1.575 instancias (`generar.py`): los ítems y arcos de Otto de 500, 750 y 1.000 ítems, con cada desfase sorteado uniforme en {0, 1, 2, 3} y una semilla propia por instancia.
- Se generaron antes de congelar y no se corrió ninguna. Huella del conjunto en `huella_instancias.txt`.
- El piloto de 100 bases usó otras semillas; sus desfases no aparecen aquí.

## Procedimiento (`lanzar.sh`, en serie)

1. **Cribado** de las 1.575 con `cribar_brecha.py`: brecha inicial de PrecPack.
2. **Selección** (`seleccionar.py`): todos los pares con brecha 1, 2 o 3, sin sorteo ni reemplazos.
3. **Evaluación** (`evaluar.py`), 75 s, 24 GiB, 4 procesos, `buildplain`, dos brazos:
   - `regla` (control): PrecPack recibe la solución de la regla si mejora la suya.
   - `regla_rep` (método): si la regla llega a la LB, se entrega; si no, reparación guiada de 0,75 s desde la solución de PrecPack, y se entrega la mejor.
4. **Análisis** (`analizar.py`).

## Análisis prefijado

Certificados a 75 s, método frente a control, por separado en brecha 1 y en brecha 2–3: prueba del signo bilateral, con Holm sobre las dos. Hay un solo par por base.

- **Se confirma:** p Holm < 0,05 a favor en las dos.
- **Se confirma en parte:** a favor en una sola.
- **En contra:** p Holm < 0,05 en contra en alguna.
- **No se confirma:** el resto. Con menos de 7 casos decisivos en una comparación se informa además potencia insuficiente en ella.

Descriptivo: ΔRMST(75) con intervalo bootstrap; por tamaño; y por si la base tenía o no brecha 1–3 con los desfases originales. Los pares con falla se cuentan y se excluyen, sin reemplazo.

## Expectativa

Unos 290 a 425 pares, y cerca de 50 y 20 casos decisivos, si se repiten las proporciones del experimento 32.

## Límites

- Los ítems y los arcos ya se usaron: solo los desfases son nuevos.
- Cubre solo la familia 0–3.

## Prueba de humo

6 pares del piloto, 12 corridas de 30 s, 0 fallas.

## Duración

Cribado, unos 18 min. Evaluación, entre 50 y 90 min según cuántos pares salgan. **Total: entre 1 h 10 min y 1 h 50 min.**

```bash
bash lanzar.sh
```

Reanudable con el mismo comando. Huellas en `huellas.txt`.
