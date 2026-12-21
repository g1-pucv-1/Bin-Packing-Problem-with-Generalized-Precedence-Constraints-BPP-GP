# Plan de respuesta a las tres acciones de la revisión

**Fecha:** 18-12-2026 · **Estado:** fase 1 completada el 17-12 (borrador _10, guía _7, presentación de avances y guion _3; tabla por familia en `Respuesta revision/tabla_familia.py` y `.csv`). Fase 2 completada el 18-12 (experimento 20; borrador _12, guía _9 y guion _4). La comprobación de Gurobi a 75 s de la fase 3 ya está hecha (Gurobi no se activa en esta población). La fase 4 se hizo el 18-12 en su opción (b), con 12 GiB y solo los decisivos (experimento 21): el original agota los 300 s en 33 de 54 decisivos, los certifica en 15 y agota la memoria en 6 (borrador _13, guía _10, guion _5 y diapositiva 6 actualizados). La versión con 24 GiB sigue pendiente de otro equipo.

## Hechos comprobados antes de planificar

| Punto de la revisión | Qué se comprobó | Consecuencia |
|---|---|---|
| Límite de la tabla 5 por tamaño | La tabla 5 del preprint usa **PrecPack (75)** para todos los tamaños, de 20 a 1.000 ítems, con un hilo y 24 GiB de memoria contabilizada por BBR (sección 4). | Resuelto: 75 s es el límite correcto. |
| Memoria a 75 s | Las evaluaciones a 75 s **ya usaron 24.576 MiB**, como el artículo, con 4 procesos. El pico máximo fue de 3,38 GiB (brecha 1) y 3,07 GiB (brecha 2–3); ninguna corrida pasó de 4 GiB. | A 75 s la memoria nunca limitó. Lo único distinto de la referencia es la falta de Gurobi. |
| Memoria a 300 s | La prueba de robustez usó 4 GiB, y el original agotó la memoria en 70 de 107 corridas. | La conclusión "no solo adelanta" depende de un tope que el artículo no usa. Hay que repetirla con 24 GiB. |
| Gurobi y la brecha | El refuerzo de la cota con Gurobi (`solver.cpp`, ~l. 277) corre **después** del punto de reparación (`initial_bounds.cpp`, l. 3351). | La brecha que ve la reparación no cambia con Gurobi. Lo que cambia es la cota posterior: el original puede certificar antes. Re-cribar sirve para comprobarlo. |
| Efecto por familia (brecha 1) | 0–1: 35 frente a 31 de 56, **4–0, p = 0,12**, ΔRMST −7,5 s. 0–3: 85 frente a 53 de 95, **32–0, p = 4,7·10⁻¹⁰**, ΔRMST −27,3 s. Brecha 2–3: 96 de 97 pares son 0–3. | La revisión tiene razón: el efecto demostrado es de la familia 0–3. |
| Tamaños de 250 a 750 | El preprint (sección 4.1) dice que Otto original trae n ∈ {20, 50, 100, 1000} y que los conjuntos de 250, 500 y 750 los **creó Kramer et al. (2017)** con los mismos parámetros. | Hay que corregir la cita en el borrador y la guía. |
| ¿Ya existe una prueba de UB − 1 en PrecPack? | Sí: la "one-fewer-bin test" (sección 2.3) intenta **demostrar** que UB − 1 es infactible con ventanas de posiciones, pero no **busca** una solución. | Es una diferencia que hay que explicar en la descripción del método. |

## Acción 1. Comparar contra PrecPack en su configuración de referencia

**Objetivo:** que el efecto se mantenga con Gurobi y con 24 GiB, también a 300 s.

> **Actualización 17-12-2026 (tras instalar Gurobi):** Gurobi 13.0.2 está instalado y PrecPack compila con él (MSVC). Pero PrecPack solo usa Gurobi si la instancia preprocesada tiene a lo más 100 ítems, y en los 248 pares de las evaluaciones ninguno baja de 500 (`Respuesta revision/NOTA_gurobi.md`). Por eso los pasos 1.3 y 1.4 (re-cribar y evaluar a 75 s con Gurobi) no cambian el algoritmo; basta con documentarlo, y si se quiere, con una comprobación corta. Sigue pendiente el paso 1.5: 300 s con 24 GiB.


| Paso | Qué | Quién | Costo |
|---|---|---|---|
| 1.1 | Obtener la licencia académica de Gurobi e instalar Gurobi 13.0.x, la versión que usa el artículo | **Usuario**: registro con correo institucional y activación desde la red de la universidad | 30–60 min |
| 1.2 | Compilar PrecPack e1c4291 con Gurobi y el mismo parche de reparación; pasar las pruebas del repositorio, incluidas las de Gurobi; congelar la huella del binario nuevo | Yo | 1–2 h |
| 1.3 | Re-cribar con Gurobi los pares de las dos evaluaciones (151 + 97) hasta el punto de reparación, para confirmar que la brecha no cambia | Yo | ~15 min |
| 1.4 | **Evaluación a 75 s con Gurobi:** original y método en los 248 pares, con 24 GiB y 4 procesos, porque a 75 s el pico está por debajo de 3,4 GiB | Yo, con protocolo congelado | 496 corridas, **2,5–3,5 h** |
| 1.5 | **Robustez a 300 s con 24 GiB:** original y método en los pares que el original con Gurobi no certifique a 75 s (unos 100), **un proceso a la vez** para no sobresuscribir la memoria | Depende de la memoria disponible, ver abajo | ~200 corridas, **8–15 h** en serie |

**Restricción de memoria para 1.5:** el equipo tiene 15,3 GB físicos, así que 24 GiB por proceso **no cabe sin sobresuscribir**. Las opciones son:
- **(a)** usar un equipo de 32 GB o más, de un laboratorio o de la nube, con el mismo binario y protocolo, y declarar el cambio de equipo;
- **(b)** en este equipo, un proceso a la vez con un tope de 12 GiB, informado como configuración intermedia, que no blinda la afirmación;
- **(c)** limitar la afirmación a 75 s y retirar la conclusión a 300 s.

Recomiendo **(a)**; si no hay equipo, **(c)**, que es lo honesto.

**Lectura prefijada:**
- **Se mantiene** si con Gurobi la prueba del signo da p < 0,05 frente al original en cada evaluación.
- **Se mantiene en parte** si sigue siendo significativa en 0–3 y no en el total.
- **No se mantiene** si no es significativa; en ese caso se informa tal cual.

## Acción 2. Añadir el control que aísla la idea

**Objetivo:** mostrar que lo que ayuda es el **vecindario guiado**, no solo "llamar a CP-SAT", y presentar un solo método si la iterativa equivale a la de un paso.

| Brazo nuevo | Pares | Detalle |
|---|---|---|
| **CP-SAT global** | 151 (brecha 1) + 97 (brecha 2–3) | Modelo completo con horizonte igual a la LB, pista igual al incumbente, 1 worker y los mismos 0,75 s, por el mismo punto de reparación. El sondeo del experimento 19 hace esperar que falle casi siempre, pero hay que medirlo integrado. |
| **Aleatoria iterativa** | 97 (brecha 2–3) | La iterativa con ítems al azar (la misma semilla por par que la aleatoria de brecha 1). |
| **Iterativa en brecha 1** | 151 | Si en brecha 1 coincide con la de un paso, se presenta **un solo método, la reparación iterativa**, para brechas de 1 a 3. Por construcción su primera pasada es la misma secuencia; solo puede diferir si sigue con más posiciones. |

- **Método congelado:** el mismo binario y los mismos scripts que en las evaluaciones. Se reutilizan los brazos ya corridos; el ruido entre corridas idénticas está medido en el experimento 7.
- **Análisis:** ΔRMST con intervalo bootstrap y prueba del signo con Holm **frente a cada control por separado**, por evaluación y por familia.
- **Costo:** 496 corridas a 75 s, con un techo serial de 10,3 h; con 4 procesos, **1,5–2,5 h**. Corre en este equipo.
- **Riesgo:** reutiliza los pares de evaluación. Es aceptable porque el método no cambia y los controles se fijan antes de correr, pero se declara.

**Resultado (18-12-2026, 744 corridas sin fallas; `Respuesta revision/Fase 2/informe_fase2.md`):**
- **El guiado aporta:** la guiada vence a CP-SAT sobre el modelo completo, 120 frente a 102 (18–0, p Holm = 1,5e-5), y la iterativa vence a la iterativa aleatoria, 75 frente a 61 (14–0, p Holm = 2,4e-4).
- **Un solo método:** con brecha 1, la iterativa certifica 121 y la guiada 120 (1–0, ΔRMST −0,51 s [−1,52; +0,01]). Se presenta la reparación iterativa guiada para brechas de 1 a 3.
- **Reproducibilidad:** ningún par cambia de certificado al repetir el método. La familia 0–1 sigue sin efecto significativo.

## Acción 3. Reescribir la contribución y la tabla de resultados

Una parte se puede hacer ya, sin experimentos; el resto, cuando estén los resultados de las acciones 1 y 2.

**Ahora:**
- **Tabla principal por familia:** filas 0–1 y 0–3 por evaluación, con certificados, decisivos, p y ΔRMST frente a cada control. En 0–1 se informa "sin efecto significativo (4–0, p = 0,12)".
- **Contribución acotada:** "en la familia 0–3, con brecha de 1 a 3 posiciones", con cifras separadas por control y no un solo número frente al original.
- **Quitar la memoria limitada como régimen favorable:** en el borrador, la guía, la presentación y el guion, eliminar "con 300 s y 4 GiB certifica casos que el original no resuelve" hasta tener la acción 1.5.
- **Descripción precisa del guiado:** qué posición se elimina, cómo se ordena (ocupación más arcos que la cruzan), qué ítems se liberan (los de la posición, los extremos de arcos tensos y los vecinos), el tamaño de las rondas y el presupuesto. Diferencias:
  - **con RINS:** RINS fija las variables donde coinciden el incumbente y la relajación lineal; aquí no hay relajación lineal, y el vecindario sale del grafo y de la posición a eliminar;
  - **con LNS:** el LNS clásico es una metaheurística que itera destruir y reparar para mejorar; aquí son unas pocas reparaciones con un objetivo fijo (UB − 1) dentro de un solucionador exacto;
  - **con la prueba de una posición menos de PrecPack:** esa prueba busca demostrar infactibilidad; la reparación busca una solución.
- **Cita de los tamaños:** atribuir 250, 500 y 750 a Kramer et al. (2017).

**Con los resultados:**
- unificar "reparación iterativa" como único método si la acción 2 lo respalda;
- incorporar la configuración con Gurobi como resultado principal o como límite, según lo que dé la acción 1.

## Orden propuesto

| Fase | Contenido | Duración | ¿Bloqueada? |
|---|---|---|---|
| **1** | Acción 3, parte "ahora" (borrador _10, guía _7, presentación y guion) | ~1 h de edición | No |
| **2** | Acción 2: protocolo, prueba de humo y 744 corridas (opción completa) | 1,75–2,25 h de cómputo | **Completada el 18-12** |
| **3** | Acción 1, pasos 1.1–1.4 | 3–5 h en total | Necesita la licencia de Gurobi (paso 1.1, tuyo) y tu confirmación |
| **4** | Acción 1, paso 1.5 | 2,5–3,25 h (39 corridas decisivas, 1 proceso) | Decidido el 18-12: opción (b), tope de 12 GiB, solo los decisivos. Protocolo congelado en `Robustez 12GiB/PROTOCOLO.md`. **Completada el 18-12 (exp. 21):** de 54 decisivos, el original certifica 15, agota 300 s en 33 y agota 12 GiB en 6 |
| **5** | Acción 3, parte final, con los resultados | ~1 h | Hecha para las fases 2 y 3 (método único, controles y Gurobi en los documentos); también para la fase 4 (borrador _13, guía _10, guion _5 y diapositiva 6) |

Las fases 1 y 2 se pueden hacer mientras consigues la licencia de Gurobi.
