# Fase B: resultados

Generado por `analizar_fase_b.py` con el análisis prefijado de `PROTOCOLO.md`.

## B2. Semillas de CP-SAT (método = iterativa guiada)

### Brecha 1

| Semilla | Certificados | frente a original | frente a inicialización ampliada | frente a reparación aleatoria | frente a CP-SAT modelo completo |
|---|---:|---|---|---|---|
| 1 (fase 2) | 121 de 151 | 37–0 (p Holm 5.8e-11; ΔRMST -20.5 s) | 35–0 (p Holm 1.7e-10; ΔRMST -19.9 s) | 17–0 (p Holm 1.5e-05; ΔRMST -9.4 s) | 19–0 (p Holm 7.6e-06; ΔRMST -11.5 s) |

Pares que cambian de certificado entre semillas: 0 de 151.

### Brecha 2–3

| Semilla | Certificados | frente a original | frente a reparación de un paso | frente a iterativa aleatoria | frente a CP-SAT modelo completo |
|---|---:|---|---|---|---|
| 1 (fase 2) | 75 de 97 | 18–0 (p Holm 3.1e-05; ΔRMST -13.4 s) | 16–0 (p Holm 9.2e-05; ΔRMST -12.9 s) | 14–0 (p Holm 0.00024; ΔRMST -10.3 s) | 17–1 (p Holm 0.00024; ΔRMST -11.6 s) |
| 2 | 2 de 2 | 0–0 (p Holm 1; ΔRMST -6.6 s) | 0–0 (p Holm 1; ΔRMST -6.1 s) | 0–0 (p Holm 1; ΔRMST -6.7 s) | 0–0 (p Holm 1; ΔRMST -2.7 s) |

Pares que cambian de certificado entre semillas: 0 de 2.
