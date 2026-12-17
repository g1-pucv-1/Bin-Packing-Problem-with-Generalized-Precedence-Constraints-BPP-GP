# Corrida de diseño · hallazgos (14 de diciembre de 2026)

## Qué se corrió

60 pares de diseño nuevos, sorteados con la semilla 20261215:

- 10 bases por tamaño (500, 750 y 1.000 ítems), cada una con sus dos familias;
- ninguna base del conjunto reservado ni de las ya usadas en el proyecto.

Cada par se corrió con los 4 brazos a 75 s. En 24 pares se repitió además el original, para medir el ruido.

En total fueron 264 corridas, sin fallas, en unos 40 minutos y 4 núcleos. El informe completo está en `informe_diseno.md` y los datos en `resultados_diseno.csv`.

## Resultados

| Brazo | Certificadas a 75 s | RMST(75 s) | Certifica y el original no | Al revés |
|---|---:|---:|---:|---:|
| Original | 31/60 | 37,40 s | — | — |
| Inicialización ampliada | 31/60 | 37,45 s | 0 | 0 |
| Aleatoria | 32/60 | 36,20 s | 1 | 0 |
| Guiada | 32/60 | 36,21 s | 1 | 0 |

1. **La ventaja del piloto no se repitió.**
   - La guiada y la aleatoria certifican el mismo caso extra: 750_155, familia 0–3.
   - En el resto de los casos, ninguno de los dos brazos cambia la certificación.
2. **La reparación solo certifica cuando la brecha al activarse es de 1 posición.**
   - La reparación se activó en 34 de los 60 pares. En los otros 26, PrecPack ya había certificado o la brecha ya era 0 antes de reparar.
   - La brecha UB − LB en el momento de reparar fue:

     | Brecha al reparar | Pares |
     |---|---:|
     | 1 | 2 |
     | 2 | 1 |
     | Más de 3 | 31 |

   - Con brechas grandes, bajar la UB en 1 no alcanza la LB. Además, la búsqueda exacta (BBR) suele superar esa mejora por sí sola.
3. **La brecha de 1 es rara: 2 de 60 casos (3 %).**
   - En el piloto fueron 3 de 12 (500_72, 750_23 y 1000_369), justo los casos donde la guiada ganó.
   - El piloto sobrestimó la frecuencia.
4. **El grafo no aporta, por ahora.** En los casos de brecha 1, la reparación aleatoria también encuentra la solución.
5. **La reparación puede empeorar la UB final.**
   - Con brecha grande, la guiada terminó peor que el original en 2 casos:

     | Caso | Guiada | Original |
     |---|---:|---:|
     | 1000_459, familia 0–1 | 146 | 144 |
     | 1000_479, familia 0–1 | 561 | 560 |

   - Al cambiar la solución inicial, la búsqueda exacta sigue otro camino.
6. **El ruido de medición es bajo.**
   - Las repeticiones del original dan el mismo certificado en los 24 pares.
   - Cuando ambas certifican, la diferencia de tiempo tiene una mediana de 0,01 s y un máximo de 0,66 s.
   - Por eso, los retrasos de 1,9 y 2,6 s de la acción 1 probablemente fueron un costo real de reparar, no ruido.

## Consecuencias para el punto 4 y la evaluación confirmatoria

- **Regla de activación que sugieren los datos:** reparar solo si UB − LB = 1 al terminar la inicialización.
  - Juntando el piloto (12 pares) y el diseño (60 pares), esa regla da **4 victorias y 0 derrotas** de la guiada frente al original:

    | Caso | Origen | Resultado de la guiada |
    |---|---|---|
    | 750_23 | Piloto | Certifica y el original no |
    | 1000_369 | Piloto | Certifica y el original no |
    | 750_155 | Diseño | Certifica y el original no |
    | 500_72 | Piloto | Certifica 0,9 s antes que el original |

  - También tiene un costo: en 750_145 de la familia 0–1, la guiada certifica 0,81 s más tarde.
  - Además, evita los dos empeoramientos de UB del punto 5.
- **Potencia insuficiente.**
  - Con una tasa de casos decisivos de alrededor del 3 %, los 120 pares reservados darían unos 3 o 4 casos decisivos.
  - La prueba del signo necesita al menos 6.
  - Con el diseño actual, la evaluación confirmatoria probablemente no podrá demostrar una mejora, aunque el efecto exista.
- **El grafo no se distingue del azar.** La hipótesis "guiado mejor que aleatorio" no tiene respaldo en el conjunto de diseño.
