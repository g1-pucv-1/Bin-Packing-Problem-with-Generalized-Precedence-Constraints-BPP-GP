# Régimen de ítems grandes: cota por emparejamiento y búsqueda en haz

**Fecha:** 22-12-2026, retomado el 23-12 · **Estado:** activo; exploratorio, sin protocolo congelado. Lo más reciente está en «Ventanas (23-12)». Continúa P1 de `../Propuestas nuevas BPP-GP.md`.

## Resultado

| Medida | PrecPack | Cota + haz (1 hilo) |
|---|---|---|
| 25 pares del diagnóstico: brecha mediana | 11 (600 s, 4 GiB) | 6 (8 s) |
| 25 pares: UB del haz mejor / igual / peor | — | 19 / 2 / 4 |
| 25 pares: LB de emparejamiento mayor / igual / menor | — | 15 / 8 / 2 |
| 22 pares de `Medicion/diseno`: brecha mediana | 12 (75 s) | 7 (8 s) |
| 22 pares: UB del haz mejor / igual / peor | — | 20 / 1 / 1 |
| 22 pares: LB de emparejamiento mayor / igual / menor | — | 13 / 9 / 0 |

- La brecha de «Cota + haz» en los 25 pares usa la mejor LB conocida (emparejamiento o PrecPack); en los 22, solo la de emparejamiento.
- **Primer cierre de un par que PrecPack dejó abierto:** 750_326 (0–1), óptimo 392, en 15–17 s con la semilla 2 (`certificado_750_326.py`, validado con `Instance.validate`). PrecPack terminó en 392..403. La cota L2 también da 392: aquí lo que faltaba era la solución.
- Frente a la heurística previa (2 s, Python), en los 22 pares: 13 / 4 / 5. El presupuesto no es el mismo.

## Ventanas (23-12, experimento 34)

**Idea.** Si los desfases son a lo más t, una ventana de t + 1 o más posiciones contiguas se puede acortar en una posición sin violar ningún arco que la cruce entera. Basta con rehacer la ventana en L − 1 posiciones, respetando los arcos internos y los que tocan sus bordes. `ventanas.cpp` parte de un haz corto (0,5 s), elige ventanas al azar de hasta 100 posiciones y las rehace con el mismo haz; si no logra acortarlas, acepta otra solución de igual largo y sigue.

| 1 hilo, 8 s, 8 procesos a la vez | PrecPack | Haz solo | Haz + ventanas |
|---|---|---|---|
| 25 pares usados para ajustar: brecha mediana | 10 (600 s, 4 GiB) | 6 | **4** |
| 22 pares reservados: brecha mediana | 12 (75 s) | 8 | **5** |
| 22 reservados: UB de ventanas mejor / igual / peor | 22 / 0 / 0 | 18 / 3 / 1 | — |
| 25 de ajuste: UB de ventanas mejor / igual / peor | 20 / 3 / 2 | 20 / 4 / 1 | — |

La brecha usa la mejor LB conocida en los tres casos. Los 22 pares se habían usado antes para el haz, pero no para ajustar las ventanas.

**Cierres nuevos:** 750_178 (0–3), óptimo 393, y 750_196 (0–1), óptimo 391. Cada uno sale con las semillas 1 y 2, en 6 a 30 s, con la cota recalculada y la solución revisada con `Instance.validate` (`certificados_ventanas.py`). PrecPack los dejó en 393..401 (600 s) y con UB 403 (75 s). Con 750_326 (haz, 22-12) son tres; las ventanas no repiten ese cierre (393 y 394 con dos semillas).

**Qué frena ahora.** Con 24 s en vez de 8, la suma de brechas de los 25 pares solo baja de 121 a 112. Para separar cota y búsqueda se crearon 22 instancias parecidas con una solución conocida de K posiciones (`plantadas.py`: mismos pesos, permutados, y casi los mismos arcos). La búsqueda queda a 2 posiciones de K en la mediana (0 a 7), a 8 s y a 24 s. En los pares reales la brecha mediana es 5. Es un indicio de que faltan las dos cosas:

- **Búsqueda:** falla sobre todo con 1.000 ítems (3 a 7 posiciones de más); con 500 y 750 queda a 0–3.
- **Cota:** el resto de la brecha podría venir de ella. No está demostrado, porque las instancias plantadas pueden ser más fáciles que las reales.

**Ajuste probado** (suma de brechas, 25 pares, 8 s): haz solo 183; ventanas de hasta 12 posiciones 196; 30, 156 a 176; 60, 132 a 148; 100, 119 a 122; 150, 134; 200, 139 a 147. Las corridas usaron distinto tiempo inicial de haz (0,5 o 2 s).

## Refuerzo de la cota (23-12, experimento 36)

**Resultado:** la cota mejora, pero poco. Lo que más frena ahora parece ser la búsqueda, no la cota. Exploratorio, sin protocolo congelado; los 48 pares son los del experimento 35, ya conocidos.

**Dos refuerzos**

1. **LP de configuraciones (`cota_lp.py`).** Una posición lleva a lo más dos ítems grandes compatibles, más los chicos que quepan. Se resuelve por generación de columnas y domina a la cota de emparejamiento. Relaja los conflictos de los ítems chicos.
2. **Masa dual propagada (`cota_masa.py`).** Los precios del LP dan a cada ítem una «masa»: ningún conjunto cabe en menos posiciones que su masa total. Esa masa se propaga por las precedencias, incluidos los arcos de desfase 0, que la propagación anterior ignoraba. Tarda 3 s en la mediana (máximo 13), en Python; la propagación anterior tardaba hasta 6 min.

| 48 pares | Resultado |
|---|---|
| Sube la cota de emparejamiento | 9 pares, de 1 a 6 posiciones; nunca baja |
| Frente a la LB de PrecPack a 75 s: mayor / igual / menor | 32 / 13 / 3 |
| Sube la LB final del brazo `ventanas` | 7 pares |
| Brecha mediana | 4, sin cambio |

Las mayores subidas están donde pesan las precedencias: 500_484 (0–3) de 277 a 283 y 750_488 (0–3) de 414 a 417.

**Validez:** 1.188 instancias aleatorias de 8 a 18 ítems con óptimo de CP-SAT (0 inválidas, igual al óptimo en 1.112) y 155 tramos reales con óptimo de PrecPack (0 inválidas).

**Por qué se cree que falta búsqueda**

- **Tramos cortos (`tramos.py`):** en tramos de 25, 40 y 80 posiciones de las mejores soluciones, el óptimo coincide con la cota LP en 47 de 48, 47 de 47 y 21 de 23 casos resueltos. Con 130 o más, PrecPack casi nunca halla el óptimo y no se puede decidir. Los tramos salen de nuestras soluciones, así que no son una muestra neutral.
- **Óptimo conocido con estructura real (`plantadas2.py`):** se toma una solución real y se agrandan algunos ítems hasta que la cota LP iguala su largo. En 16 instancias de 500 ítems, la búsqueda queda a 0–4 posiciones del óptimo a 8 s (mediana 1,5) y a 0–2 a 24 s (mediana 1). En los pares reales de los que salen, la brecha es de 0 a 5 (mediana 2,5). Una parte grande de esa brecha puede ser de la búsqueda; no está demostrado para cada par, y solo se midió con 500 ítems.

## Búsqueda por expulsión (23-12, experimento 37)

**Resultado:** a igual tiempo (8 s, 1 hilo), una búsqueda por cadenas de expulsión reduce la brecha mucho más que las ventanas y cierra pares, incluso de 1.000 ítems. Exploratorio, fuera de PrecPack.

**Método (`expulsion.cpp`).** Tras 0,5 s de haz, se borra una posición. Sus ítems, y los que quedan mal separados, pasan a una lista de pendientes. Se reinserta uno por vez en la posición que obliga a sacar los ítems de menor penalización; la penalización de un ítem sube cada vez que se intenta reinsertar. Entre inserciones se hacen 10 intentos de traslado o intercambio factible. Cuando no quedan pendientes, hay una posición menos y se repite. Los desfases se controlan con la clausura transitiva. La idea viene de la reducción de rutas en ruteo de vehículos (Nagata y Bräysy, 2009; referencia por verificar): **el mecanismo no es nuevo**, y no se ha revisado si ya se aplicó a este problema.

| Suma de brechas a 8 s | Ventanas | Expulsión |
|---|---|---|
| 16 instancias de 500 con óptimo conocido, semillas 1 / 2 (con 2 s de ventanas antes) | 26 / 22 | 13 / 13 |
| 8 de 750 y 8 de 1.000 con óptimo conocido (con 3 s de ventanas antes) | 21 y 28 | 4 y 6 |
| 25 pares reales de ajuste, semillas 1 / 2 | 116 / 116 | 77 / 75 |
| **22 pares de comprobación** | 112 (1 cierre) | **81 (4 cierres)** |

- **Comprobación:** 16 pares mejor, 3 igual, 3 peor. Configuración fijada antes de correrlos.
- **48 pares del experimento 35 (referencia):** frente a la UB final del brazo `ventanas` de PrecPack, 35 mejor, 8 igual, 5 peor. La brecha mediana baja de 4 a 2 y los cierres pasan de 2 a 6. No es una prueba limpia: 32 de esos pares sirvieron de base para las instancias de ajuste (`expulsion_48.csv`).
- **Cierres validados** con la cota recalculada y `Instance.validate`. Con las dos semillas: 500_347 (0–1 y 0–3) en 263, 750_196 (0–1 y 0–3) en 391, 1000_120 (0–3) en 519 y 750_178 (0–3) en 393, todos en menos de 3 s. Con una de dos semillas: 500_50 (0–1) en 268 y 750_326 (0–1) en 392.
- **Dónde pierde:** en pares con precedencias fuertes, como 1000_479 y 500_490.
- **Más tiempo ayuda poco:** en los 25 pares reales, con 24 s y 30 intentos, la suma baja a 68.

**Lo que no funcionó**

- **Precios del LP como guía (`buscar.cpp`).** Puntuar el haz solo con precios es mucho peor (93 frente a 26). Descartar tramos sin pérdida suficiente parecía ayudar con la semilla 1 (19 frente a 26), pero no con la 2 (23 frente a 22). Empujar la pérdida hacia un extremo tampoco aporta con claridad.
- **Combinar ventanas y expulsión:** 72 a 79 con ventanas previas y 77 sin ellas; se eligió lo más simple.

## Cota (`cota_emp.py`)

- A lo más dos ítems con peso > C/3 comparten posición: LB = |G| − ⌊ν_f⌋, con ν_f el emparejamiento fraccionario máximo entre ítems compatibles. Es una relajación del emparejamiento exacto: la cota sigue siendo válida y es mucho más rápida de calcular.
- Son incompatibles los ítems unidos por un camino de desfase ≥ 1, y también los que no caben junto con los ítems que un camino de desfase 0 pone entre ellos.
- **Validez:** 599 instancias aleatorias de 8 a 16 ítems con óptimo de CP-SAT; nunca lo supera. En los 1.090 pares del régimen tampoco supera la UB inicial. La primera versión sí fallaba (conjuntos vacíos) y se corrigió antes de estos resultados.
- **Población (1.090 pares):** mejora la LB inicial en 1.018 (mediana +9, máximo +48) y es menor en 58; supera a max(L2, LB inicial) en 826 (mediana +2, máximo +37). Tarda 0,02–0,06 s en promedio, más 0,01–0,05 s del cierre transitivo.
- Los ítems deben ir ordenados por peso: sin orden, el algoritmo de scipy llegó a tardar 270 s en un par.

## Haz (`haz.cpp`)

Construye posición por posición, alternando sentido directo e inverso. Ordena los estados por la cota de emparejamiento de lo que queda (sin conflictos, por niveles de cola) y duplica el ancho hasta agotar el tiempo.

Con 40 s y dos semillas en los 5 pares a ≤ 3 posiciones de la cota: 750_326 cierra; 500_50 y 500_419 quedan a 1; 750_178 a 1; 500_485 llega a 288, el óptimo que certificó PrecPack, pero la cota se queda en 285.

## Lo que no funcionó

- **Propagar el emparejamiento por las precedencias** (cabezas, colas y ventanas): en 21 pares terminados solo sube la cota en uno (500_479, de 277 a 286) y tarda hasta 6 min. Quedaron 4 pares de 1.000 ítems sin terminar.
- **Versión destructiva por horizonte:** no sube la cota en ninguno de esos 21.
- **Reparación iterativa actual desde el haz** (10 s): mejora 1 de 14 pares, en una posición.

## Límites

- Hasta el experimento 35 había tres cierres en 47 pares; con expulsión (experimento 37) hay más, sin protocolo congelado todavía. La mejora es de brecha, no de número de certificados.
- El haz pierde donde pesan las precedencias (500_479, 750_481, 500_485) y en 500_177.
- PrecPack corrió con 4 GiB en los 25 pares y muchos terminaron por memoria.
- El cierre de 750_326 salió con una de dos semillas.
- La integración en PrecPack se evaluó después, con protocolo: ver `../../Items grandes integrados/` (experimento 35).

## Novedad (búsqueda breve, no concluyente)

- El emparejamiento con dos ítems por posición es conocido en bin packing, y Blum aplicó búsqueda en haz a SALBP. **Ninguna pieza por separado se puede presentar como nueva.**
- No apareció la combinación con precedencias generalizadas. Antes de afirmar algo hay que leer las cotas de Dell'Amico, Díaz-Díaz e Iori (BPP-P, 2012), Gendreau, Laporte y Semet (BPP con conflictos, 2004) y Kramer, Dell'Amico e Iori (BPP-GP, 2017).

## Siguiente paso propuesto

1. Protocolo congelado con pares no usados en el ajuste: hecho (experimento 35).
2. Reforzar la cota: hecho (experimento 36), con ganancia pequeña.
3. Mejorar la búsqueda: hecho con expulsiones (experimento 37).
4. Integrar la cota por masa dual y la expulsión en PrecPack y evaluarlas con protocolo en pares sin usar. Con cierres esperables, los certificados pueden ser una medida confirmatoria además de la brecha.

## Reproducir

```powershell
g++ -O3 -march=native -std=c++20 -static -o haz.exe haz.cpp
python validar_cota.py 7               # validez, 150 casos (repetir con 8, 9 y 10)
python cota_poblacion.py 0 1           # cota en los 1.090 pares; deja pob_0.csv (= cota_poblacion.csv)
python probar_haz.py 8 4 haz_25_8s.csv # 25 pares, ~1 min
python probar_haz_otros.py diseno      # 22 pares, ~45 s
python probar_haz_otros.py cerca       # 5 pares, 2 semillas, 40 s
python reparar_haz.py haz_25_8s.csv 10 6
python certificado_750_326.py

g++ -O3 -march=native -std=c++20 -static -o ventanas.exe ventanas.cpp
# segundos, segundos de haz, ventana maxima, ancho, meseta libre, semilla, salida, procesos (47 pares, ~50 s)
python probar_ventanas.py 8 0.5 100 8 1 1 ventanas.csv 8
python certificados_ventanas.py        # 3 pares, 2 semillas, ~40 s
# con la variable de entorno POS=carpeta, probar_ventanas.py guarda las soluciones que usa plantadas.py
python plantadas.py carpeta 8 1

python probar_masa.py 20 500 750 1000   # cota nueva en los 48 pares, ~30 s; deja cota_masa_48.csv
python validar_masa.py 1 150            # validez, 150 casos (se usaron semillas 1 a 8)
python tramos.py 25 8 3 500             # largo, segundos, tramos por par, tamanos
python tramos_masa.py 25 6 3 500 750
python plantadas2.py 8 1 500

g++ -O3 -march=native -std=c++20 -static -o expulsion.exe expulsion.cpp
python banco.py                         # banco de ajuste, ~2,5 min
python banco_comprobacion.py            # 22 pares de comprobacion
$env:EXE = './expulsion.exe'
python probar_banco.py 8 1 'C_' 0.5,100,8,1,8,0,0,0 0.5,100,8,1,0.5,10,0,0   # ventanas y expulsion
python certificados_expulsion.py 20 1,2
python certificados_expulsion.py 8 1 48
```

El haz se detiene por tiempo, así que sus resultados cambian un poco entre corridas y equipos.
