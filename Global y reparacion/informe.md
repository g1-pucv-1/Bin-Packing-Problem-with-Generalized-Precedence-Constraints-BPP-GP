# Resultado: CP-SAT global seguido de la reparación (brecha ≥ 4, 0–3)

> **Nota del 22-12-2026 (experimento 30):** el efecto es real, pero no se debe a CP-SAT. Una regla de lista por cola más larga lo iguala o supera en los mismos pares. Ver `../Mecanismo CP-SAT/informe.md`.

**Fecha:** 22-12-2026 · 40 pares, 0 fallas, 4 min · `PROTOCOLO.md` congelado antes de correr

## Lectura prefijada: SEGUIR (D = 9 − 0), pero sin cadena

| | Reparación sola (R) | CP-SAT global (G) | Global + reparación (GR) |
|---|---:|---:|---:|
| Llegan a la LB, total (40) | 0 | 9 | 9 |
| Brecha 4–9 (20) | 0 | 6 | 6 |
| Brecha ≥ 10 (20) | 0 | 3 | 3 |
| Brecha final mediana (inicial 9,5) | 4 | 5 | 3,5 |

- Prueba del signo 9–0, p = 0,004 (secundaria).
- **Los 9 los cierra G solo**, en 0,8–3,7 s. La reparación mejora a G en 20 pares, pero no cierra ninguno. Según lo prefijado, la propuesta sería «global para brecha ≥ 4, reparación para brecha 1–3», no una cadena.
- GR termina mejor que R en 16 pares y peor en 8.

## Análisis posterior (no prefijado)

1. **Dónde funciona.** Los 9 cierres están entre los 18 pares con más de 6 ítems por posición; en los 22 con menos de 5 no hay ninguno. En la población 0–3 con brecha ≥ 4 hay 100 pares con 6 o más y 210 con menos.
2. **PrecPack solo, 75 s, en los 9** (`posterior_precpack.txt`): cierra 4 (1000_228, 1000_238, 1000_240 y 1000_249, en 4–15 s) y agota el tiempo en 5 (1000_394, 1000_77, 1000_99, 750_235 y 750_247), con brecha final 8–14. **Aporte nuevo: 5 de 40 pares.** En los otros 31 no se corrió PrecPack.
3. **Sin CP-SAT** (`posterior.csv`): la búsqueda en haz de `Propuestas nuevas/emparejamiento`, 5 s, cierra 3 de los 9 y ninguno más; termina mejor que GR en 15 pares y peor en 17. CP-SAT aporta, pero una heurística se le acerca.
4. **¿Afecta al control de la propuesta actual?** (`control_brecha13.csv`) El control del modelo completo usaba la pista de PrecPack, y aquí la pista perjudica. En los 36 pares de la fase B1, el global sin pista (1 hilo, 20 s) llega a la LB en 0 de los 32 de 0–3 que ganaba el método, 0 de 3 en 0–1, y en 500_237, que ya ganaba el global. **La conclusión de B1 se mantiene en esos pares.** No se probó en el resto de la fase 2.

## Conclusión

Las dos herramientas son complementarias: la reparación cierra brechas 1–3 donde el global no llega, y el global cierra brechas ≥ 4 donde la reparación no llega, si hay más de 6 ítems por posición. El alcance es acotado: 5 pares nuevos de 40.

La regla de los 6 ítems por posición salió de estos datos; hay que confirmarla con otros pares. Quedan 99 sin usar de 0–3 (de cualquier densidad) y la familia 0–1 (68 pares con brecha ≥ 4 y 6 o más ítems), que no se ha probado.
