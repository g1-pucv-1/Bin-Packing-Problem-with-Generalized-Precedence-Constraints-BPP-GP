# Diseño: vecindarios por capacidad para la familia 0–1 (21-12-2026)

Seguimiento del análisis A4 (`informe_familia.md`). Es una criba de diseño hecha fuera de PrecPack, sin protocolo congelado: decide si vale la pena una prueba integrada, no confirma nada. Los 56 pares 0–1 de la evaluación no se tocaron.

## Qué se hizo

1. **Incumbentes.** `capturar_incumbentes.py` lanzó PrecPack con la configuración de los brazos hasta el punto de reparación y guardó la solución de los 39 pares 0–1 del diseño con brecha 1. Quedaron 38 con brecha 1; el otro ya llegaba certificado.
2. **Brazos.** `probar_capacidad.py` corrió, sobre el mismo incumbente, 1 worker de CP-SAT y el mismo subproblema (`repair`):
   - **iterativa:** el método actual, como control. Llega a la LB en 8 de 38, lo mismo que en la evaluación integrada del diseño (8 de 38), así que el banco reproduce el método.
   - **huecos:** elimina primero las posiciones más livianas y libera posiciones enteras, de mayor a menor espacio libre.
   - **mixto:** alterna posiciones por espacio libre y por cercanía.
   - **azar:** posiciones enteras al azar; es el control de la elección.
   - **bloque:** un bloque contiguo de posiciones alrededor de la eliminada, con vecindarios de 48, 96, 192 y 320 ítems.
   - **bloque_largo:** como bloque, pero sin el tope de 0,25 s por llamada a CP-SAT.
3. **Presupuestos:** 0,75 s, que es el del método, y 5 s. bloque_largo se corrió con 5 y 20 s.

## Resultados (38 pares; llegan a la LB)

| Brazo | 0,75 s | 5 s | 20 s | Frente a la iterativa a 0,75 s (gana–pierde) |
|---|---:|---:|---:|---|
| iterativa (control) | 8 | 8 | 8 | — |
| huecos | 10 | 10 | | 2–0 |
| mixto | 9 | 10 | | 1–0 (2–0 a 5 s) |
| azar | 7 | 7 | | 1–2 |
| bloque | 4 | 5 | | 0–4 |
| bloque_largo | | 7 | 8 | 1–1 (a 20 s) |

- Sumando todas las variantes y presupuestos se llega a 12 de 38: 4 pares nuevos (1000_142, 750_130, 750_133 y 750_282) y ninguno perdido.
- Por qué fallan los intentos:
  - **huecos:** el 66 % son CAPACITY_INFEASIBLE y el 19 % WINDOW_INFEASIBLE. Los ítems de la posición eliminada quedan acotados por sus precedencias con ítems fijos cercanos, así que solo caben en posiciones vecinas, que están llenas. El espacio libre lejano no sirve si no se liberan también esas precedencias.
  - **bloque_largo a 20 s:** el 92 % de los intentos termina en INFEASIBLE. CP-SAT prueba que dentro de un bloque contiguo de hasta 320 ítems no hay solución con una posición menos.
- **Holgura en los incumbentes:** el espacio libre medio por posición es del 0,5 al 2 % de C, y en 31 de los 38 pares incluso la posición más liviana está llena en más del 80 %. El espacio libre total ronda 1,16 C (la holgura mediana de 0,16 posiciones más la posición sobrante) repartido en todo el horizonte, así que eliminar una posición exige reacomodar en muchas posiciones a la vez.

## Lectura y decisión

En la familia 0–1 con brecha 1, una solución en la LB requiere un reacomodo que abarca más de lo que cabe en un vecindario local, aunque tenga 320 ítems contiguos y 20 s. Elegir el vecindario por capacidad suma como mucho 2 pares de 38 (huecos), lo que no justifica una prueba integrada ni un segundo método. **Decisión:** no se pasa a la prueba integrada. La limitación de la familia 0–1 queda documentada con su mecanismo: capacidad casi perfecta, precedencias que no orientan y un reacomodo global. Para atacarla haría falta otro enfoque, como un modelo de empaquetado global con cotas propias (flujo en arcos o generación de columnas) o la búsqueda exacta de PrecPack con más tiempo, no una reparación local.

## Archivos

- `lista_diseno_01.csv`: los 39 pares 0–1 del diseño.
- `incumbentes/`: la solución de cada par en el punto de reparación.
- `vecindario_capacidad.py` y `probar_capacidad.py`: las variantes y el banco de pruebas.
- Resultados:
  - `criba_diseno_01.csv`: primera corrida, sin bloque;
  - `criba_diseno_01_v2.csv`: todas las variantes a 0,75 y 5 s;
  - `criba_diseno_01_largo.csv`: bloque_largo a 5 y 20 s;
  - los `.log` de cada corrida.
- En la primera corrida, azar llegó a 6 y en la segunda a 7: el brazo depende del tiempo y del orden de los intentos.
