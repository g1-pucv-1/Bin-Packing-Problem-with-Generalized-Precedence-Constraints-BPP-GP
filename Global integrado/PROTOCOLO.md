# Evaluación integrada: CP-SAT global para brecha ≥ 4 con muchos ítems por posición

**Fecha:** 22-12-2026 · **Estado:** congelado, sin lanzar · Continúa el experimento 28 (`../Global y reparacion/informe.md`)

## Pregunta

Dentro de PrecPack y con los mismos 75 s, ¿CP-SAT global en el punto de reparación certifica pares que el original no certifica?

## Método

En el punto de reparación, si **UB − LB ≥ 4 y n/LB ≥ 6**: CP-SAT global, sin pista, 1 hilo, semilla 1, hasta 5 s, minimizando la última posición. Si mejora la UB, PrecPack sigue desde esa solución. Si la regla no se cumple, no se hace nada. El umbral de 6 salió del experimento 28; esta evaluación lo pone a prueba en pares nuevos.

## Pares

`lista.csv`: **los 86** pares sin usar que cumplen la regla en el cribado, 37 de 0–3 y 49 de 0–1, de 86 instancias base distintas. Se excluyó toda instancia base usada en `Medicion/diseno`, `Brecha 4-6`, `Diagnostico brecha 4+` y el experimento 28, o reservada en `Evaluacion reservada`. Con esto se agotan los pares nuevos de esta clase, salvo los reservados.

## Brazos (75 s, 24 GiB, 1 hilo de solución, binario `buildplain`, orden sorteado por par)

| Brazo | Qué hace |
|---|---|
| `baseline` | PrecPack original |
| `global` | El método |
| `haz` | Misma regla y mismo tope de 5 s, con búsqueda en haz y sin CP-SAT. Responde si hace falta CP-SAT |

No se incluye la reparación actual: en el experimento 28 no cerró ninguno de los 40 pares de esta clase.

## Análisis prefijado

- **Principal:** global frente a original en **0–3**, certificados a 75 s, prueba del signo bilateral.
  - *Se confirma:* p < 0,05 a favor del global.
  - *Potencia insuficiente:* menos de 6 casos decisivos.
  - *No se confirma:* en otro caso.
- **Segunda, solo si la principal se confirma:** global frente a haz en 0–3, con el mismo criterio. Si no hay diferencia, no se puede decir que CP-SAT sea necesario.
- **Secundarias, descriptivas:** familia 0–1, total, ΔRMST(75) con intervalo bootstrap por instancia base y brecha final.
- Todos los pares cuentan en el brazo al que pertenecen, aunque la regla no aplique al correr.

**Qué se espera:** en 0–3, unos 10 casos decisivos si se repite la tasa del experimento 28 (5 de 18). En 0–1, pocos o ninguno, porque PrecPack suele certificar solo; ahí el método puede costar hasta 5 s.

## Prueba de humo (4 pares ya usados)

12 corridas, 0 fallas. 750_247 0–3: original 109..118 a los 75 s; global certifica 109 en 3,9 s y haz en 7,0 s. En 750_142 la regla no aplicó, como corresponde. En 500_457 (0–1) el global tarda 8,0 s y el original 3,4 s.

## Duración

258 corridas con 4 procesos: como máximo ~81 min; lo esperado son 30–50 min.

```powershell
python -I ejecutar.py --lista lista.csv --work corridas --results resultados.csv --cores 0 2 4 6
python -I analizar.py resultados.csv informe.md
```

Se puede interrumpir y reanudar con el mismo comando. Huellas en `huellas.txt`.
