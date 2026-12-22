# Protocolo: diagnóstico de brecha ≥ 4

**Estado:** CONGELADO el 21-12-2026; corrido por el usuario el 21-12-2026 (resultados al final).

## Pregunta

En los pares con brecha de 4 o más en el punto de reparación (1.503 de 3.150, el 48 %), ¿la brecha se debe a que falta la solución (la UB está lejos de un óptimo cercano a la LB) o a que la cota inferior es débil? La respuesta decide entre dos líneas:
- **B1:** mejorar la solución, por ejemplo con LNS, una metaheurística o CP-SAT global;
- **B2:** mejorar la cota, por ejemplo con flujo en arcos, *branch-and-price* o cortes.

## Lo que ya muestran los datos existentes (75 s, original)

- **Brecha 4–6:** 50 pares 0–3 y 3 pares 0–1 del diseño de Brecha 4-6.
  - Certifican 31 pares; en 20 de los 28 pares 0–3 certificados el óptimo es la LB inicial.
  - En los no certificados, la LB no se mueve (mediana 0) y la UB baja 3, así que es un problema de solución, como en brecha 1–3.
- **Brechas grandes:** 31 pares del primer diseño con brecha ≥ 4 (mediana 24–32).
  - Certifican 3.
  - En 0–1, la LB sube 9 y la UB baja 9,5 (medianas).
  - En 0–3, la LB sube 3,5 y la UB baja 7,5.
  - La brecha final sigue en 11–12.
  - Ambas cotas se mueven, así que con 75 s no se puede saber dónde está el óptimo.

## Pares

`seleccionar.py`:
- toma los pares del cribado con brecha ≥ 4;
- excluye los usados en `Medicion/diseno` y en las listas de diseño y evaluación de `Brecha 4-6`;
- sortea 7 pares por estrato, familia (0–1, 0–3) × banda de brecha (4–9, 10–29, ≥30), con `random.Random(20261221)`.

Resultado: **42 pares** en `lista.csv`.

## Procedimiento

1. **Etapa 1:** PrecPack original (e1c4291, `buildplain`, sin punto de reparación), 600 s, 4 GiB, 3 procesos en los núcleos 0, 2 y 4. Se registran el estado, LB1, UB1 y la solución.
2. **Etapa 2:** si la etapa 1 no certifica, CP-SAT global desde la solución de la etapa 1, con la función `vaciar` de `Proximidad/probar_proximidad.py`:
   - horizonte UB1;
   - minimiza la carga por encima de LB1;
   - se detiene al llegar a LB1;
   - 8 workers, 60 s, random_seed 1, en serie después de la etapa 1.

   Se registra UB2, la mejor UB.

## Medidas

Con g0 = UB0 − LB0, la brecha en el punto de reparación del cribado:
- **cierre por la LB:** (LB1 − LB0) / g0;
- **cierre por la UB:** (UB0 − UB2) / g0;
- **abierto:** (UB2 − LB1) / g0.

## Lectura prefijada (por familia)

- Si la mediana del cierre por la LB es **≥ 0,25**, la cota inferior es débil y la línea B2 es relevante, sola o junto con B1.
- Si la mediana del cierre por la LB es **≤ 0,10** y la UB cierra más que la LB en **al menos 2/3** de los pares, falta la solución: línea B1.
- En otro caso, mixto.

Se informa además:
- por banda: los pares que certifican y en cuántos el óptimo es la LB inicial;
- cuántas veces CP-SAT global mejora la UB de PrecPack. Eso es un indicio de si un método primal global sirve con brechas grandes.

**Limitación:** como PrecPack no registra la evolución de las cotas, solo se comparan el punto de reparación y el final a los 600 s. Con 4 GiB, algunas corridas terminarán por memoria antes de 600 s; sus cotas se usan igual y el estado se informa.

## Costo

- Etapa 1: como máximo 42 × 600 s / 3 procesos = **2,3 h**. Las corridas que agotan la memoria terminan antes.
- Etapa 2: como máximo 42 × 60 s = **42 min**.
- Total: **como máximo unas 3,1 h**, con 3 × 4 GiB de memoria. Conviene no usar el equipo para tareas pesadas mientras corre.

## Prueba de humo (21-12-2026)

2 pares (el primero y el último de la lista), con 20 s en la etapa 1 y 10 s en la etapa 2, sin fallas. Está en `prueba_humo/` y no se reutiliza.
- 500_50 (0–1): de 256..284 a 268..281.
- 1000_389 (0–3): de 149..156 a 151..152, y CP-SAT certifica 151 en 7,9 s.

## Comandos (se lanzan solo con confirmación)

```
python -I ejecutar.py --etapa 1 --work corridas --cores 0 2 4 > registro_etapa1.log 2>&1
python -I ejecutar.py --etapa 2 --work corridas > registro_etapa2.log 2>&1
python -I analizar.py > informe.md
```

Se puede reanudar: cada par guarda `etapa1.json` y `etapa2.json`.

## Resultados (21-12-2026)

Corrida con los comandos de arriba y un solo registro (`registro.log`): 42 pares sin fallas en ambas etapas. Las huellas de `huellas.txt` coinciden. Estados de la etapa 1: 16 OPTIMAL, 22 MEMORY_LIMIT y 4 TIME_LIMIT.

- **Lectura prefijada:**
  - **0–1: MIXTO.** Cierre mediano por la LB 0,24 y por la UB 0,46; la UB domina en 15 de 21 pares.
  - **0–3: MIXTO.** Cierre por la LB 0,17 y por la UB 0,48; la UB domina en 18 de 21 pares.
- **Banda 4–9:** certifican los 14 pares. En 0–3 el óptimo es la LB inicial en 4 de 7.
- **Bandas 10–29 y ≥30:** certifican 3 de 28.
- **CP-SAT global (etapa 2):** mejora la UB en 4 pares. En 750_229 (0–3) llega al óptimo 110 = LB0 en 1 s, cuando PrecPack seguía en 118.
- **Análisis complementario (posterior, `informe_complementario.md`):** la brecha ≥ 4 mezcla dos regímenes.
  - **Habitual**, con 4,5–7 ítems por posición: 16 de 17 certifican.
  - **Ítems grandes**, con la mitad de los ítems mayores que C/2, 2 ítems por posición y LB0 ≈ número de ítems grandes: 1 de 25 certifica y 20 agotan la memoria. Este régimen es el 39 % de los 3.150 pares y casi toda la brecha ≥ 10.

Huellas (SHA-256):
- `resultados.csv` 27d12f164cd519d7…
- `informe.md` e7e54707f821c8da…
- `registro.log` 414c4ef1eea6edcc…
- `analisis_complementario.py` 310d291ebf4f2b09…
- `informe_complementario.md` d4d166715b19c22a…
