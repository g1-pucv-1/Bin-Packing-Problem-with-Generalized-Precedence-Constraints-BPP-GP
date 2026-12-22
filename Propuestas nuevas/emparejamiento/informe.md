# Régimen de ítems grandes: cota por emparejamiento y búsqueda en haz

**Fecha:** 22-12-2026 · **Estado:** en pausa por decisión del usuario (22-12); exploratorio, sin protocolo congelado. Continúa P1 de `../Propuestas nuevas BPP-GP.md`.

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

- Solo hay un cierre. La mejora es de brecha, no de número de certificados.
- El haz pierde donde pesan las precedencias (500_479, 750_481, 500_485) y en 500_177.
- PrecPack corrió con 4 GiB en los 25 pares y muchos terminaron por memoria.
- El cierre de 750_326 salió con una de dos semillas.
- Nada está integrado en PrecPack.

## Novedad (búsqueda breve, no concluyente)

- El emparejamiento con dos ítems por posición es conocido en bin packing, y Blum aplicó búsqueda en haz a SALBP. **Ninguna pieza por separado se puede presentar como nueva.**
- No apareció la combinación con precedencias generalizadas. Antes de afirmar algo hay que leer las cotas de Dell'Amico, Díaz-Díaz e Iori (BPP-P, 2012), Gendreau, Laporte y Semet (BPP con conflictos, 2004) y Kramer, Dell'Amico e Iori (BPP-GP, 2017).

## Siguiente paso propuesto

1. Mejorar el haz donde pesan las precedencias: evaluar los estados con conflictos y conservar estados diversos.
2. Congelar un protocolo con pares nuevos: PrecPack contra PrecPack con la cota y el haz integrados, mismo tiempo total y un hilo. Métricas: brecha final y pares cerrados.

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
```

El haz se detiene por tiempo, así que sus resultados cambian un poco entre corridas y equipos.
