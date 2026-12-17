# Protocolo de la fase 2: controles que aíslan la idea

**Estado:** BORRADOR del 17-12-2026, sin congelar, sin scripts y sin corridas. Se congela al confirmar la ejecución.

Responde a la acción 2 de la revisión y a la última parte de la acción 3: si la variante iterativa equivale a la de un paso, se presenta un solo método.

## Preguntas

1. **¿Ayuda el vecindario guiado o basta con "llamar a CP-SAT"?** Se compara el método con CP-SAT sobre el **modelo completo**, desde la misma solución, con el objetivo fijado en la LB y el mismo presupuesto.
2. **¿Importa el guiado también con brecha 2–3?** Se compara la iterativa con una **iterativa aleatoria**, que prueba las mismas posiciones y el mismo presupuesto pero libera ítems al azar.
3. **¿Es la iterativa al menos tan buena como la de un paso con brecha 1?** Si lo es, se presenta un solo método, la reparación iterativa, para brechas de 1 a 3.

## Pares (sin sorteo)

Los mismos pares de las dos evaluaciones confirmatorias, con las mismas listas y huellas:
- **brecha 1:** `Cribado brecha 1/lista_evaluacion_brecha1.csv`, 151 pares (56 de la familia 0–1 y 95 de la 0–3);
- **brecha 2–3:** `Brecha 2-3/lista_evaluacion_brecha23.csv`, 97 pares (96 de la 0–3).

**Por qué se reutilizan:** no quedan pares nuevos con brecha de 1 a 3. Es aceptable porque el método no cambia y los controles nuevos se fijan antes de correr; se declara como limitación.

## Brazos (`ejecutar_fase2.py`, mismo binario `buildplain`, 75 s, 24 GiB y el mismo punto de reparación)

| Evaluación | Brazo | Nuevo o vuelto a correr | Qué hace |
|---|---|---|---|
| Brecha 1 | **global** | Nuevo | CP-SAT con todos los ítems libres, horizonte igual a la LB, pista igual al incumbente, 1 worker, hasta 0,75 s en total, incluida la construcción del modelo |
| Brecha 1 | **iterativa** | Nuevo | `run_iterative` (`Brecha 2-3/reparacion_iterativa.py`), sin cambios |
| Brecha 1 | **guided** | Vuelto a correr | `run_arm`, sin cambios; referencia del método corrida en la misma sesión |
| Brecha 2–3 | **global** | Nuevo | Igual que en brecha 1 |
| Brecha 2–3 | **aleatoria_iterativa** | Nuevo | La iterativa con ítems al azar: mismas posiciones, mismo orden, rondas de 24, 48 y 80 y 0,75 s. Los ítems salen al azar de los 3 × tamaño más cercanos, como la aleatoria de brecha 1, con la semilla `20261211 + rango` |
| Brecha 2–3 | **iterativa** | Vuelto a correr | Sin cambios; referencia del método en la misma sesión |

- **Brazos que se reutilizan de las evaluaciones:** original, inicialización ampliada y aleatoria en brecha 1; original y reparación de un paso en brecha 2–3.
- **Por qué se vuelve a correr el método:** compara los controles nuevos con un método corrido en la misma sesión y mide de paso la reproducibilidad frente a la evaluación original.
- **Detalles fijos:**
  - el orden de los brazos por par se baraja con `random.Random(20261211 + rango)`;
  - toda solución se valida antes de devolverla a PrecPack;
  - el brazo global solo devuelve una solución si tiene LB posiciones, y en ese caso certifica.
- **Procesos y momento:** 4 procesos en los núcleos 0, 2, 4 y 6, como en las evaluaciones. **Se lanza con Visual Studio Build Tools ya instalado** y sin otras cargas pesadas, para no alterar los tiempos.

## Análisis (fijado antes de correr; `analizar_fase2.py` con `analizar_certificacion.py`)

**Principal.** Para cada evaluación, el método (la guiada en brecha 1, la iterativa en brecha 2–3) frente a **cada control por separado**:
- casos decisivos y prueba del signo bilateral;
- corrección de Holm sobre los 4 controles de la evaluación:
  - brecha 1: original, ampliada, aleatoria y global;
  - brecha 2–3: original, un paso, aleatoria iterativa y global;
- ΔRMST(75) con intervalo bootstrap del 95 %, remuestreando instancias base.

Para el método se usa la corrida de esta sesión; los brazos reutilizados usan las corridas de la evaluación.

**Por familia.** La misma tabla para 0–1 y 0–3. La 0–3 se informa como resultado; la 0–1 como descriptiva, porque ya se sabe que allí no hubo efecto.

**Lecturas prefijadas:**
- **Pregunta 1:** el guiado aporta frente al modelo completo si la prueba del signo da p Holm < 0,05 a favor del método. Si el global iguala o supera al método, se informa tal cual y la contribución se reformula como "reparar con CP-SAT", no como "guiar el vecindario".
- **Pregunta 2:** el guiado importa con brecha 2–3 si la iterativa vence a la iterativa aleatoria con p Holm < 0,05.
- **Pregunta 3, un solo método:** se presenta solo la iterativa si en brecha 1 se cumplen dos condiciones:
  - **(a)** no pierde ningún caso decisivo frente a la guiada de esta sesión;
  - **(b)** el límite superior del intervalo del ΔRMST, iterativa menos guiada, es de 1 s o menos.

  El margen de 1 s es la tolerancia: el sobrecosto medido cuando todos certifican es de 0,05 a 0,21 s en la mediana. Si falla (a) o (b), se mantienen los dos métodos y se explica por qué.

**Secundarios:**
- **Reproducibilidad:** casos en que el método de esta sesión y el de la evaluación difieren en certificar o no, y diferencia mediana de tiempo.
- **Estados de CP-SAT del brazo global:** cuántas veces encuentra solución, demuestra infactibilidad o se queda sin tiempo.

## Costo estimado

Las estimaciones salen del tiempo de reloj medido en las evaluaciones: el brazo global debería durar como el original y los demás como los métodos parecidos.

| Brazo | Pares | Estimado en serie |
|---|---:|---:|
| Global, brecha 1 | 151 | ~1,75 h |
| Iterativa, brecha 1 | 151 | ~0,9 h |
| Guiada vuelta a correr, brecha 1 | 151 | ~0,9 h |
| Global, brecha 2–3 | 97 | ~1,1 h |
| Iterativa aleatoria, brecha 2–3 | 97 | ~1,05 h |
| Iterativa vuelta a correr, brecha 2–3 | 97 | ~0,7 h |
| **Total** | **744 corridas** | **~6,4 h en serie → 1,75–2,25 h con 4 procesos** |

**Opción reducida:** no volver a correr el método y usar las corridas de la evaluación. Son 496 corridas y **1,25–1,75 h**, pero pierde la comparación en la misma sesión y la medida de reproducibilidad.

## Antes de lanzar

1. Escribir `reparacion_fase2.py` (brazos global e iterativa aleatoria), `ejecutar_fase2.py` y `analizar_fase2.py`.
2. Hacer una prueba de humo: 2 pares por evaluación y por brazo con 20 s, menos de 3 minutos.
3. Congelar las huellas SHA-256 de las listas, los scripts y el binario (debe seguir siendo 76c8bb55…a565c3).
4. Lanzar con tu confirmación.
