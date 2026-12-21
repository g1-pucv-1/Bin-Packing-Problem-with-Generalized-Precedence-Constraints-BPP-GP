# Protocolo: prueba a 300 s con 12 GiB

**Estado:** CONGELADO el 18-12-2026, en la **opción B (solo decisivos)**, lanzada el 18-12-2026 con la confirmación del usuario. El usuario decidió usar un tope de 12 GiB (opción (b) de la fase 4 del plan de respuesta), porque no hay un equipo con 24 GiB, y después eligió repetir solo los decisivos. Scripts escritos, prueba de humo sin fallas y huellas en `huellas.txt`.

Responde a la acción 1.5 de la revisión: la prueba a 300 s del experimento 18 usó 4 GiB por proceso y el original agotó la memoria en 70 de 107 corridas, así que no se pudo saber si con más memoria alcanzaría los pares decisivos.

## Pregunta

En los pares que el original no certificó a 75 s, ¿el original los certifica con 300 s **y 12 GiB**, o el método certifica casos que el original no resuelve?

## Opción elegida: B, solo decisivos (18-12-2026)

Se repiten con 12 GiB solo las **39 corridas del original en pares decisivos** que agotaron la memoria con 4 GiB: 27 de brecha 1 y 12 de brecha 2–3 (`--clase decisivo`). Las 60 corridas sin memoria de pares "ninguno" (31 del original y 29 del método) se quedan con 4 GiB.

**Por qué basta:** la pregunta de la revisión es si el original alcanza los decisivos con más memoria. En esos pares el método ya certificó en unos 3 s, y ninguna corrida del método en un decisivo agotó la memoria.

**Qué se pierde:** los totales de población a 300 s quedan mixtos (decisivos con 12 GiB y "ninguno" con 4 GiB). No sustituyen a los del experimento 18 y se informan rotulados así. La opción completa (A, 99 corridas) sigue disponible sin cambios de código.

## Corridas de la opción A, completa (como referencia)

- **Se repiten las 99 corridas que terminaron en MEMORY_LIMIT con 4 GiB** (`seleccionar_12gib.py` → `lista_12gib.csv`): 70 del original, 18 de la guiada y 11 de la iterativa. Hay 39 del original en pares decisivos y 60 en pares "ninguno".
- **Se reutilizan las otras 115** del experimento 18: terminaron en OPTIMAL o TIME_LIMIT sin tocar el tope de 4 GiB. PrecPack corre con un hilo y es determinista: en la fase 2, repetir el método no cambió ningún certificado. Con más memoria darían el mismo resultado, salvo ruido de tiempo, que está medido en el experimento 7 (mediana 0,01 s y máximo 0,66 s).
- **Configuración:** mismo binario (`buildplain`, e1c4291), misma integración y mismo presupuesto de reparación (0,75 s). Cada corrida usa el mismo `sample_rank` que en la prueba con 4 GiB, con 300 s y `--memory-limit-mb 12288`.
- **Un solo proceso, fijado al núcleo 0:** el equipo tiene 15,3 GB, así que no caben dos procesos de 12 GiB. Hay que cerrar los programas pesados antes de lanzar, para que Windows no pagine.

## Análisis (fijado antes de correr; `analizar_12gib.py`)

1. **Combinación:** se toma cada corrida con 12 GiB si se repitió, y con 4 GiB si no. Una corrida reutilizada no puede estar en MEMORY_LIMIT (el script lo comprueba).
2. **Mismas métricas del experimento 18**, con el código de `Robustez 300s/analizar_robustez.py` sin cambios:
   - certificados por clase (decisivo o ninguno);
   - corridas sin memoria por brazo;
   - prueba del signo y RMST(300) en los pares de la prueba y en la población completa (151 y 97 pares; el resto, con su resultado a 75 s).
3. **Lectura prefijada de los 54 decisivos**, según cómo termina el original:
   - **OPTIMAL ≤ 300 s:** el método solo adelanta;
   - **TIME_LIMIT:** el método certifica algo que el original no resuelve con 300 s y 12 GiB;
   - **MEMORY_LIMIT:** indeterminado, se informa aparte.
4. **Conclusión permitida:** "con 300 s y 12 GiB, el método certifica X casos que el original no resuelve, y adelanta Y". Se presenta como resultado intermedio: 12 GiB es la mitad de la configuración de referencia, y los casos que vuelvan a agotar la memoria no se usan para afirmar nada.

Se comprobó con datos sintéticos (las corridas con 4 GiB puestas como si fueran las nuevas) que el análisis reproduce las cifras del experimento 18: 127 frente a 99 (28–0) y 83 frente a 68 (16–1). Se probó en las dos opciones: completa y `--clase decisivo`.

## Costo estimado

- **Opción B:** como máximo 39 × 300 s = **3,25 h**; lo realista son **2,5–3,25 h**. Con 4 GiB, estas corridas agotaron la memoria con una mediana de 125 s (entre 89 y 274 s).
- **Opción A:** como máximo 99 × 300 s = 8,25 h; lo realista son 6–8 h.
- Con 4 GiB, las corridas agotaron la memoria con una mediana de 139 s. Si la memoria crece de forma lineal, a 300 s llegarían a unos 8–9 GiB, así que la mayoría debería caber en 12 GiB.
- Conviene correrlo de noche, sin otros experimentos en paralelo.

## Prueba de humo (18-12-2026)

4 corridas a 20 s con 12 GiB (2 del original, 1 guiada y 1 iterativa), en `prueba_humo/`, sin fallas. La iterativa aceptó una reparación (750_152, de 107 a 105). Pico máximo: 0,77 GiB. No se reutiliza.

## Comando (se lanza solo con confirmación)

Opción B (la elegida):

```
python -I ejecutar_12gib.py --work corridas --results resultados_12gib.csv --core 0 --clase decisivo > registro.log 2>&1
python -I analizar_12gib.py --clase decisivo > informe_12gib.md 2>&1
```

Opción A: los mismos comandos sin `--clase`.

Se puede reanudar: si se interrumpe, se vuelve a lanzar el mismo comando y se saltan las corridas que ya tienen `telemetry.json`.

## Resultados (18-12-2026)

39 corridas del original con 300 s y 12 GiB, un proceso, 0 fallas, 3,15 h en total. Pico de memoria: mediana 9,5 GiB (entre 4,1 y 12,0).

- Estados de las 39: **30 TIME_LIMIT**, **3 OPTIMAL** (500_21 en 115 s, 750_63 en 246 s y 500_302 en 265 s) y **6 MEMORY_LIMIT** (750_9, 750_157, 500_162, 1000_164, 1000_171 y 1000_175).
- **Lectura prefijada de los 54 decisivos** (las 39 nuevas más las 15 que con 4 GiB no agotaron la memoria):

| Evaluación | Decisivos | Original certifica (adelanto) | Original agota 300 s | MEMORY_LIMIT (indeterminado) |
|---|---|---|---|---|
| Brecha 1 (guiada) | 36 | 10 | 23 | 3 |
| Brecha 2–3 (iterativa) | 18 | 5 | 10 | 3 |
| **Total** | **54** | **15** | **33** | **6** |

- El método certifica los 54 con una mediana de unos 3 s.
- Los totales de población (127 frente a 101 en brecha 1, 26–0; 83 frente a 69 en brecha 2–3, 15–1) son MIXTOS (12 GiB en los decisivos, 4 GiB en el resto) y no sustituyen a los del experimento 18.

**Conclusión permitida:** con 300 s y 12 GiB, el método certifica **33** casos que el original no resuelve, y adelanta **15**; en 6 el original vuelve a agotar la memoria y no se usan. Es un resultado intermedio: 12 GiB es la mitad de la configuración de referencia de 24 GiB.

Huellas (SHA-256):
- `resultados_12gib.csv` f269679cfc523ec0b9073849c51d9eabc9704ceea289f7131202bfbbecf88be6
- `informe_12gib.md` 9ea32d61fd538d8f031db63ed4c63a91153a7d461fc15d7aa0c7185b369bb7b3
- `registro.log` 69f833f9437c8b8af87ba2a11576c0ec1e879a6a9e53d05d0c4e26298644a725

`huellas.txt` registra el estado congelado antes de lanzar; la de este archivo ya no coincide porque después se editaron la línea de estado y esta sección.
