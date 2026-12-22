# Reparación frente a PrecPack con la regla de cola

**Fecha:** 22-12-2026 · **Estado:** congelado, sin lanzar

## Pregunta

La regla de lista del experimento 30 mejora la solución inicial de PrecPack en milisegundos. Si PrecPack ya la incluyera, ¿la reparación guiada seguiría certificando más pares con brecha 1–3?

## Pares

Los 248 de la fase 2: 151 de brecha 1 y 97 de brecha 2–3.

- **78 se corren de nuevo** (`lista.csv`): aquellos en que la regla mejora la UB del cribado. En 46 llega a la LB.
- **170 se reutilizan:** la regla no mejora la UB, así que PrecPack recibe la misma solución que antes. Se toman el original de las evaluaciones y la iterativa de la fase 2. No se cuenta el costo de la regla, de unos 0,02 s.

## Brazos (75 s, 24 GiB, 4 procesos, `buildplain`)

| Brazo | En el punto de reparación |
|---|---|
| `regla` (control) | Entrega la solución de la regla si mejora la UB |
| `regla_rep` (método) | Si la regla llega a la LB, la entrega. Si no, reparación iterativa guiada de 0,75 s, sin cambios, desde la solución de PrecPack; entrega la mejor de las dos |

La reparación parte de la solución de PrecPack porque desde la de la regla no cierra pares (experimento 31).

## Análisis prefijado

Método frente a control, certificados a 75 s, por separado en brecha 1 y en brecha 2–3: prueba del signo bilateral con Holm sobre las dos.

- **Se sostiene:** p Holm < 0,05 a favor en las dos.
- **Se sostiene en parte:** solo en una.
- **No se sostiene:** en ninguna.

Descriptivo: familias 0–1 y 0–3, y ΔRMST(75) con intervalo bootstrap por instancia base.

## Lo que ya se sabe (la prueba no es ciega)

Fuera de PrecPack, la regla llega a la LB en 0 de los 37 pares que ganaba la reparación con brecha 1 y en 3 de los 18 con brecha 2–3. Lo que falta saber es cuántos cierra PrecPack por su cuenta partiendo de la solución de la regla. Los pares son los mismos de la fase 2: esto mide la solidez frente a un control más exigente, no es una réplica.

## Prueba de humo

6 pares de diseño, 12 corridas, 0 fallas. Con datos solo reutilizados, `analizar.py` da los certificados de la fase 2.

## Duración

156 corridas; como máximo ~22 min.

```powershell
python -I ejecutar.py --lista lista.csv --work corridas --results resultados.csv --cores 0 2 4 6
python -I analizar.py resultados.csv informe.md
```

Reanudable con el mismo comando. Huellas en `huellas.txt`.
