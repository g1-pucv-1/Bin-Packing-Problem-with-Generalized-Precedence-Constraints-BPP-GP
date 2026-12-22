# Fase B: resultados

Generado por `analizar_fase_b.py` con el análisis prefijado de `PROTOCOLO.md`.

## B1. CP-SAT sobre el modelo completo con más presupuesto

Pares: 2. Incumbente igual al de la fase 2 (LB y UB): 2 de 2.

| Grupo | Pares | Llegan a la LB a 0,75 / 5 / 20 s |
|---|---:|---|
| Método ganaba, 0–3 (principal) | 2 | 0 / 0 / 0 |
| Método ganaba, 0–1 | 0 | 0 / 0 / 0 |
| Global ganaba | 0 | 0 / 0 / 0 |

**Lectura prefijada (principal, 0 de 2 = 0% a 20 s):** el modelo completo no alcanza al método ni con 20 s en la mayoría de los pares: el vecindario guiado no es solo una cuestión de presupuesto.

Estados de CP-SAT: {'UNKNOWN:1': 2}.

## B3. Réplica fuera de la muestra (250 ítems, familia 0–3)

Pares con brecha 1–3 en el cribado y los tres brazos: 2.
Certificados a 75 s: método 2, original 2, iterativa aleatoria 2.

| Control | Solo método | Solo control | p | p Holm | ΔRMST [IC 95 %] |
|---|---:|---:|---:|---:|---|
| original | 0 | 0 | 1 | 1 | +0.04 s [-0.11; +0.19] |
| iterativa aleatoria | 0 | 0 | 1 | 1 | +0.01 s [-0.14; +0.16] |

**Lectura prefijada:** potencia insuficiente (menos de 6 casos decisivos en alguna comparación): se informa como descriptivo.
