# Fase B: resultados

Generado por `analizar_fase_b.py` con el análisis prefijado de `PROTOCOLO.md`.

## B1. CP-SAT sobre el modelo completo con más presupuesto

Pares: 36. Incumbente igual al de la fase 2 (LB y UB): 35 de 36.

| Grupo | Pares | Llegan a la LB a 0,75 / 5 / 20 s |
|---|---:|---|
| Método ganaba, 0–3 (principal) | 32 | 0 / 0 / 3 |
| Método ganaba, 0–1 | 3 | 0 / 1 / 1 |
| Global ganaba | 1 | 1 / 1 / 1 |

**Lectura prefijada (principal, 3 de 32 = 9% a 20 s):** el modelo completo no alcanza al método ni con 20 s en la mayoría de los pares: el vecindario guiado no es solo una cuestión de presupuesto.

Estados de CP-SAT: {'OPTIMAL:1': 5, 'UNKNOWN:1': 31}.

## B2. Semillas de CP-SAT (método = iterativa guiada)

### Brecha 1

| Semilla | Certificados | frente a original | frente a inicialización ampliada | frente a reparación aleatoria | frente a CP-SAT modelo completo |
|---|---:|---|---|---|---|
| 1 (fase 2) | 121 de 151 | 37–0 (p Holm 5.8e-11; ΔRMST -20.5 s) | 35–0 (p Holm 1.7e-10; ΔRMST -19.9 s) | 17–0 (p Holm 1.5e-05; ΔRMST -9.4 s) | 19–0 (p Holm 7.6e-06; ΔRMST -11.5 s) |
| 2 | 121 de 151 | 37–0 (p Holm 5.8e-11; ΔRMST -20.4 s) | 35–0 (p Holm 1.7e-10; ΔRMST -19.9 s) | 17–0 (p Holm 1.5e-05; ΔRMST -9.4 s) | 19–0 (p Holm 7.6e-06; ΔRMST -11.4 s) |
| 3 | 122 de 151 | 38–0 (p Holm 2.9e-11; ΔRMST -20.9 s) | 36–0 (p Holm 8.7e-11; ΔRMST -20.4 s) | 18–0 (p Holm 7.6e-06; ΔRMST -9.9 s) | 20–0 (p Holm 3.8e-06; ΔRMST -12.0 s) |

Pares que cambian de certificado entre semillas: 2 de 151.
**Lectura prefijada:** robusta: con cada semilla nueva el método supera a cada control con p Holm < 0,05.

### Brecha 2–3

| Semilla | Certificados | frente a original | frente a reparación de un paso | frente a iterativa aleatoria | frente a CP-SAT modelo completo |
|---|---:|---|---|---|---|
| 1 (fase 2) | 75 de 97 | 18–0 (p Holm 3.1e-05; ΔRMST -13.4 s) | 16–0 (p Holm 9.2e-05; ΔRMST -12.9 s) | 14–0 (p Holm 0.00024; ΔRMST -10.3 s) | 17–1 (p Holm 0.00024; ΔRMST -11.6 s) |
| 2 | 74 de 97 | 17–0 (p Holm 6.1e-05; ΔRMST -12.4 s) | 15–0 (p Holm 0.00018; ΔRMST -11.9 s) | 13–0 (p Holm 0.00049; ΔRMST -9.3 s) | 16–1 (p Holm 0.00049; ΔRMST -10.6 s) |
| 3 | 76 de 97 | 19–0 (p Holm 1.5e-05; ΔRMST -13.7 s) | 17–0 (p Holm 4.6e-05; ΔRMST -13.2 s) | 15–0 (p Holm 0.00012; ΔRMST -10.6 s) | 18–1 (p Holm 0.00012; ΔRMST -11.8 s) |

Pares que cambian de certificado entre semillas: 7 de 97.
**Lectura prefijada:** robusta: con cada semilla nueva el método supera a cada control con p Holm < 0,05.

## B3. Réplica fuera de la muestra (250 ítems, familia 0–3)

Pares con brecha 1–3 en el cribado y los tres brazos: 63.
Certificados a 75 s: método 60, original 60, iterativa aleatoria 60.

| Control | Solo método | Solo control | p | p Holm | ΔRMST [IC 95 %] |
|---|---:|---:|---:|---:|---|
| original | 0 | 0 | 1 | 1 | -0.49 s [-2.26; +0.48] |
| iterativa aleatoria | 0 | 0 | 1 | 1 | -0.59 s [-2.26; +0.32] |

**Lectura prefijada:** potencia insuficiente (menos de 6 casos decisivos en alguna comparación): se informa como descriptivo.
