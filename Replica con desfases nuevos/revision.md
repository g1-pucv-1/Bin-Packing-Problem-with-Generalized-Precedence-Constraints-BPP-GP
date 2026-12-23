# ¿Quedan pares nuevos para confirmar la versión final?

**Fecha:** 22-12-2026 · Revisión previa. Todavía no hay protocolo ni evaluación.

## Pares originales: no quedan

De los 3.150 pares de 500, 750 y 1.000 ítems, 388 tienen brecha 1–3 (292 en 0–3 y 96 en 0–1). Los 388 ya se usaron en algún experimento, incluidos los 15 reservados que tienen esa brecha. Con 250 ítems ya se hizo la réplica B3, donde el original cierra 60 de 63 y no hubo casos decisivos.

## Hallazgo: los archivos comparten la secuencia de desfases

En cada familia y tamaño, los desfases de los 525 grafos, leídos en el orden del archivo, son el comienzo de **una misma secuencia** (`verificar_secuencia.py`; 250 a 1.000 ítems). La secuencia es la misma para 250, 500 y 750 ítems, y otra para 1.000. Los arcos sí cambian entre grafos. Además, en los archivos revisados el desfase 0–1 es el resto de dividir por 2 el desfase 0–3.

Los valores son uniformes, como dice la receta, pero los resultados sobre las instancias originales dependen de dos sorteos y no de uno por instancia. Los valores p del proyecto suponen pares independientes. No se sabe si esto viene del generador original o de la copia de PrecPack.

## Vía propuesta: volver a sortear los desfases

Con la receta publicada (uniforme en {0, 1, 2, 3}), los mismos ítems y arcos, y un sorteo independiente por instancia.

**Piloto** (`piloto/`): 100 bases al azar, semillas 20261299 y 20261298, que no se usarán en la evaluación. 0 fallas, 68 s.

| Brecha inicial | Desfases originales | Desfases nuevos |
|---|---:|---:|
| 0 | 32 | 27 |
| 1 | 9 | 14 |
| 2–3 | 9 | 13 |
| ≥ 4 | 50 | 46 |

De los 27 pares nuevos con brecha 1–3, 13 vienen de bases que no la tenían con los desfases originales.

## ¿Alcanza?

Con las 1.575 bases y las tasas de la población original (9,4 % con brecha 1 y 9,1 % con brecha 2–3) saldrían unos 290 pares; con las del piloto, unos 425. Con la proporción de casos decisivos en 0–3 del experimento 32 (33 de 95 y 14 de 96) y unos 290 pares, se esperan unos 50 decisivos en brecha 1 y unos 20 en brecha 2–3. Bastan 6 a favor y ninguno en contra para p < 0,05 (7 con Holm).

**Costo estimado:** cribado, unos 18 min; evaluación con dos brazos a 75 s, entre 50 y 75 min.

**Límite:** los ítems y los arcos son los de Otto ya usados. La réplica sería nueva en los desfases, no en las bases. Conviene informar aparte las bases que no tenían brecha 1–3.
