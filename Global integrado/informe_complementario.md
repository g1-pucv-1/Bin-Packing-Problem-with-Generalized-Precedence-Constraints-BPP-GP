# Análisis complementario de la evaluación integrada

> **Nota del 22-12-2026 (experimento 30):** el efecto es real, pero no se debe a CP-SAT. Una regla de lista por cola más larga lo iguala o supera en los mismos pares. Ver `../Mecanismo CP-SAT/informe.md`.

22-12-2026 · 86 pares, 258 corridas, 0 fallas, 41 min. El análisis prefijado está en `informe.md`; lo de aquí es posterior y descriptivo.

## Prefijado, en breve

En 0–3 (37 pares) certifican: original 9, CP-SAT global 26, haz 13. Global frente a original: 17–0 (p = 1,5·10⁻⁵), ΔRMST −32,1 s [−43,6; −20,7]. Global frente a haz: 13–0 (p = 2,4·10⁻⁴). **Se confirma**, y CP-SAT aporta más que esta alternativa sin CP-SAT.

## Qué pasa en 0–3

- Los 17 pares ganados se certifican en 4–8 s. El original agota los 75 s en ellos con brechas de 7 a 19, y en 15 de los 17 termina con la misma UB del punto de reparación: **faltaba la solución, no la cota**.
- En 17 de los 37 pares CP-SAT llega a la LB en el propio punto de reparación.
- En los 11 que siguen abiertos con el global la brecha final es de 1 a 3. Con el original va de 1 a 20.
- La UB final es mejor que la del original en 25 pares, igual en 12 y peor en ninguno.

## Qué pasa en 0–1

- CP-SAT global no certifica ningún par más (37 y 37), tarda 3,0 s más en promedio y termina con peor UB en 4 pares. En 24 de los 49 no encuentra ninguna solución en 5 s.
- El haz mejora la UB en el punto de reparación en los 49 y certifica 4 pares más que el original, ninguno menos. Con 4 casos no es significativo (p = 0,12) y era una comparación secundaria.

## Límites

- **Una sola clase de instancias.** Los pares ganados son de 750 y 1.000 ítems, con números muy próximos (76–95, 226–248), es decir, de pocas configuraciones del generador de Otto. El resultado vale para ese tipo de instancia.
- Dentro de la clase, los pares nuevos se agotaron, salvo los reservados.
- El umbral de 6 ítems por posición se confirmó como regla útil en 0–3; no se probó por debajo de 6 en la versión integrada, ni si otro umbral es mejor.
- Una semilla de CP-SAT y un presupuesto (5 s).
- El haz es solo una alternativa sin CP-SAT, hecha para otro régimen. No descarta que otra heurística iguale a CP-SAT.
- No se sabe aún **qué componente de CP-SAT** encuentra estas soluciones en 1–2 s.
