# Prueba corta: reparación desde la solución de la regla de cola

**Fecha:** 22-12-2026 · Exploratoria, fuera de PrecPack. Criterio fijado antes de correr.

- **Pregunta:** ¿la reparación guiada cierra los pares que la regla (experimento 30) baja de brecha ≥ 4 a brecha 1–3?
- **Pares:** los 102 de 0–3 con 2,5 o más ítems por posición que cumplen eso, sin los reservados: 23 con LB = camino y 79 con LB > camino. Varios ya se usaron en otros experimentos.
- **Brazos,** desde la misma solución de la regla, 1 hilo: guiada 0,75 s (`g075`, el presupuesto actual), guiada 5 s (`g5`) y aleatoria iterativa 5 s (`a5`).
- **Medida principal:** pares en que `g5` llega a la LB. **Seguir** con 21 o más (20 %); **parar** con 10 o menos (10 %); entre medio, dudoso.
- **Secundarias:** `g5` frente a `a5`; `g075`; resultado por brecha y por tipo de LB.
- **Límite:** no mide lo que PrecPack cerraría solo desde la regla.

Humo: 4 pares, 0 fallas, ningún cierre.
