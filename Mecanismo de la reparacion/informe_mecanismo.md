# Mecanismo de la reparación guiada

**Fecha:** martes 15 de diciembre de 2026 · **Quién:** Ignacio Carrillo, computadora personal

Este análisis no usa corridas nuevas. Sus fuentes son:
- los resultados por corrida de la evaluación (150 pares con brecha 1 en el punto de reparación) y del diseño con brecha 1 (89 pares);
- la clasificación de `Diagnostico sin certificar/diagnostico.csv`.

El script es `analizar_mecanismo.py` y las tablas completas, para los dos conjuntos, están en `tablas_mecanismo.md`. Las cifras de abajo son de la evaluación; las del diseño van entre paréntesis.

## Pregunta

¿Por qué la reparación guiada certifica antes y más a menudo, y qué la distingue de la aleatoria?

## Hallazgos

### 1. En estas instancias, certificar es encontrar una solución, no subir la cota

| Brazo | Solución en la LB, sin reparación | Solución en la LB, por reparación | Sube la LB hasta la UB | Sin certificar |
|---|---:|---:|---:|---:|
| Original | 79 | 0 | 4 | 67 |
| Inicialización ampliada | 81 | 0 | 4 | 65 |
| Aleatoria | 69 | 30 | 4 | 47 |
| Guiada | 55 | 60 | 4 | 31 |

- Con brecha 1 en el punto de reparación, casi todas las certificaciones ocurren porque alguien encuentra una solución en la cota inferior que ya se tenía.
- Que la LB suba hasta la UB pasa solo en 4 pares (2 en el diseño), y son los mismos 4 en los cuatro brazos.
- El diagnóstico de los pares sin certificar apunta en la misma dirección: en los 19 que se pudieron decidir, la LB ya era el óptimo.

### 2. Toda la ventaja viene de las reparaciones aceptadas

- **Una reparación aceptada certifica siempre, y de inmediato:** 60 de 60 (41 de 41), con una mediana de 3,1 s desde el inicio. La UB baja a la LB y las cotas se igualan en el mismo punto de reparación.
- **Sin la reparación, esos pares tardan mucho más:** en los 60 pares donde la guiada aceptó, el original certificó solo 24 dentro de 75 s, con una mediana censurada de 75 s. Las 36 certificaciones restantes son exactamente los 36 casos decisivos a favor de la guiada.
- **Una reparación rechazada no cambia nada, salvo el costo:** en los 90 pares sin aceptación (48 en el diseño), la guiada termina con el mismo estado que el original en el 100 % de los casos. Cuando ambos certifican, tarda 0,59 s más en mediana, que es el presupuesto de 0,75 s gastado.

Por lo tanto, el efecto medido equivale a esta cuenta: probabilidad de aceptar × (tiempo que el original habría tardado − unos 3 s), menos 0,75 s en los demás pares.

### 3. La guiada acierta donde la aleatoria acierta, y además en otros pares

- **Los pares de la aleatoria están todos dentro de los de la guiada:** 30 aceptados por ambas, 30 solo por la guiada y 0 solo por la aleatoria (26, 15 y 0 en el diseño).
- **Los 16 pares en que la guiada certifica y la aleatoria no** (8 en el diseño) son justamente pares en los que solo la guiada aceptó una reparación. El caso contrario no ocurre nunca.
- **Aciertos más rápidos:** la guiada encuentra la solución en una mediana de 3 intentos (1 en el diseño); la aleatoria necesita 10 (8).
- **Por qué la aleatoria desperdicia intentos:** el 62 % de sus intentos se descarta antes de llegar a CP-SAT, por ventanas o por capacidad (56 % en el diseño). En la guiada ese porcentaje es del 48 % (32 %).

La explicación está en la construcción del vecindario:
1. Eliminar una posición desplaza en −1 todo lo que viene después.
2. Los arcos ajustados que cruzan esa posición (b_j − b_i = t_ij) quedan violados, a menos que uno de sus extremos se mueva.
3. La guiada libera primero esos extremos; la aleatoria los incluye solo si el sorteo los toca.
4. Si falta alguno, la propagación de ventanas da infactible (WINDOW_INFEASIBLE) sin necesidad de llamar a CP-SAT.

### 4. La ventaja se concentra en separation-03

| Estrato | Pares | Aceptadas por la guiada | Aceptadas por la aleatoria | La guiada gana a la aleatoria |
|---|---:|---:|---:|---:|
| 500 · separation-01 | 21 | 3 | 2 | 1 |
| 500 · separation-03 | 36 | 16 | 4 | 5 |
| 750 · separation-01 | 10 | 1 | 0 | 0 |
| 750 · separation-03 | 39 | 20 | 12 | 6 |
| 1000 · separation-01 | 25 | 6 | 2 | 1 |
| 1000 · separation-03 | 19 | 14 | 10 | 3 |

- En separation-03 la guiada acepta en el 53 % de los pares (50 de 94), frente al 18 % en separation-01 (10 de 56).
- 14 de los 16 pares en que la guiada gana a la aleatoria son de separation-03.
- Esto concuerda con el punto 3: la ventaja es mayor donde hay más arcos ajustados que cruzan la posición eliminada. Pero no se midió directamente; para comprobarlo habría que contar los arcos que cruzan cada posición en las instancias.

### 5. Por qué falla en los pares sin certificar

| Reparaciones guiadas no aceptadas | Pares | Agotan los 0,75 s | Intentos, mediana | INFEASIBLE (CP-SAT) | WINDOW_INFEASIBLE |
|---|---:|---:|---:|---:|---:|
| La BBR certifica después | 59 | 34 | 26 | 38 % | 56 % |
| Sin certificar, clase A | 9 | 8 | 17 | 55 % | 34 % |
| Sin certificar, clase C | 22 | 22 | 20 | 82 % | 6 % |

- En los pares sin certificar, la guiada agota el presupuesto antes de recorrer los 36 vecindarios.
- La mayoría de sus intentos llega a CP-SAT y resulta infactible. En el diseño, los clase A muestran el mismo patrón: 87 % INFEASIBLE.
- Es decir, la guiada arma bien el vecindario, pero dentro de él no hay solución. Para la clase A, la solución que existe exige cambios fuera de esos 24 a 80 ítems cercanos.
- En el diagnóstico, ni siquiera vecindarios de hasta 480 ítems durante 60 s la encontraron, salvo en 2 pares.
- Dar más tiempo a la misma reparación probablemente rinda poco. Un vecindario de otro tipo, que no sea quitar una sola posición, es la hipótesis más razonable.

## Conclusión

La reparación guiada funciona como un atajo primal:
- con brecha 1, la cota inferior casi siempre es el óptimo;
- cuando la reparación encuentra esa solución, la certificación es inmediata;
- cuando no la encuentra, el solver sigue igual que el original, salvo por el costo de 0,75 s.

La guiada supera a la aleatoria porque libera los extremos de los arcos ajustados que la eliminación violaría. Así llega a CP-SAT con vecindarios que pueden ser factibles, encuentra una solución en todos los pares en que la aleatoria la encuentra y además en otros, y lo hace en menos intentos. La ventaja es mayor en separation-03.

## Límites

- El análisis es observacional y se basa en las corridas ya hechas.
- La explicación por arcos ajustados se apoya en la regla de construcción y en los estados de los intentos; no se contaron los arcos de cada instancia.
- La regla de que una reparación aceptada certifica de inmediato vale con brecha 1; con brecha 2 o 3, bajar la UB en una posición no basta para certificar.
