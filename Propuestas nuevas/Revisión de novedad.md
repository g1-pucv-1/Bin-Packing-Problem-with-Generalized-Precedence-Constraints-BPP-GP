# Revisión de novedad: cotas y búsqueda para ítems grandes

**Fecha:** 23-12-2026 · **Alcance:** búsqueda web y lectura de los artículos de `Fuentes/`. No se consultaron Scopus ni Web of Science.

## Conclusión

- **Ningún componente es nuevo por separado.** Expulsión con penalizaciones, emparejamiento, LP de configuraciones y cotas con cabezas y colas ya existen.
- **No encontré** cadenas de expulsión con lista de pendientes y penalizaciones para bin packing con precedencias generalizadas, ni para balanceo de líneas. Tampoco la cota por emparejamiento fraccionario en este problema. «No encontrado» no prueba que no exista.
- **Aporte defendible:** adaptar esas ideas al BPP-GP con ítems grandes, integrarlas en un solucionador exacto y mostrar, con protocolo congelado, que certifican más. No conviene presentarlo como una metaheurística o una cota nuevas.
- **Comparación con BM-ILS** (Kramer et al., 2017), la heurística publicada para este problema: hecha con una versión propia (experimentos 39 y 40). La expulsión certifica 22 pares y BM-ILS 7.

## Expulsión

| Antecedente | Qué hace | Diferencia con lo nuestro | Lectura |
|---|---|---|---|
| Nagata y Bräysy (2009), rutas con ventanas de tiempo | Quita una ruta, guarda sus clientes en una lista y los reinserta expulsando a los de menor penalización | **Mismo mecanismo**, otro problema | Fuentes secundarias |
| Nagata y Tojo (2009), job shop | Expulsión guiada con soluciones incompletas en programación con precedencias secuenciales | Sin capacidad por posición ni desfases generales | Ficha y descripción breve |
| Buljubašić y Vasquez (2016), bin packing | Búsqueda local sobre soluciones parciales, con ítems sin asignar | Sin precedencias | Resumen |
| Blaise, Benoist y Artigues (LocalSolver), balanceo de líneas | Cadena de expulsiones entre estaciones, con ítems cada vez más livianos; si falla, se deshace | **El más cercano por problema.** Sin lista de pendientes ni penalizaciones, sin desfases mayores que 0 | Texto completo |
| Capua et al. (2018), bin packing con conflictos | Cadenas de expulsión entre bins ordenados al azar | Sin precedencias | Texto, por secciones |
| Kramer, Dell'Amico e Iori (2017), BPP-GP | Quita ítems al azar, elimina una posición vacía si puede y reinserta; incluye `Push`, una expulsión de dos pasos | **Mismo problema.** Reinserta en la primera posición factible, sin penalizaciones | Texto, por secciones |

## Cotas

| Nuestra cota | Antecedentes | Qué queda |
|---|---|---|
| Emparejamiento fraccionario entre ítems > C/3 compatibles | Fujii, Kasami y Ninomiya (1969): emparejamiento para dos procesadores y tareas unitarias con precedencias. Cota L4 de Dell'Amico et al. (2012): flujo máximo entre el camino más largo y el resto, inspirada en Gendreau et al. (2004) para conflictos. Muir, Marshall y Toriello: emparejamiento para tareas de media capacidad, sin precedencias en lo leído | Usarlo en BPP-GP, con los ítems intermedios de desfase 0. La cota del LP con los mismos conflictos es al menos igual de fuerte; la ventaja es la rapidez |
| LP de configuraciones | Peeters y Degraeve (2006) y Pereira (2015) en balanceo; Pereira (2016) en BPP-P; Rivera Letelier et al. (2022) con desfases; PrecPack en la raíz | **No es nueva.** |
| Masa dual propagada | L5 de Dell'Amico et al. (2012): cota sobre los ítems con cabeza ≥ r y cola ≥ q, y arcos reforzados con cotas de los ítems intermedios | Usar los precios del LP dentro de ese esquema. Es una extensión, no una idea nueva |

## BM-ILS como control

En la tabla 5 de PrecPack, con 1.000 ítems y familia 0–1, BM-ILS deja una brecha media de 0,63 % en 300 s y PrecPack 1,36 % en 75 s. Con 0–3 quedan casi igual: 2,04 % y 1,97 %.

En nuestros 32 pares de 1.000 ítems la brecha media de PrecPack es 4,30 % (0–1) y 4,39 % (0–3), y la del método 0,67 % y 0,74 %. **Estas cifras no se comparan con las de BM-ILS:** las suyas son promedios sobre las 525 instancias, incluidas las fáciles, con otra máquina y otras cotas.

- Los resultados por instancia ya no están: la dirección que da el artículo responde 404 (23-12-2026).
- Se reimplementó desde el artículo (`bmils/LEEME.md`) y se comparó en los 96 pares (`../Control BM-ILS/informe.md`). Pedir el código a los autores sigue siendo útil para confirmarlo.

## Pendiente antes de escribir un artículo

1. Si es posible, confirmar la comparación con el código original de BM-ILS.
2. Leer completos Nagata y Bräysy (2009), Buljubašić y Vasquez (2016), Pape (2015) y Pereira (2015, 2016). Los tres últimos podrían contener cotas cercanas a las nuestras.
3. Leer Tao et al. (2026), sobre programación de vuelos de prueba: cita a Kramer et al. y propone cotas y una búsqueda local iterada. Solo se vio el resumen.
4. Repetir la búsqueda en Scopus o Web of Science: («ejection chain» o «ejection pool») y («line balancing» o «precedence» y «bin packing»).

## Referencias

- Blaise, L., Benoist, T. y Artigues, C. *Solving the Assembly Line Balancing Problem with LocalSolver*. [PDF](https://www.hexaly.com/wp-content/uploads/2022/04/solving-the-assembly-line-balancing-problem-with-localSolver.pdf). Año y congreso por confirmar.
- Buljubašić, M. y Vasquez, M. (2016). *Computers & Operations Research*, 76, 12–21. DOI 10.1016/j.cor.2016.06.009
- Capua, R., Frota, Y., Ochi, L. S. y Vidal, T. (2018). *Journal of Heuristics*, 24(4), 667–695. DOI 10.1007/s10732-018-9372-2
- Dell'Amico, M., Díaz Díaz, J. C. e Iori, M. (2012). *Operations Research*, 60(6), 1491–1504. DOI 10.1287/opre.1120.1109
- Fujii, M., Kasami, T. y Ninomiya, K. (1969). *SIAM Journal on Applied Mathematics*, 17(4), 784–789. DOI 10.1137/0117070 (hay errata de 1971)
- Gendreau, M., Laporte, G. y Semet, F. (2004). *Computers & Operations Research*, 31, 347–358. No leída.
- Kramer, R., Dell'Amico, M. e Iori, M. (2017). *International Journal of Production Research*, 55(21), 6288–6304. DOI 10.1080/00207543.2017.1341065
- Muir, C., Marshall, L. y Toriello, A. *Temporal Bin Packing with Half-Capacity Jobs*. *INFORMS Journal on Optimization*. DOI 10.1287/ijoo.2023.0002
- Nagata, Y. y Bräysy, O. (2009). *A powerful route minimization heuristic for the vehicle routing problem with time windows*. *Operations Research Letters*, pp. 333–338. Volumen por confirmar.
- Nagata, Y. y Tojo, S. (2009). *Guided Ejection Search for the Job Shop Scheduling Problem*. EvoCOP, 168–179. DOI 10.1007/978-3-642-01009-5_15
- Pape, T. (2015). *European Journal of Operational Research*, 240(1), 32–42. No leída.
- Peeters, M. y Degraeve, Z. (2006). *European Journal of Operational Research*, 168(3), 716–731. Solo resumen.
- Pereira, J. (2015). *International Journal of Production Research*, 53(11), 3327–3340. DOI 10.1080/00207543.2014.980014. Solo resumen.
- Pereira, J. (2016). *Procedures for the bin packing problem with precedence constraints*. *European Journal of Operational Research*. Solo resumen.
- Rivera Letelier, O., Clautiaux, F. y Sadykov, R. (2022). *INFORMS Journal on Computing*, 34(4), 2249–2270.
- Tao et al. (2026). *Flight test scheduling: A generic model, lower bounds, and iterated local search*. *European Journal of Operational Research*, 328(1), 49–63. DOI 10.1016/j.ejor.2025.06.001. Solo resumen.
- Wang et al. (2026). *PrecPack*. arXiv:2609.17368
