# Registro de experimentos BPP-GP

Una tabla por experimento, con las seis celdas del formato: Fecha, Quién, Qué se probó, Datos o instancias, Semilla y versión, Resultado y conclusión.

**Versión común a todos los experimentos:**
- PrecPack en la revisión e1c4291, compilado sin Gurobi.
- OR-Tools 9.15.6755 (CP-SAT) y Python 3.11.
- Un hilo por ejecución.

El equipo es una computadora personal con Ryzen 9 6900HX y Windows 11.

---

## Experimento 1. Prueba piloto: reparación externa a 5 s

| Celda | Contenido |
|---|---|
| **Fecha** | Viernes 11 de diciembre de 2026 |
| **Quién** | Ignacio Carrillo, computadora personal |
| **Qué se probó** | Una reparación CP-SAT por fuera de PrecPack. PrecPack genera una solución inicial en 1 s. Luego la reparación guiada por el grafo y la aleatoria intentan eliminar una posición, con el tiempo que queda hasta 5 s. Se comparan con PrecPack original a 5 s. |
| **Datos o instancias** | 30 instancias Otto de la familia de separaciones 0–3: 10 por tamaño (500, 750 y 1.000 ítems), sorteadas. |
| **Semilla y versión** | Semilla 20261211 para el sorteo y el brazo aleatorio; CP-SAT con random_seed = 1. Script `piloto_otto.py` y versión común. Memoria BBR de 4.096 MiB. |
| **Resultado y conclusión** | 4 instancias ya llegaban certificadas. De las 26 abiertas, la guiada mejoró la solución inicial en 19 y la aleatoria en 18. Pero frente al original a 5 s, la guiada tuvo 6 mejoras, 5 empates y 19 retrocesos de UB. El original certificó 7 instancias y las versiones externas, 4. **Conclusión:** reparar por fuera le quita tiempo a la búsqueda exacta, así que la reparación debe ir integrada en PrecPack. |

## Experimento 2. Piloto integrado a 5 s

| Celda | Contenido |
|---|---|
| **Fecha** | Viernes 11 de diciembre de 2026 |
| **Quién** | Ignacio Carrillo, computadora personal |
| **Qué se probó** | La reparación integrada en PrecPack, mediante un parche que la ejecuta entre la inicialización y la búsqueda exacta (BBR), con hasta 0,75 s. Se compararon 3 brazos a 5 s: original, reparación aleatoria y reparación guiada. |
| **Datos o instancias** | 12 instancias Otto 0–3: las 4 primeras de cada tamaño, en el orden sorteado en el experimento 1. |
| **Semilla y versión** | Semilla 20261211; el brazo aleatorio usa 20261211 + índice. Script `piloto_integrado.py` y versión común. |
| **Resultado y conclusión** | Guiada frente al original: 7 mejoras de UB, 5 empates y 0 retrocesos. Aleatoria frente al original: 6, 6 y 0. Los tres brazos certificaron los mismos 3 óptimos. La brecha media bajó de 5,50 a 4,92 posiciones con la guiada. **Conclusión:** integrada, la reparación ya no tiene retrocesos. Se decide probarla a 75 s y agregar un control de inicialización ampliada. |

## Experimento 3. Acción 1: piloto integrado a 75 s

| Celda | Contenido |
|---|---|
| **Fecha** | Viernes 11 de diciembre de 2026 |
| **Quién** | Ignacio Carrillo, computadora personal |
| **Qué se probó** | 4 brazos con 75 s de tiempo total cada uno: original, inicialización ampliada (3,75 s en lugar de 3 s), reparación aleatoria y reparación guiada; las dos reparaciones con hasta 0,75 s. Se midieron los certificados de optimalidad y la UB final. |
| **Datos o instancias** | Las mismas 12 instancias Otto 0–3 del experimento 2; 48 corridas. |
| **Semilla y versión** | Semilla 20261211: el orden de los brazos usa 20261211 + rango y el brazo aleatorio, 20261211 + índice. Script `evaluar_75.py` y binario `buildplain/precpack.exe`. Memoria BBR de 24.576 MiB. |
| **Resultado y conclusión** | Certificados: guiada 8/12; original, inicialización ampliada y aleatoria, 6/12 cada uno. Tiempo medio hasta certificar (RMST a 75 s): 32,49 s la guiada, frente a 44,16, 44,44 y 44,62 s. La guiada mejoró la UB del original en 3 casos, sin retrocesos. **Conclusión:** es un indicio, no una prueba (p = 0,50). La ventaja descansa en 2 instancias con brecha de una posición, lo que motiva activar la reparación solo cuando la brecha es pequeña. |

## Experimento 4. Acción 2: margen de mejora en la cota superior

| Celda | Contenido |
|---|---|
| **Fecha** | Viernes 11 de diciembre de 2026 |
| **Quién** | Ignacio Carrillo, computadora personal |
| **Qué se probó** | Si en los casos que PrecPack deja abiertos a 75 s existe una solución mejor que la encontrada. Se usó una búsqueda de referencia de hasta 30 min por caso: vecindarios CP-SAT, PrecPack extendido a 300 s y, si hacía falta, el modelo completo en CP-SAT. Se complementó con una validación cruzada de soluciones entre familias. |
| **Datos o instancias** | 61 pares cribados con PrecPack a 75 s, de los que se retuvieron 30 abiertos. Son de 750 y 1.000 ítems, 15 por familia (0–1 y 0–3), y corresponden a 19 bases distintas. Se excluyeron las bases del piloto. |
| **Semilla y versión** | Semilla 20261211 + n para el orden de selección, con cuotas de 8, 7, 7 y 8 casos por estrato. Versión común. |
| **Resultado y conclusión** | Se demostró una solución mejor en 18 de 30 casos: 15 por la búsqueda larga y 3 por la validación cruzada. Se ahorraron 25 posiciones sobre 443 de brecha inicial. Los 12 casos restantes quedaron indeterminados. **Conclusión:** el margen de mejora existe, y estas cifras son un mínimo demostrado. |

## Experimento 5. Prueba de humo de la medición del tiempo hasta certificado

| Celda | Contenido |
|---|---|
| **Fecha** | Lunes 14 de diciembre de 2026 |
| **Quién** | Ignacio Carrillo, computadora personal |
| **Qué se probó** | Si los scripts nuevos de ejecución y análisis (`ejecutar_brazos.py` y `analizar_certificacion.py`) miden bien el tiempo hasta el certificado. También se verificó que la lista reservada quede bloqueada y que el tiempo de la reparación se cuente dentro del tiempo de PrecPack. |
| **Datos o instancias** | 2 pares: 500_72 de la familia 0–3, para repetir un caso de la acción 1, y 500_215 de la familia 0–1. Los 4 brazos a 75 s. |
| **Semilla y versión** | Semilla 20261211 para los brazos. Binario `buildplain/precpack.exe`, SHA-256 76c8bb55…a565c3. |
| **Resultado y conclusión** | En 500_215 los 4 brazos certificaron 108 en 0,17 s. En 500_72 se reprodujo la acción 1: original 3,67 s y guiada 3,09 s. El tiempo de PrecPack difiere del tiempo de reloj en menos de 0,1 s, y el bloqueo de la lista funciona. **Conclusión:** la medición es válida. |

## Experimento 6. Primer diseño: 60 pares sin filtrar

| Celda | Contenido |
|---|---|
| **Fecha** | Lunes 14 de diciembre de 2026 |
| **Quién** | Ignacio Carrillo, computadora personal |
| **Qué se probó** | Los 4 brazos a 75 s en pares sorteados al azar, para ajustar la regla de activación. En 24 pares se repitió el original para medir el ruido entre corridas idénticas. |
| **Datos o instancias** | 60 pares: 30 bases (10 por tamaño) con sus dos familias, fuera de las 64 bases ya usadas. En total, 264 corridas. |
| **Semilla y versión** | Semilla 20261215 para el sorteo y 20261211 para los brazos. Scripts `seleccionar_diseno.py` y `ejecutar_brazos.py`; binario `buildplain`. |
| **Resultado y conclusión** | Certificados: original 31/60, inicialización ampliada 31, aleatoria 32 y guiada 32. Hubo un solo caso decisivo, es decir, uno solo en que certificó un brazo y el otro no. La reparación se activó en 34 pares y, en 31 de ellos, la brecha era de más de 3 posiciones; la brecha de una posición apareció en solo 2. Ruido entre corridas idénticas: mediana de 0,01 s y máximo de 0,66 s. **Conclusión:** sobre pares al azar el efecto es nulo, porque la reparación solo certifica con brecha 1. Se abandonan los 120 pares reservados al azar y se pasa a un cribado por brecha. |

## Experimento 7. Control de reproducibilidad de la brecha inicial

| Celda | Contenido |
|---|---|
| **Fecha** | Lunes 14 de diciembre de 2026 |
| **Quién** | Ignacio Carrillo, computadora personal |
| **Qué se probó** | Si la brecha al terminar la inicialización (UB − LB) se repite entre corridas, para poder usarla como criterio de selección. PrecPack se corre solo hasta el punto de reparación. |
| **Datos o instancias** | Los 72 pares ya corridos: 12 de la acción 1 y 60 del primer diseño. |
| **Semilla y versión** | Sin semilla aleatoria, porque la inicialización de PrecPack es determinista. Script `cribar_brecha.py` y binario `buildplain`. |
| **Resultado y conclusión** | Tardó 43 s, sin fallas. 70 de 72 pares coinciden con la LB y la UB registradas antes; los otros 2 cambian en una posición (750_145 0–3 y 1000_23 0–3). Dentro de una misma sesión, la guiada y la aleatoria coinciden en 72 de 72. **Conclusión:** el criterio es estable, con cerca de un 3 % de variación. Se analiza por intención de tratar: vale la brecha medida en el cribado. |

## Experimento 8. Cribado completo por brecha inicial

| Celda | Contenido |
|---|---|
| **Fecha** | Lunes 14 de diciembre de 2026 |
| **Quién** | Ignacio Carrillo, computadora personal |
| **Qué se probó** | Medir la brecha al terminar la inicialización en todos los pares de 500 a 1.000 ítems, para identificar los de brecha 1. Luego se separaron, por instancia base, los pares de diseño y los de evaluación. |
| **Datos o instancias** | 3.150 pares: 525 bases por tamaño, 3 tamaños y 2 familias. |
| **Semilla y versión** | Semilla 20261216 para repartir las bases entre diseño y evaluación. Scripts `cribar_brecha.py` y `seleccionar_brecha1.py`; binario `buildplain`. Listas congeladas con SHA-256: evaluación 3b149acf…035033 y diseño f1726b97…2c92. |
| **Resultado y conclusión** | Unos 30 min en 4 núcleos, sin fallas. Brecha 0: 1.259 pares; brecha 1: 243 (7,7 %); brecha 2–3: 145; brecha de 4 o más: 1.503. Quedaron 151 pares de evaluación (150 bases) y 92 de diseño (90 bases). **Conclusión:** la población objetivo existe y alcanza para una evaluación con potencia suficiente, pero solo representa el 7,7 % de los pares. |

## Experimento 9. Diseño con brecha 1

| Celda | Contenido |
|---|---|
| **Fecha** | Lunes 14 de diciembre de 2026 |
| **Quién** | Ignacio Carrillo, computadora personal |
| **Qué se probó** | Los 4 brazos a 75 s en los pares de diseño con brecha 1, para comprobar el efecto antes de congelar el protocolo. |
| **Datos o instancias** | 92 pares de diseño con brecha 1 (90 bases); 368 corridas. |
| **Semilla y versión** | Semilla 20261211 para los brazos. Scripts `ejecutar_brazos.py` y `analizar_certificacion.py`; binario `buildplain`. |
| **Resultado y conclusión** | Certificados: original 49, inicialización ampliada 50, aleatoria 63 y guiada 71. Guiada frente al original: 22 a 0 en casos decisivos (p < 0,001), con ΔRMST de −19,1 s. Guiada frente a la aleatoria: 8 a 0 (p = 0,008). No empeoró ninguna UB. **Conclusión:** el efecto es claro, así que el protocolo se congela sin ajustes. |

## Experimento 10. Evaluación confirmatoria con brecha 1

| Celda | Contenido |
|---|---|
| **Fecha** | Lunes 14 de diciembre de 2026 |
| **Quién** | Ignacio Carrillo, computadora personal |
| **Qué se probó** | Los 4 brazos a 75 s, en una sola corrida y con el protocolo congelado. Hipótesis: la guiada supera a cada control. Se usó la prueba del signo con α = 0,05 y corrección de Holm. |
| **Datos o instancias** | 151 pares de evaluación con brecha 1 (150 bases), nunca usados antes; 604 corridas. |
| **Semilla y versión** | Semilla 20261211 para los brazos. Huellas SHA-256 congeladas de la lista, los scripts y el binario (detalle en `PROTOCOLO.md`). |
| **Resultado y conclusión** | Sin fallas. Certificados a 75 s: original 84/151, inicialización ampliada 86, aleatoria 104 y guiada 120. Tiempo medio hasta certificar: 41,75; 41,23; 30,71 y 21,79 s. Casos decisivos de la guiada: 36 a 0 frente al original, 34 a 0 frente a la inicialización ampliada y 16 a 0 frente a la aleatoria, todos con p < 0,001 tras Holm. No empeoró ninguna UB; cuando todos certifican, el costo mediano es de +0,05 s. **Conclusión:** la hipótesis se confirma para las instancias con brecha inicial de una posición. |

## Experimento 11. Diagnóstico de los pares sin certificar

| Celda | Contenido |
|---|---|
| **Fecha** | Martes 15 de diciembre de 2026 |
| **Quién** | Ignacio Carrillo, computadora personal |
| **Qué se probó** | Por qué la guiada no certifica algunos pares. Clases: A, existe una solución en la LB; B, la UB ya era óptima; C, indeterminado. Primero PrecPack original durante 600 s con 4 GiB; si seguía abierto, vecindarios de CP-SAT durante 60 s y el modelo completo con una posición menos durante 300 s. |
| **Datos o instancias** | 52 pares con brecha 1 que la guiada no certificó a 75 s: 31 de la evaluación y 21 del diseño. |
| **Semilla y versión** | Vecindarios con semilla 20261211 + crc32(instancia) mod 1000; CP-SAT con random_seed 1 y 1 worker. Scripts `diagnosticar.py` y `referencia_primal.py`, con huellas en `huellas.txt`; binario `buildplain`. |
| **Resultado y conclusión** | 19 A (17 resueltos por PrecPack en 78–485 s y 2 por los vecindarios), 0 B y 33 C (26 sin memoria y 7 por tiempo; concentrados en 750 y 1000 de separation-01). **Conclusión:** en todos los casos decididos la LB ya era óptima y faltó encontrar la solución, así que la reparación tiene margen por el lado primal. Como probar un B es más difícil, los C pueden esconder casos de ambos tipos. Detalle en `Diagnostico sin certificar/informe_diagnostico.md`. *Actualización (experimento 12):* 750_18 y 750_286 pasan de C a A, así que quedan 21 A, 0 B y 31 C. |

## Experimento 12. Distancia a la solución y reparación con todas las posiciones

| Celda | Contenido |
|---|---|
| **Fecha** | Martes 15 de diciembre de 2026 |
| **Quién** | Ignacio Carrillo, computadora personal |
| **Qué se probó** | Primero, cuántos ítems separan el incumbente de la guiada de una solución con una posición menos: se buscó con CP-SAT la más cercana, con 30 s y 8 workers por par. Después, fuera de PrecPack, si una reparación guiada que recorre todas las posiciones, y no solo las 12 primeras, encuentra la solución que faltó. Se usaron rondas de 24, 48 y 80 ítems, hasta 20 s, con la reparación actual como control. |
| **Datos o instancias** | Distancia: los 19 pares de clase A del diagnóstico. Reparación: los 52 pares sin certificar. |
| **Semilla y versión** | CP-SAT con random_seed 1. Vecindario guiado determinista, sin semilla. Scripts `distancia.py` y `probar_todas_posiciones.py`, con las funciones de reparación de `piloto_otto.py`. |
| **Resultado y conclusión** | En 17 pares la distancia mínima quedó sin determinar. En los otros 2 bastaba mover 13 y 7 ítems, pero la posición que había que eliminar estaba fuera de las 12 probadas. El control no encontró solución en ningún par; la variante la encontró en 5 de 52, 3 de ellas en menos de 0,8 s, y dos pares pasaron de la clase C a la A. **Conclusión:** recorrer todas las posiciones rescata alrededor del 10 % de los fallos, una mejora pequeña. En la mayoría de los pares ningún vecindario de hasta 80 ítems tiene solución. Detalle en `Mejoras de la reparacion/informe_todas_posiciones.md`. |

## Experimento 13. Diseño de la reparación iterativa con brecha 2–3

| Celda | Contenido |
|---|---|
| **Fecha** | Martes 15 de diciembre de 2026 |
| **Quién** | Ignacio Carrillo, computadora personal |
| **Qué se probó** | Una reparación guiada iterativa: tras cada posición eliminada vuelve a reparar, y después de las 12 posiciones de siempre prueba el resto, con los mismos 0,75 s en total. Se comparó a 75 s con el original y con la guiada actual en pares con brecha 2 o 3. |
| **Datos o instancias** | 48 pares de diseño con brecha 2 o 3 (24 y 24), todos de separation-03, elegidos con `seleccionar_brecha23.py`; 144 corridas. |
| **Semilla y versión** | Selección con semilla 20261217; orden de los brazos con 20261211 + rango. Scripts `reparacion_iterativa.py`, `ejecutar_brecha23.py` y `analizar_certificacion.py` (copia con el brazo iterativo); binario `buildplain`. Huellas en `Brecha 2-3/huellas.txt`. |
| **Resultado y conclusión** | Sin fallas. Certificados a 75 s: original 31, guiada 34 e iterativa 38; RMST de 39,9, 35,0 y 28,1 s. Frente al original, 7 a 0 en casos decisivos (p = 0,016); frente a la guiada, 4 a 0 (p = 0,125). La ganancia se concentra en la brecha 2. En 8 pares la iterativa llegó a la LB y todos certificaron. Ninguna UB empeoró, y cuando los tres certifican el costo mediano es de +0,2 s. **Conclusión:** el efecto va en la dirección esperada y la implementación funciona; el protocolo se mantiene sin cambios para la evaluación de 97 pares. |

## Experimento 14. Evaluación confirmatoria de la reparación iterativa con brecha 2–3

| Celda | Contenido |
|---|---|
| **Fecha** | Martes 15 de diciembre de 2026 |
| **Quién** | Ignacio Carrillo, computadora personal |
| **Qué se probó** | El original, la guiada actual y la iterativa a 75 s, con el protocolo congelado. H1: la iterativa supera al original. H2: la iterativa supera a la guiada. Prueba del signo con α = 0,05 y corrección de Holm. |
| **Datos o instancias** | 97 pares de evaluación con brecha 2 o 3 (97 bases nunca usadas); 291 corridas. |
| **Semilla y versión** | Selección con semilla 20261217; orden de los brazos con 20261211 + rango. Huellas congeladas y verificadas en `Brecha 2-3/huellas.txt`. |
| **Resultado y conclusión** | Sin fallas. Certificados a 75 s: original 57/97, guiada 59 e iterativa 75; RMST de 39,5, 39,1 y 25,9 s. H1: 18 a 0 en casos decisivos (p Holm = 1,5·10⁻⁵), ΔRMST −13,6 s. H2: 16 a 0 (p Holm = 3,1·10⁻⁵), ΔRMST −13,1 s. Ninguna UB empeoró; cuando los tres certifican, el costo mediano es de +0,2 s. **Conclusión:** la reparación iterativa extiende el beneficio a las brechas 2 y 3. La guiada de un solo paso no sirve allí (2 a 0 frente al original). |

## Experimento 15. Reparación iterativa con más presupuesto

| Celda | Contenido |
|---|---|
| **Fecha** | Miércoles 16 de diciembre de 2026 |
| **Quién** | Ignacio Carrillo, computadora personal |
| **Qué se probó** | Fuera de PrecPack: si la reparación iterativa sigue avanzando hacia la LB cuando se le dan 5 o 20 s en lugar de 0,75 s. |
| **Datos o instancias** | Los 22 pares de la evaluación con brecha 2–3 que la iterativa no certificó: 14 con avance parcial y 8 sin avance. |
| **Semilla y versión** | Vecindario guiado determinista; CP-SAT con random_seed 1. Scripts `verificar_mas_tiempo.py` y `reparacion_iterativa.py`. |
| **Resultado y conclusión** | Con 0,75 s ninguno llega a la LB; con 5 s llega 1 y con 20 s, 2 (1000_157 y 1000_155). En 6 pares se agota toda la lista de vecindarios sin solución. **Conclusión:** el presupuesto no es el cuello de botella, sino el último paso hasta la LB; un presupuesto renovable no se justifica. Detalle en `Brecha 2-3/informe_mas_tiempo.md`. |

## Experimento 16. Diseño de la reparación iterativa con brecha 4–6

| Celda | Contenido |
|---|---|
| **Fecha** | Miércoles 16 de diciembre de 2026 |
| **Quién** | Ignacio Carrillo, computadora personal |
| **Qué se probó** | La reparación iterativa, sin cambios (0,75 s), frente al original a 75 s, en pares con brecha de 4 a 6 posiciones. |
| **Datos o instancias** | 53 pares de diseño con brechas 4, 5 y 6 (20, 14 y 19), elegidos con `seleccionar_brecha46.py`; 106 corridas. |
| **Semilla y versión** | Selección con semilla 20261218; orden de los brazos con 20261211 + rango. Scripts `ejecutar_brecha46.py` y `Brecha 2-3/reparacion_iterativa.py`; binario `buildplain`. Huellas en `Brecha 4-6/huellas.txt`. |
| **Resultado y conclusión** | Sin fallas. Certificados a 75 s: original 31/53 e iterativa 33/53; RMST de 47,6 y 45,5 s; casos decisivos 2 a 0 (p = 0,5). La iterativa nunca llegó a la LB: en 38 pares avanzaba cuando se agotaron los 0,75 s. Mejoró la UB en 10 pares sin empeorar ninguna. **Conclusión:** con brecha 4–6 el efecto es pequeño y el presupuesto limita. No se corrió la evaluación. |

## Experimento 17. Reparación iterativa con más presupuesto en brecha 4–6

| Celda | Contenido |
|---|---|
| **Fecha** | Miércoles 16 de diciembre de 2026 |
| **Quién** | Ignacio Carrillo, computadora personal |
| **Qué se probó** | Fuera de PrecPack: si 5 o 20 s de reparación iterativa, en vez de 0,75 s, llevan la UB hasta la LB en los pares con brecha 4–6. |
| **Datos o instancias** | Los 53 pares del diseño con brecha 4–6, desde la última solución reparada (o la asignación final si no hubo pasos). |
| **Semilla y versión** | Vecindario guiado determinista; CP-SAT con random_seed 1. Scripts `verificar_mas_tiempo46.py` y `Brecha 2-3/reparacion_iterativa.py`. |
| **Resultado y conclusión** | La UB baja en 1, 13 y 22 pares con 0,75, 5 y 20 s, pero ninguno llega a la LB que no hubiera alcanzado ya; la brecha restante media pasa de 2,57 a 2,09. En 12 de los 33 pares certificados el óptimo supera la LB inicial. **Conclusión:** más presupuesto no basta. No se corre la evaluación de 107 pares; la extensión queda en brechas de 1 a 3, y la de 4–6 se informa como resultado negativo. |

## Experimento 18. Robustez con límite de 300 s

| Celda | Contenido |
|---|---|
| **Fecha** | Miércoles 16 de diciembre de 2026 |
| **Quién** | Ignacio Carrillo, computadora personal |
| **Qué se probó** | Si la ventaja a 75 s es solo adelanto: el original y el método (guiada en brecha 1, iterativa en brecha 2–3) con límite de 300 s, en los pares que el original no certificó a 75 s. Protocolo congelado antes de correr (`Robustez 300s/PROTOCOLO.md`). |
| **Datos o instancias** | 107 pares de las dos evaluaciones confirmatorias: 54 decisivos a 75 s y 53 en que ninguno certificó. 214 corridas, 0 fallas. |
| **Semilla y versión** | PrecPack e1c4291 (`buildplain`), 4 GiB por proceso, 3 procesos en paralelo; orden de brazos `random.Random(20261211 + rango)`. Scripts `ejecutar_robustez.py` y `analizar_robustez.py`. |
| **Resultado y conclusión** | Con 300 s, el original alcanza solo 12 de los 54 decisivos (8 de 36 en brecha 1 y 4 de 18 en brecha 2–3), con mediana de 100–136 s, frente a unos 3 s del método. En 39 de los 54 el original se queda sin memoria (mediana 125 s). En los "ninguno", ambos certifican casi los mismos pares (7 y 7; 7 y 8). Población completa a 300 s: brecha 1, 127 frente a 99 de 151, 28–0, p = 7,5e-9, RMST 60,3 frente a 126,3 s; brecha 2–3, 83 frente a 68 de 97, 16–1, p = 2,7e-4, RMST 66,2 frente a 115,6 s. Corridas sin memoria: original 70, guiada 18, iterativa 11. **Conclusión:** la ventaja se mantiene a 300 s. En la mayoría de los decisivos el método certifica casos que el original no resuelve con 300 s y 4 GiB, no solo los adelanta. |

## Experimento 19. Vecindario por proximidad

| Celda | Contenido |
|---|---|
| **Fecha** | Jueves 17 de diciembre de 2026 |
| **Quién** | Ignacio Carrillo, computadora personal |
| **Qué se probó** | Fuera de PrecPack: si dejar que CP-SAT elija qué ítems mover, en un modelo global que parte del incumbente factible, encuentra la solución en la LB donde la reparación no la encuentra. Es la búsqueda por proximidad de Fischetti y Monaci (2014) adaptada a CP-SAT. Protocolo congelado (`Proximidad/PROTOCOLO.md`). Un sondeo previo mostró que la proximidad pura, que pide UB − 1 desde una pista infactible, no encuentra ninguna solución en 10–15 s. |
| **Datos o instancias** | 74 pares que la reparación no certificó a 75 s: 52 de brecha 1 (21 de clase A, con solución conocida, y 31 de clase C, sin decidir) y 22 de brecha 2–3. 222 corridas sin fallas. |
| **Semilla y versión** | CP-SAT 9.15 con random_seed 1. Tres variantes con 20 s: C, el control con todas las posiciones o la iterativa, con 1 worker; V1, vaciar las posiciones sobre la LB, con 8 workers; V2, V1 más una penalización por ítem movido, con 8 workers. Scripts `probar_proximidad.py` y `analizar_proximidad.py`. |
| **Resultado y conclusión** | Llegan a la LB a 20 s: C en 8 pares (5 de brecha 1 y 3 de brecha 2–3); V1 y V2 en 5, todos de brecha 2–3 y ninguno de brecha 1. Hay 3 rescates nuevos frente a C (500_237, 1000_377 y 1000_396, entre 0,4 y 3,4 s con V1), y juntas C y V1 llegan a 11 de 74. V2 resuelve los mismos pares que V1, pero más lento. **Conclusión:** se cumple justo la regla prefijada de seguir (al menos 3 rescates nuevos). La ventaja viene del modelo global de CP-SAT, que parte de una solución factible, y no del término de proximidad; complementa a la reparación solo en brecha 2–3 y requiere 8 workers y de 1 a 4 s. Es candidata a fase final multihilo después de la iterativa, sin pares nuevos para confirmarla. Detalle en `Proximidad/informe_proximidad.md`. |

## Experimento 20. Controles que aíslan la idea (fase 2 de la respuesta a la revisión)

| Celda | Contenido |
|---|---|
| **Fecha** | Viernes 18 de diciembre de 2026 |
| **Quién** | Ignacio Carrillo, computadora personal |
| **Qué se probó** | Si lo que aporta es el **vecindario guiado** y no CP-SAT en sí, y si basta un solo método. Se agregaron dos controles: CP-SAT sobre el modelo completo (todos los ítems, posiciones en [1, LB], 1 worker) y la iterativa con vecindarios aleatorios. Además se comparó la iterativa con la guiada en brecha 1 y se volvió a correr el método en la misma sesión. Protocolo congelado (`Respuesta revision/Fase 2/PROTOCOLO.md`). |
| **Datos o instancias** | Los mismos pares de las evaluaciones confirmatorias: 151 de brecha 1 (brazos global, iterativa y guiada) y 97 de brecha 2–3 (global, iterativa aleatoria e iterativa). 744 corridas, 0 fallas. |
| **Semilla y versión** | PrecPack e1c4291 (`buildplain`), 75 s, 24 GiB y 4 procesos. CP-SAT 9.15 con random_seed 1; vecindario aleatorio con `random.Random(20261211 + rango)`. Holm sobre 4 controles; bootstrap por instancia base con 10.000 remuestreos (semilla 20261217). Scripts `ejecutar_fase2.py`, `reparacion_fase2.py` y `analizar_fase2.py`. |
| **Resultado y conclusión** | **Brecha 1:** el método certifica 120; el modelo global, 102 (18–0, p Holm = 1,5e-5, ΔRMST −11,0 s); la reparación aleatoria, 104 (16–0). **Brecha 2–3:** la iterativa certifica 75; la iterativa aleatoria, 61 (14–0, p Holm = 2,4e-4); el modelo global, 59 (17–1). La única pérdida es 500_237, el mismo par que rescata V1 en el experimento 19. **Un solo método:** en brecha 1, la iterativa certifica 121 y la guiada 120 (1–0, ΔRMST −0,51 s [−1,52; +0,01]), así que se cumple la regla. **Reproducibilidad:** 0 pares cambian de certificado. La familia 0–1 sigue sin efecto significativo (p Holm = 0,5). **Conclusión:** la ventaja viene del vecindario guiado, porque le gana tanto a CP-SAT sobre el modelo completo como a la misma iterativa con vecindarios aleatorios. Desde ahora se presenta un único método, la reparación iterativa guiada, para las brechas 1 a 3. |

## Experimento 21. Robustez a 300 s con 12 GiB (fase 4 de la respuesta a la revisión)

| Celda | Contenido |
|---|---|
| **Fecha** | Viernes 18 de diciembre de 2026 |
| **Quién** | Ignacio Carrillo, computadora personal |
| **Qué se probó** | Si los decisivos en que el original agotó la memoria en el experimento 18 se resuelven con más memoria. Opción (b) del plan: un proceso, tope de 12 GiB, solo los decisivos. Protocolo congelado (`Robustez 12GiB/PROTOCOLO.md`). |
| **Datos o instancias** | Los 39 decisivos en que el original terminó en MEMORY_LIMIT con 4 GiB (27 de brecha 1 y 12 de brecha 2–3). 39 corridas del original, 0 fallas, 3,15 h. Las corridas del método se reutilizan del experimento 18. |
| **Semilla y versión** | PrecPack e1c4291 (`buildplain`), 300 s, 12 GiB, 1 proceso fijado al núcleo 0. Scripts `ejecutar_12gib.py` y `analizar_12gib.py`. |
| **Resultado y conclusión** | De las 39: 30 TIME_LIMIT, 3 OPTIMAL (115–265 s) y 6 MEMORY_LIMIT; pico mediano 9,5 GiB. En los 54 decisivos: el original certifica 15 (adelanto: 10 de brecha 1 y 5 de brecha 2–3), agota los 300 s en 33 (23 y 10) y se queda sin memoria en 6 (3 y 3). El método certifica los 54 en unos 3 s. **Conclusión:** con más memoria, la falta de memoria del original se convierte casi siempre en falta de tiempo. En 33 de 54 decisivos el método certifica casos que el original no resuelve con 300 s y 12 GiB; resultado intermedio, porque la referencia es 24 GiB. |

## Análisis A4. Por qué la familia 0–1 no responde (sin corridas nuevas)

| Celda | Contenido |
|---|---|
| **Fecha** | Lunes 21 de diciembre de 2026 |
| **Quién** | Ignacio Carrillo, computadora personal |
| **Qué se probó** | Análisis posterior, no confirmatorio: por qué la reparación casi no tiene efecto en la familia 0–1. Se midió la estructura de los 3.150 pares del cribado (cota de capacidad ⌈Σw/C⌉, cota de camino con los pesos t_ij y holgura en la LB) y se cruzó con la telemetría de la guiada con brecha 1 y con el diagnóstico de los pares sin certificar. |
| **Datos o instancias** | Cribado completo (3.150 pares), evaluación (151) y diseño (92) con brecha 1, diagnóstico de 52 pares; instancias Otto y grafos BPP-GP de PrecPack. Script `Familia 0-1/analizar_familia.py`, 42 s. |
| **Semilla y versión** | Sin aleatoriedad. Datos de PrecPack e1c4291 ya registrados. Huellas: `analizar_familia.py` b44041ab…, `estructura_pares.csv` b5158c6e…, `informe_familia.md` 23213f96…. |
| **Resultado y conclusión** | En 0–1 con brecha 1, la LB es siempre la cota de capacidad y la holgura mediana es de 0,16 posiciones (0,56 en 0–3). La mitad de los arcos tiene separación 0 y los vecindarios nunca fallan por ventana (0 % frente a 69 % en 0–3). El 87 % de los intentos termina en INFEASIBLE y la reparación se acepta en el 18 % de los pares (53 % en 0–3), aunque en 11 de los 35 sin certificar existe la solución. Con la misma holgura, 0–1 sigue aceptando menos. La brecha en 0–1 es bimodal: 0 o 1, o bien 4 o más (mediana 28); casi no hay brecha 2–3. **Conclusión:** en 0–1 el obstáculo es empaquetar casi sin holgura, y un vecindario local guiado por precedencias no captura ese reacomodo. Una variante para 0–1 tendría que elegir el vecindario por capacidad o usar un modelo de empaquetado más global. Detalle en `Familia 0-1/informe_familia.md`. |

## Experimento 22. Vecindarios por capacidad para la familia 0–1 (criba de diseño)

| Celda | Contenido |
|---|---|
| **Fecha** | Lunes 21 de diciembre de 2026 |
| **Quién** | Ignacio Carrillo, computadora personal |
| **Qué se probó** | Seguimiento del análisis A4: si elegir el vecindario por capacidad, en lugar de por precedencias, permite reparar los pares 0–1 con brecha 1. Criba fuera de PrecPack sobre los incumbentes del punto de reparación, sin protocolo congelado (decide si vale la pena una prueba integrada). |
| **Datos o instancias** | Los 38 pares 0–1 del diseño con brecha 1 (incumbentes capturados de nuevo con PrecPack). La evaluación no se tocó. 38 × (5 brazos × 2 presupuestos + 2 × 2) corridas, unos 12 min en 4 procesos. |
| **Semilla y versión** | PrecPack e1c4291 hasta el punto de reparación; CP-SAT 9.15, 1 worker, random_seed 1; brazo azar con `random.Random(20261221 + número de instancia)`. Scripts `capturar_incumbentes.py`, `vecindario_capacidad.py` y `probar_capacidad.py` en `Familia 0-1/`. |
| **Resultado y conclusión** | Llegan a la LB a 0,75 s: iterativa 8 (igual que en la prueba integrada), huecos 10 (2–0), mixto 9, azar 7, bloque contiguo 4; a 5 s, huecos y mixto 10; bloque sin tope por llamada, 8 a 20 s. Todas juntas: 12 de 38. Los vecindarios por espacio libre fallan por capacidad (66 % CAPACITY_INFEASIBLE): las precedencias con ítems fijos cercanos encierran a los ítems de la posición eliminada. Los bloques contiguos de hasta 320 ítems se prueban infactibles (92 %). **Conclusión:** en 0–1 la solución en la LB requiere un reacomodo global que no cabe en un vecindario local. La ganancia (+2 de 38) no justifica una prueba integrada; la limitación queda documentada con su mecanismo. Detalle en `Familia 0-1/informe_diseno_capacidad.md`. |

## Experimento 23. CP-SAT sobre el modelo completo con más presupuesto (fase B1 de la respuesta a la revisión de seguimiento)

| Celda | Contenido |
|---|---|
| **Fecha** | Lunes 21 de diciembre de 2026 |
| **Quién** | Ignacio Carrillo, computadora personal |
| **Qué se probó** | Si la ventaja sobre el control global se debe solo al presupuesto de 0,75 s. En el punto de reparación se da a CP-SAT el modelo completo con 20 s y se mide cuántos pares llegan a la LB a 0,75, 5 y 20 s. Protocolo congelado (`Fase B seguimiento/PROTOCOLO.md`). |
| **Datos o instancias** | Los 36 pares decisivos entre el método y el control global en la fase 2: 32 de 0–3 en que ganaba el método (principal), 3 de 0–1 y 1 en que ganaba el global (500_237). El incumbente coincide con el de la fase 2 en 35 de 36. 36 corridas, 0 fallas, 3,5 min. |
| **Semilla y versión** | PrecPack e1c4291 (`buildplain`) hasta el punto de reparación, 24 GiB; `reparar_global` sin cambios, 20 s, 1 worker, random_seed 1. Scripts `seleccionar_b1.py` y `b1_global.py`; huellas en `huellas.txt`. |
| **Resultado y conclusión** | En los 32 pares principales, el modelo completo llega a la LB en 0 a 0,75 s, 0 a 5 s y 3 a 20 s (500_162, 500_166 y 500_302, entre 9 y 15 s); los otros 29 siguen UNKNOWN. En 0–1 llega 1 de 3 (1000_441, 2,3 s). **Lectura prefijada (3 de 32 = 9 % ≤ 1/3):** el modelo completo no alcanza al método ni con 27 veces su presupuesto; el vecindario guiado no es solo una cuestión de presupuesto. |

## Experimento 24. Semillas de CP-SAT (fase B2 de la respuesta a la revisión de seguimiento)

| Celda | Contenido |
|---|---|
| **Fecha** | Lunes 21 de diciembre de 2026 |
| **Quién** | Ignacio Carrillo, computadora personal |
| **Qué se probó** | Si el resultado de la fase 2 depende de la semilla de CP-SAT en el subproblema de reparación (fija en 1). Se repite el brazo de la iterativa guiada con las semillas 2 y 3 y se compara con los controles de la fase 2. |
| **Datos o instancias** | Los mismos pares de la fase 2: 151 de brecha 1 y 97 de brecha 2–3. 4 corridas de evaluación (2 semillas × 2 brechas), 496 corridas de PrecPack, 0 fallas, 50 min. |
| **Semilla y versión** | PrecPack e1c4291 (`buildplain`), 75 s, 24 GiB y 4 procesos. La semilla de CP-SAT se reemplaza al resolver por `SEMILLA_CPSAT` (comprobado también en los procesos hijos). Holm sobre 4 controles; bootstrap por instancia base como en la fase 2. Script `ejecutar_b2.py`, análisis `analizar_fase_b.py`. |
| **Resultado y conclusión** | **Brecha 1:** el método certifica 121, 121 y 122 de 151 con las semillas 1, 2 y 3; frente al control más fuerte (reparación aleatoria) gana 17–0, 17–0 y 18–0 (p Holm ≤ 1,5e-5), y frente al global 19–0, 19–0 y 20–0. **Brecha 2–3:** certifica 75, 74 y 76 de 97; frente a la iterativa aleatoria 14–0, 13–0 y 15–0 (p Holm ≤ 4,9e-4), frente al global 17–1, 16–1 y 18–1. Cambian de certificado entre semillas 2 de 151 y 7 de 97 pares. **Lectura prefijada:** robusta; con cada semilla y en cada evaluación el método supera a cada control con p Holm < 0,05. |

## Experimento 25. Réplica fuera de la muestra con 250 ítems (fase B3 de la respuesta a la revisión de seguimiento)

| Celda | Contenido |
|---|---|
| **Fecha** | Lunes 21 de diciembre de 2026 |
| **Quién** | Ignacio Carrillo, computadora personal |
| **Qué se probó** | Si el resultado se replica en pares que nunca se cribaron: las instancias de 250 ítems de la familia 0–3. Cribado, selección de todos los pares con brecha 1–3 y evaluación de tres brazos (original, iterativa guiada e iterativa aleatoria). |
| **Datos o instancias** | 525 pares de 250 ítems cribados (0 fallas): 63 con brecha 1–3 (38 con brecha 1, 9 con 2 y 16 con 3). 189 corridas de evaluación, 0 fallas; cribado y evaluación en 13 min. |
| **Semilla y versión** | PrecPack e1c4291 (`buildplain`), 75 s, 24 GiB y 4 procesos. Rangos con `random.Random(20261222)`; orden de brazos y vecindario aleatorio con `20261211 + rango`. Holm sobre 2 comparaciones. Script `ejecutar_b3.py`. |
| **Resultado y conclusión** | Los tres brazos certifican 60 de 63; los mismos 3 pares agotan los 75 s en todos. No hay ningún caso decisivo (0–0 frente a ambos controles); ΔRMST −0,49 s [−2,26; +0,48] frente al original y −0,59 s [−2,26; +0,32] frente a la aleatoria. La reparación se acepta en 16 pares con el método y en 4 con la aleatoria, pero con 250 ítems el BBR del original cierra la brecha igual. **Lectura prefijada:** potencia insuficiente (menos de 6 decisivos); se informa como descriptivo. **Conclusión:** con 250 ítems la reparación no hace daño pero tampoco es necesaria; la réplica fuera de la muestra en pares donde el original sí tiene dificultad queda pendiente. |

## Experimento 26. Diagnóstico de brecha ≥ 4 (fase C de la respuesta a la revisión de seguimiento)

| Celda | Contenido |
|---|---|
| **Fecha** | Lunes 21 de diciembre de 2026 |
| **Quién** | Ignacio Carrillo, computadora personal |
| **Qué se probó** | Si en los pares con brecha ≥ 4 falta la solución o la cota inferior es débil, para elegir entre las líneas B1 (solución) y B2 (cota). Protocolo congelado (`Diagnostico brecha 4+/PROTOCOLO.md`). |
| **Datos o instancias** | 42 pares sorteados, 7 por familia × banda de brecha (4–9, 10–29, ≥30), sin pares usados antes. 42 corridas de PrecPack y 26 de CP-SAT (los pares que PrecPack no certificó), 0 fallas. |
| **Semilla y versión** | Sorteo con `random.Random(20261221)`. Etapa 1: PrecPack e1c4291 (`buildplain`), 600 s, 4 GiB, 3 procesos. Etapa 2: CP-SAT 9.15 global (`vaciar`), 8 workers, 60 s, random_seed 1. Scripts `seleccionar.py`, `ejecutar.py`, `analizar.py` y, posterior, `analisis_complementario.py`. |
| **Resultado y conclusión** | Lectura prefijada **MIXTA** en ambas familias: la LB cierra 0,24 (0–1) y 0,17 (0–3) de la brecha y la UB 0,46 y 0,48. Certifican 17 de 42: los 14 de la banda 4–9 y 3 de los 28 de brechas mayores. En 0–3 con brecha 4–9 el óptimo suele ser la LB inicial (4 de 7). CP-SAT global mejora la UB en 4 pares; en 750_229 llega al óptimo en 1 s, cuando PrecPack seguía en 118. Análisis posterior: la brecha ≥ 4 mezcla dos regímenes. En el **habitual** (4,5–7 ítems por posición) certifican 16 de 17. En el de **ítems grandes** (la mitad mayores que C/2, 2 ítems por posición, LB0 ≈ número de ítems grandes) certifica 1 de 25, 20 agotan 4 GiB y la brecha final mediana por estrato sigue en 7–20; ese régimen es el 39 % de los 3.150 pares. **Conclusión:** ni B1 ni B2 por separado. El problema abierto más grande es el régimen de ítems grandes, que pide ambas cotas y una formulación que aproveche un ítem grande por posición. Con 4 GiB, el cierre por la LB es un mínimo. Detalle en `informe.md` e `informe_complementario.md`. |

## Experimento 27. Cota por emparejamiento y haz para ítems grandes (exploratorio)

| Celda | Contenido |
|---|---|
| **Fecha** | Martes 22 de diciembre de 2026 |
| **Quién** | Ignacio Carrillo, computadora personal |
| **Qué se probó** | Si una cota por emparejamiento fraccionario con conflictos de precedencia y una búsqueda en haz reducen la brecha en el régimen de ítems grandes. Sin protocolo congelado. |
| **Datos o instancias** | Cota: 1.090 pares con n/LB < 2,5. Haz: los 25 pares de ítems grandes del experimento 26 y los 22 de `Medicion/diseno`. |
| **Semilla y versión** | Haz en C++ (1 hilo, 8 s, semilla 1; 40 s y semillas 1 y 2 en 5 pares). Carpeta `Propuestas nuevas/emparejamiento/`. |
| **Resultado y conclusión** | La cota es válida en 599 casos con óptimo conocido, tarda centésimas y mejora la LB inicial en 1.018 de 1.090 pares (mediana +9). Brecha mediana: 6 frente a 11 de PrecPack a 600 s y 4 GiB (25 pares), y 7 frente a 12 a 75 s (22 pares). Un par que PrecPack dejó abierto se cierra: 750_326 0–1, óptimo 392. Propagar la cota por las precedencias y aplicar la reparación actual casi no aportan. **Conclusión:** seguir; reduce la brecha, pero todavía casi no certifica. Falta integrarlo y evaluarlo con protocolo en pares nuevos. |

## Experimento 28. CP-SAT global seguido de la reparación (brecha ≥ 4, 0–3)

| Celda | Contenido |
|---|---|
| **Fecha** | Martes 22 de diciembre de 2026 |
| **Quién** | Ignacio Carrillo, computadora personal |
| **Qué se probó** | Si CP-SAT global (sin pista, hasta 5 s) antes de la reparación permite llegar a la LB en pares 0–3 de ítems chicos con brecha ≥ 4, frente a la reparación sola. 1 hilo y 20 s por brazo, fuera de PrecPack. Protocolo congelado (`Global y reparacion/PROTOCOLO.md`). |
| **Datos o instancias** | 40 pares sin usar, 20 con brecha 4–9 y 20 con ≥ 10. 0 fallas, 4 min. |
| **Semilla y versión** | Sorteo `random.Random(20261222)`; CP-SAT 9.15, random_seed 1; incumbentes de PrecPack e1c4291 (`buildplain`). Scripts `probar.py` y `analizar.py`; huellas en `huellas.txt`. |
| **Resultado y conclusión** | Global + reparación llega a la LB en 9 pares y la reparación sola en 0 (9–0, p = 0,004). **Lectura prefijada: seguir.** Los 9 los cierra CP-SAT solo, en menos de 4 s; la reparación no agrega cierres, así que la idea de la cadena no se sostiene. Posterior: los 9 tienen más de 6 ítems por posición; PrecPack solo cierra 4 de ellos en 75 s, así que el aporte nuevo es de 5 de 40. El global sin pista no llega a la LB en ninguno de los 32 pares 0–3 de B1 que ganaba el método: ese control se mantiene. **Conclusión:** global para brecha ≥ 4 con muchos ítems por posición y reparación para brecha 1–3 son complementarios; falta confirmarlo integrado en PrecPack. |

## Experimento 29. CP-SAT global integrado en PrecPack (brecha ≥ 4, 6 o más ítems por posición)

| Celda | Contenido |
|---|---|
| **Fecha** | Martes 22 de diciembre de 2026 |
| **Quién** | Ignacio Carrillo, computadora personal |
| **Qué se probó** | Si CP-SAT global sin pista (hasta 5 s) en el punto de reparación, cuando la brecha es ≥ 4 y n/LB ≥ 6, certifica pares que PrecPack no certifica a 75 s. Control sin CP-SAT: búsqueda en haz con la misma regla y tope. Protocolo congelado (`Global integrado/PROTOCOLO.md`). |
| **Datos o instancias** | Los 86 pares sin usar que cumplen la regla: 37 de 0–3 y 49 de 0–1. 258 corridas, 0 fallas, 41 min. |
| **Semilla y versión** | PrecPack e1c4291 (`buildplain`), 75 s, 24 GiB, 4 procesos; CP-SAT 9.15, 1 hilo, random_seed 1. Orden de brazos con `20261211 + rango`. Huellas en `huellas.txt`. |
| **Resultado y conclusión** | **0–3 (principal):** certifican original 9, global 26 y haz 13 de 37. Global frente a original 17–0 (p = 1,5e-5), ΔRMST −32,1 s [−43,6; −20,7]; frente al haz 13–0 (p = 2,4e-4). **Lectura prefijada: se confirma, y CP-SAT supera al haz.** Los 17 se certifican en 4–8 s, y en 15 el original nunca mejoró su UB. **0–1 (secundaria):** el global no certifica ninguno más y cuesta 3,0 s en promedio; el haz gana 4–0 (p = 0,12). **Conclusión:** la propuesta se amplía a brecha ≥ 4 en 0–3 con muchos ítems por posición. Los pares ganados vienen de pocas configuraciones de Otto; faltan otras semillas y saber qué componente de CP-SAT da la solución. |

## Experimento 30. Qué parte de CP-SAT daba las soluciones: una regla de lista (exploratorio)

| Celda | Contenido |
|---|---|
| **Fecha** | Martes 22 de diciembre de 2026 |
| **Quién** | Ignacio Carrillo, computadora personal |
| **Qué se probó** | Por qué CP-SAT global cierra pares 0–3 con brecha ≥ 4 en 1–2 s (experimentos 28 y 29), y si una regla de lista sin CP-SAT logra lo mismo. Posterior, sin protocolo congelado. |
| **Datos o instancias** | Registros de CP-SAT en 12 pares; reglas de lista en los 86 pares del experimento 29 y en los 3.150 de la población; regla integrada en los 37 pares 0–3 y en los 12 de 0–1 que el original no certificó (49 corridas, 0 fallas, 7 min). |
| **Semilla y versión** | PrecPack e1c4291 (`buildplain`), 75 s, 4 procesos; regla determinista (cola más larga, luego más pesado; directa e inversa). Carpeta `Mecanismo CP-SAT/`. |
| **Resultado y conclusión** | CP-SAT llega a la LB con una construcción voraz (0–3 conflictos). La regla, en milisegundos, certifica 27 de 37 en 0–3 (CP-SAT 26, haz 13, original 9) y 4 de los 12 de 0–1 (CP-SAT 0, haz 4). Llega a la LB en 124 de 169 pares 0–3 donde la LB es la del camino más largo y en 8 de 432 donde no. Reproduce 0 de los 37 pares ganados por la reparación con brecha 1 y 3 de los 18 con brecha 2–3. **Conclusión:** el efecto del experimento 29 no se debe a CP-SAT; el brazo global se reemplaza por la regla, que es clásica y no es una contribución nueva. La reparación sigue siendo necesaria donde manda la capacidad, pero hay que compararla con PrecPack + regla. |

## Experimento 31. Reparación desde la solución de la regla de cola

| Celda | Contenido |
|---|---|
| **Fecha** | Martes 22 de diciembre de 2026 |
| **Quién** | Ignacio Carrillo, computadora personal |
| **Qué se probó** | Si la reparación guiada cierra los pares que la regla de cola (experimento 30) baja de brecha ≥ 4 a 1–3. Exploratorio, fuera de PrecPack, con criterio fijado antes de correr (`Regla y reparacion/PROTOCOLO.md`). |
| **Datos o instancias** | 102 pares 0–3 con 2,5 o más ítems por posición, sin los reservados. 0 fallas, 3 min. |
| **Semilla y versión** | Guiada a 0,75 s y 5 s; aleatoria iterativa a 5 s con semilla `20261224 + índice`. CP-SAT 9.15, 1 hilo. |
| **Resultado y conclusión** | Ninguna variante llega a la LB en ningún par (0 de 102). A 5 s la guiada mejora la regla en 6 pares y la aleatoria en 5. En 8 de los 14 pares con óptimo conocido el óptimo es la LB, así que el fallo no se explica solo por la cota. **Lectura prefijada: parar.** La regla y la reparación no se encadenan; la reparación queda en brecha 1–3 desde la solución de PrecPack. |

## Experimento 32. Reparación frente a PrecPack con la regla de cola

| Celda | Contenido |
|---|---|
| **Fecha** | Martes 22 de diciembre de 2026 |
| **Quién** | Ignacio Carrillo, computadora personal |
| **Qué se probó** | Si la reparación guiada mantiene su ventaja cuando PrecPack ya incluye la regla de cola (experimento 30). Protocolo congelado antes de lanzar (`Comparacion con regla/PROTOCOLO.md`). |
| **Datos o instancias** | Los 248 pares de la fase 2 (151 de brecha 1 y 97 de brecha 2–3): 78 corridos de nuevo y 170 reutilizados, donde la regla no cambia la solución inicial. |
| **Semilla y versión** | PrecPack e1c4291, CP-SAT 9.15, 75 s, 24 GiB, 4 procesos. 156 corridas, 0 fallas, 13 min. |
| **Resultado y conclusión** | Brecha 1: 121 frente a 84 certificados, 37–0 (p Holm = 2,9e-11), ΔRMST −20,4 s. Brecha 2–3: 79 frente a 65, 14–0 (p Holm = 1,2e-4), ΔRMST −10,6 s. **Lectura prefijada: se sostiene en las dos.** La regla quita 4 de las 18 victorias de brecha 2–3 y ninguna de brecha 1. No es una réplica: los pares son los mismos de la fase 2. |

## Experimento 33. Réplica en instancias con desfases nuevos (familia 0–3)

| Celda | Contenido |
|---|---|
| **Fecha** | Miércoles 23 de diciembre de 2026 |
| **Quién** | Ignacio Carrillo, computadora personal |
| **Qué se probó** | Si la ventaja de la reparación frente a PrecPack con la regla de cola (experimento 32) se repite en instancias nunca corridas. Método sin cambios y protocolo congelado antes de lanzar (`Replica con desfases nuevos/PROTOCOLO.md`). |
| **Datos o instancias** | 1.575 instancias nuevas: ítems y arcos de Otto (500, 750 y 1.000 ítems) con desfases sorteados de nuevo, uniformes en {0, 1, 2, 3}. Motivo: no quedaban pares originales sin usar, y los grafos originales comparten una misma secuencia de desfases por tamaño (`revision.md`). El cribado dejó 155 pares con brecha 1 y 136 con brecha 2–3. |
| **Semilla y versión** | Desfases con `random.Random("20261223-<n>-<k>")`; rangos con 20261224. PrecPack e1c4291, CP-SAT 9.15, 75 s, 24 GiB, 4 procesos. 582 corridas, 0 fallas, 1 h 22 min con el cribado. |
| **Resultado y conclusión** | Brecha 1: 134 frente a 91 certificados, 43–0 (p Holm = 4,5e-13), ΔRMST −23,3 s. Brecha 2–3: 103 frente a 94, 9–0 (p Holm = 0,0039), ΔRMST −4,6 s. **Lectura prefijada: se confirma en las dos.** En brecha 2–3 el efecto es menor que en el experimento 32 y 8 de los 9 casos vienen de bases que ya tenían brecha 1–3. Solo los desfases son nuevos, no los ítems ni los arcos. |

## Experimento 34. Reoptimización por ventanas para ítems grandes (exploratorio)

| Celda | Contenido |
|---|---|
| **Fecha** | Miércoles 23 de diciembre de 2026 |
| **Quién** | Ignacio Carrillo, computadora personal |
| **Qué se probó** | Si rehacer ventanas de posiciones contiguas en una posición menos mejora el haz del experimento 27. Exploratorio, fuera de PrecPack y sin protocolo congelado (`Propuestas nuevas/emparejamiento/informe.md`). |
| **Datos o instancias** | 47 pares de ítems grandes: 25 para ajustar y 22 para comprobar con la configuración ya fijada. Además, 22 instancias con solución conocida para separar el efecto de la cota y el de la búsqueda. |
| **Semilla y versión** | Semilla 1 (2 en las repeticiones), 1 hilo, 8 s, 8 procesos a la vez. |
| **Resultado y conclusión** | En los 22 pares de comprobación mejora la UB de PrecPack a 75 s en los 22 y la brecha mediana baja de 12 a 5 (8 con el haz solo). Cierra dos pares nuevos: 750_178 (0–3) en 393 y 750_196 (0–1) en 391. Más tiempo casi no ayuda. **Lectura: seguir**, con una evaluación integrada en PrecPack y pares sin usar. La mejora sigue siendo sobre todo de brecha, no de certificados. |

## Experimento 35. Cota y ventanas integradas en PrecPack (ítems grandes)

| Celda | Contenido |
|---|---|
| **Fecha** | Miércoles 23 de diciembre de 2026 |
| **Quién** | Ignacio Carrillo, computadora personal |
| **Qué se probó** | Si PrecPack con la cota de emparejamiento y la búsqueda por ventanas (experimentos 27 y 34) termina con menos brecha que PrecPack solo y que PrecPack con la cota y el haz. Protocolo congelado antes de lanzar (`Items grandes integrados/PROTOCOLO.md`). |
| **Datos o instancias** | 48 pares nuevos de ítems grandes con brecha inicial de 4 o más: 8 por familia y tamaño, con bases distintas y sin las usadas para ajustar. |
| **Semilla y versión** | Sorteo 20261223, búsqueda con semilla 1. PrecPack e1c4291 con `parche/precpack_cota_externa.patch`, 75 s (8 s para la cota y la búsqueda), 4 GiB, 4 procesos. 144 corridas, 0 fallas. Un primer lanzamiento falló antes de resolver nada por una ruta de DLL y se corrigió. |
| **Resultado y conclusión** | Brecha final mediana: 14 con PrecPack, 5,5 con cota y haz, 4 con cota y ventanas. Ventanas frente a PrecPack: 47 mejor, 1 peor (p Holm = 7e-13); frente al haz: 38 mejor, 9 igual, 1 peor (p Holm = 1,5e-10). **Lectura prefijada: supera a los dos controles.** Cierra 2 pares frente a 0; no alcanza para afirmar una ventaja en certificados. |

## Experimento 36. Refuerzo de la cota para ítems grandes (exploratorio)

| Celda | Contenido |
|---|---|
| **Fecha** | Miércoles 23 de diciembre de 2026 |
| **Quién** | Ignacio Carrillo, computadora personal |
| **Qué se probó** | Si un LP de configuraciones y la propagación de sus precios por las precedencias suben la cota de emparejamiento, y si la brecha restante es de la cota o de la búsqueda (`Propuestas nuevas/emparejamiento/informe.md`). |
| **Datos o instancias** | Los 48 pares del experimento 35; tramos de 25 a 190 posiciones de sus soluciones; 16 instancias de 500 ítems con óptimo conocido y estructura real; 1.188 instancias aleatorias chicas para validar. |
| **Semilla y versión** | Semilla 1 (1 a 8 en la validación), 1 hilo por proceso, 8 procesos. |
| **Resultado y conclusión** | La cota sube en 9 de 48 pares (1 a 6 posiciones) y supera o iguala la LB de PrecPack a 75 s en 45. La brecha mediana sigue en 4. Con óptimo conocido, la búsqueda queda a 1,5 posiciones en la mediana (8 s). **Lectura: conservar la cota nueva y pasar a mejorar la búsqueda**, que parece explicar buena parte de la brecha. |

## Experimento 37. Búsqueda por expulsión para ítems grandes (exploratorio)

| Celda | Contenido |
|---|---|
| **Fecha** | Miércoles 23 de diciembre de 2026 |
| **Quién** | Ignacio Carrillo, computadora personal |
| **Qué se probó** | Si los precios de la cota LP o una búsqueda por cadenas de expulsión mejoran las ventanas del experimento 34 a igual tiempo. Exploratorio, fuera de PrecPack (`Propuestas nuevas/emparejamiento/informe.md`). |
| **Datos o instancias** | Ajuste: 32 instancias con óptimo conocido (500 a 1.000 ítems) y 25 pares reales. Comprobación: 22 pares no usados en este ajuste. Referencia: los 48 pares del experimento 35. |
| **Semilla y versión** | Semillas 1 y 2 en el ajuste, 1 en la comprobación; 1 hilo, 8 s, 8 procesos. |
| **Resultado y conclusión** | Los precios como guía no ayudan. La expulsión sí: en la comprobación la suma de brechas baja de 112 a 81 y los cierres pasan de 1 a 4 (16 mejor, 3 igual, 3 peor). En los 48 pares la brecha mediana baja de 4 a 2 y los cierres de 2 a 6. Cierres validados de forma independiente. **Lectura: seguir**, con integración y evaluación con protocolo en pares nuevos. |

## Experimento 38. Expulsión y cota por masa integradas en PrecPack (confirmatorio)

| Celda | Contenido |
|---|---|
| **Fecha** | Miércoles 23 de diciembre de 2026 |
| **Quién** | Ignacio Carrillo, computadora personal |
| **Qué se probó** | Si las cotas nuevas y la búsqueda por expulsión, dentro de PrecPack, certifican más y dejan menos brecha que PrecPack solo y que las mismas cotas con haz. Protocolo congelado (`Expulsion integrada/PROTOCOLO.md`). |
| **Datos o instancias** | 96 pares nuevos con brecha inicial ≥ 4: 16 por familia (0–1, 0–3) y tamaño (500, 750, 1.000). |
| **Semilla y versión** | Semilla 1; 75 s, 1 núcleo por proceso, 4 procesos, 4 GiB. 288 corridas, 0 fallas. |
| **Resultado y conclusión** | Certificados: PrecPack 0, haz 2, expulsión 22 (22/0 y 21/1; p Holm 9,5e-7 y 1,1e-5). Brecha mediana: 14, 5 y 2 (mejor en 96/96 frente a PrecPack; 86 a 2 frente al haz). Los 24 certificados se comprobaron de forma independiente. **Lectura prefijada: supera a los dos controles en las dos medidas.** |

## Experimento 39. Reimplementación y validación de BM-ILS

| Celda | Contenido |
|---|---|
| **Fecha** | Miércoles 23 de diciembre de 2026 |
| **Quién** | Ignacio Carrillo, computadora personal |
| **Qué se probó** | Si una versión propia de BM-ILS (Kramer et al., 2017) reproduce los resultados publicados y sirve como control (`Propuestas nuevas/bmils/LEEME.md`). |
| **Datos o instancias** | Los 42 pares por grupo de la tabla 1 del artículo (100 y 1.000 ítems) y 35 pares de ítems grandes de la tabla 3 (SALBP-I, 1.000 ítems). |
| **Semilla y versión** | Semilla 1, 1 hilo; 20 s con 100 ítems y 60 s con 1.000. |
| **Resultado y conclusión** | En ítems grandes la brecha media es 0,93 %, frente a 0,96 % publicada en 300 s. En la tabla 1 iguala o mejora cuatro de seis grupos y queda algo por detrás en 0–3 (2,24 % frente a 1,92 % con 1.000 ítems). **Lectura: control válido para ítems grandes, no para ítems pequeños.** |

## Experimento 40. Expulsión frente a BM-ILS (confirmatorio)

| Celda | Contenido |
|---|---|
| **Fecha** | Miércoles 23 de diciembre de 2026 |
| **Quién** | Ignacio Carrillo, computadora personal |
| **Qué se probó** | Si la expulsión supera a BM-ILS, la heurística publicada, con las mismas cotas, punto de PrecPack y tiempo. Protocolo congelado (`Control BM-ILS/PROTOCOLO.md`). |
| **Datos o instancias** | Los 96 pares del experimento 38. Los brazos anteriores no se repitieron. |
| **Semilla y versión** | Semilla 1; 75 s, 1 núcleo por proceso, 4 procesos, 4 GiB. 96 corridas, 0 fallas. |
| **Resultado y conclusión** | Certificados: expulsión 22, BM-ILS 7 (15 a 0; p Holm 6,1e-5). Brecha mediana 2 y 3 (72 a favor, 23 iguales, 1 en contra; p Holm 3,1e-20). BM-ILS supera a PrecPack en 95 pares y al haz en 69. **Lectura prefijada: gana la expulsión en las dos medidas.** |

---

*No se incluyen como experimentos tres tareas sin corridas nuevas: el sorteo de 120 pares reservados del 14 de diciembre (reemplazado por el cribado), el reanálisis de la acción 1 con el script nuevo y el análisis del mecanismo de la reparación del 15 de diciembre, hecho con los resultados ya existentes (`Mecanismo de la reparacion/informe_mecanismo.md`).*
