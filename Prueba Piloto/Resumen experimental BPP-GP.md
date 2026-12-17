# Resumen experimental del proyecto BPP-GP

**Fecha de corte.** 11 de diciembre de 2026.

**Pregunta del proyecto.** ¿Cuándo conviene activar una reparación CP-SAT en PrecPack para **certificar antes el óptimo** con el mismo tiempo total y frente a controles con un presupuesto comparable?

**Resultado principal.** A 75 segundos, el guiado certificó **8 de 12 instancias Otto**, frente a **6 de 12** en cada control. En una segunda muestra de 30 casos abiertos se verificó margen para mejorar la solución factible en **18 de 30**. El efecto de certificación se concentró en dos instancias. La evidencia respalda la factibilidad del proyecto con la configuración probada, sin Gurobi. BM-ILS aporta una referencia histórica de calidad primal.

## Problema y método

En el **empaquetado unidimensional con precedencias generalizadas** (BPP-GP), cada ítem de peso positivo \(w_i\) se asigna a una posición entera \(b_i\). La suma de pesos de cada posición debe respetar la capacidad \(C\). Un arco \(i\to j\) impone \(b_j-b_i\ge t_{ij}\), donde la separación es un entero no negativo. Se minimiza \(\max_i b_i\), contando posiciones intermedias vacías. El problema contiene el *bin packing* clásico cuando el grafo carece de arcos y es fuertemente NP-difícil. [Definición de BPP-GP](https://doi.org/10.1080/00207543.2017.1341065)

**UB** es el valor de una asignación factible, **LB** es una cota inferior válida y **UB − LB** es la brecha absoluta en posiciones. La igualdad de cotas certifica el óptimo. PrecPack realiza una búsqueda exacta mediante *branch–bound–and–remember* (BBR). [Preprint de PrecPack](https://arxiv.org/html/2609.17368v1)

La reparación parte de la solución incumbente tras la inicialización y antes de BBR. Intenta eliminar una posición, renumera las posteriores y libera los ocupantes de la eliminada. El orden de posiciones candidatas considera los ocupantes y los arcos ajustados que quedarían violados. El **guiado** prioriza los extremos de esos arcos y completa por cercanía. El **aleatorio** comparte el orden de posiciones candidatas y completa mediante muestreo entre ítems cercanos. Por tanto, ambos brazos comparten parte del uso de la estructura del problema.

CP-SAT busca una asignación con horizonte UB−1, ventanas de precedencia y capacidad residual. Se intentan hasta 12 posiciones con tamaños de vecindario objetivo de 24, 48 y 80 ítems y hasta 0,25 s por llamada, dentro del presupuesto del brazo. PrecPack valida las mejoras y continúa BBR con el tiempo restante. La inviabilidad de un vecindario solo descarta las asignaciones compatibles con los ítems fijados.

## Diseño y resultados por etapa

| Etapa | Muestra y presupuesto | Resultado |
|---|---|---|
| Piloto externo | 30 casos de la familia 0–3, 10 por tamaño de 500, 750 y 1.000 ítems. PrecPack produce una semilla con límite de 1 s. Cada reparación usa el presupuesto restante hasta 5 s. | Cuatro semillas ya tenían certificado. Entre las 26 abiertas, el guiado mejoró la semilla en **19** y el aleatorio en **18**. Frente al original a 5 s, el guiado registró **6 mejoras, 5 empates y 19 retrocesos** de UB. El original certificó 7 casos y cada flujo externo conservó 4 certificados. |
| Piloto integrado a 5 s | Primeros cuatro casos de cada tamaño según el orden muestreado del piloto externo. Tres brazos en 12 casos 0–3. Los híbridos tuvieron hasta 0,75 s de reparación dentro de los 5 s. | Guiado frente al original: **7 mejoras, 5 empates y 0 retrocesos** de UB. Aleatorio: **6, 6 y 0**. Los tres certificaron los mismos **3 óptimos**. La brecha absoluta media pasó de **5,50** a **4,92** posiciones con el guiado. |
| Acción 1, piloto a 75 s | Las mismas 12 instancias. Cuatro brazos, 48 corridas. Se añadió el control **extra_init**, que amplía la inicialización nativa de 3 a 3,75 s dentro de los mismos 75 s. Los híbridos mantuvieron los 3 s nativos y dispusieron de hasta 0,75 s para la reparación. | Guiado frente al original: **3 mejoras, 9 empates y 0 retrocesos** de UB. Frente a cada uno de los otros controles: **2, 10 y 0**. Certificación: **8/12** con guiado y **6/12** en cada control. |
| Acción 2, margen primal | 61 pares cribados con PrecPack a 75 s. Se retuvieron 30 con UB > LB, de 750 y 1.000 ítems, 15 por familia de separaciones. Se excluyeron las 30 bases del piloto inicial. | La búsqueda larga mejoró **15/30** y ahorró **19 posiciones**. La validación cruzada añadió **3 casos y 6 posiciones**. En total, **18/30** casos y **25 posiciones** de mejora demostrada sobre 443 de brecha inicial. Los otros **12** quedaron indeterminados. |

### Acción 1 y tiempo de certificación

Los tiempos siguientes se calcularon con el CSV de la acción 1. El tiempo del solucionador al terminar con estado **OPTIMAL** se usa como tiempo de certificación. Para el promedio restringido, las corridas sin certificado cuentan como 75 s. Los cortes de 5 y 30 s corresponden a corridas configuradas desde el inicio para 75 s.

| Brazo | Certificadas a 5 s | A 30 s | A 75 s | Tiempo medio restringido a 75 s |
|---|---:|---:|---:|---:|
| Original | 4/12 | 5/12 | 6/12 | 44,16 s |
| Original con inicialización ampliada | 4/12 | 5/12 | 6/12 | 44,44 s |
| Reparación aleatoria | 4/12 | 5/12 | 6/12 | 44,62 s |
| Reparación guiada | 6/12 | 7/12 | 8/12 | 32,49 s |

En **instance_n=750_23**, el guiado certificó 103 posiciones en **3,33 s**. En **instance_n=1000_369**, certificó 220 en **3,09 s**. En ambos alcanzó directamente la LB disponible y los otros tres brazos terminaron una posición por encima. La tercera victoria frente al original, **instance_n=1000_23**, fue de 138 a 137 posiciones, con LB de 136 y empate de UB entre el guiado y los otros dos brazos. Tres de las siete victorias del guiado a 5 s se repitieron frente al original a 75 s.

### Acción 2 y lectura de los casos abiertos

La selección retuvo los primeros casos abiertos de un orden predefinido por tamaño, con semilla **20261211 + n**. Las cuotas para 750–01, 750–03, 1000–01 y 1000–03 fueron **8, 7, 7 y 8**. Los 30 pares corresponden a **19 bases distintas**, pues una base puede aparecer con dos familias de arcos etiquetados.

La referencia empezó en la UB observada a 75 s. Probó vecindarios CP-SAT hasta 30 s, PrecPack extendido hasta 300 s con 768 MiB de memoria BBR contabilizada y, si hacía falta, el modelo completo CP-SAT para el horizonte UB₇₅−1. El presupuesto nominal fue **1.800 s por caso**, con parada al obtener una mejora factible o concluir una prueba. Diez mejoras provinieron de los vecindarios y cinco de PrecPack extendido. Las otras quince búsquedas terminaron sin testigo ni certificado.

| Familia de separaciones | Casos abiertos | Mejora en búsqueda larga | Mejora con ambas evidencias | Ahorro combinado |
|---|---:|---:|---:|---:|
| 0–1 | 15 | 5 | 8 | 14 posiciones |
| 0–3 | 15 | 10 | 10 | 11 posiciones |
| Total | 30 | 15 | 18 | 25 posiciones |

Para la validación cruzada se comprobó que la asignación de la otra familia respetara la capacidad y todos los arcos etiquetados del caso receptor. Los tres testigos adicionales son de 0–1: **750_327** (413 → 411), **1000_33** (528 → 527) y **1000_181** (538 → 535). Este último agotó la búsqueda larga sin reducir 538. Los 25 ahorros son un **mínimo demostrado de margen primal**, dado que el protocolo puede terminar con la primera mejora. Los casos sin testigo conservan incertidumbre sobre la UB y la LB.

## Interpretación para un análisis posterior

- **Certificación.** A 75 s, el control con más inicialización obtuvo una de las tres mejoras de UB del guiado frente al original. Las otras dos sobrevivieron a ese control y al aleatorio y produjeron certificados. Esto motiva evaluar una activación selectiva cuando la brecha disponible es de una posición. La regla de activación es una hipótesis derivada del piloto.
- **Calidad primal.** El 18/30 mide existencia de margen en casos abiertos mediante búsquedas extendidas y transferencias válidas. En **1000_462** de 0–1, una UB de 146 bajó a 145, igualando la LB válida. La tasa de certificación de la reparación integrada se mide en la acción 1.
- **Validez externa.** La acción 1 reutiliza las 12 instancias del piloto a 5 s y cubre solo la familia 0–3. La acción 2 cubre ambas familias y selecciona casos abiertos. Para evaluar generalización, la unidad de separación entre diseño y evaluación debe ser la instancia base. Un análisis confirmatorio puede comparar el tiempo hasta certificado con censura, mantener el control de inicialización y el aleatorio y reportar resultados por tamaño y familia.
- **Alcance de BM-ILS.** Para 1.000 ítems en 0–1, la tabla 5 reporta 0,63 % de brecha con BM-ILS a 300 s y 1,36 % con PrecPack a 75 s. En 0–3 reporta 2,04 % y 1,97 %. Difieren equipos, presupuestos y cotas de referencia. Los experimentos propios comparan variantes de PrecPack. Una afirmación de superioridad en calidad primal frente a BM-ILS requiere valores por instancia o un ejecutable, además de casos y presupuestos equiparables. [Tabla 5 del preprint](https://arxiv.org/html/2609.17368v1#S4.SS3.SSS3)
- **Antecedentes y corrección de referencia.** Ya existen FFSS-LS-LNS para BPP-GP y métodos de selección de vecindarios por dependencias. La pregunta específica es cuándo la reparación adelanta la certificación en PrecPack. La cifra de **278 óptimos, 1,28 % y 39,02 s** corresponde a BPP-P en la tabla 4. Para BPP-GP de 1.000 ítems en 0–3, la tabla 5 reporta **247 óptimos, 1,97 % y 43,79 s**. [FFSS-LS-LNS](https://www.din.uem.br/sbpo/sbpo2015/pdf/142927.pdf) · [LNS por dependencias](https://doi.org/10.4230/LIPIcs.CP.2025.20) · [Tablas 4 y 5](https://arxiv.org/html/2609.17368v1#S4.SS3)

## Datos y reproducción

**Entorno.** PrecPack en la revisión **e1c4291888d3e2b9c4dd42ad80e2727ce4aab3c5**, OR-Tools 9.15.6755, Python 3.11, Windows y Ryzen 9 6900HX. Compilación Release sin Gurobi, sin LTO ni optimizaciones nativas. Un hilo por ejecución. Límite de memoria contabilizada por BBR de 4.096 MiB en los pilotos a 5 s y 24.576 MiB en la acción 1 y el cribado de la acción 2. Ese límite es un tope configurado y no representa memoria física reservada. [Código y datos de PrecPack](https://github.com/Sunkanghong-Wang/PrecPack/tree/e1c4291888d3e2b9c4dd42ad80e2727ce4aab3c5)

| Archivo | Contenido |
|---|---|
| [resultados_otto.csv](resultados_otto.csv) | Una fila por instancia del piloto externo. Registra la semilla, la UB por reparación y el original a 5 s. |
| [resultados_integrados.csv](resultados_integrados.csv) | Una fila por instancia y brazo del piloto integrado a 5 s. |
| [accion_1_precpack_75s.csv](accion_1_precpack_75s.csv) | 48 filas. Campos principales: **arm**, **lower**, **upper**, **status**, **solver_s**, **hook_lb**, **hook_ub** y **repair_ub**. El último representa la UB devuelta por la reparación antes de BBR cuando hubo una mejora aceptada. |
| [accion_2_seleccion_otto.csv](accion_2_seleccion_otto.csv) | 61 filas de cribado. El filtro **upper > lower** recupera la cohorte de 30 casos abiertos. |
| [accion_2_referencia_validada.csv](accion_2_referencia_validada.csv) | Una fila por caso seleccionado, con cotas iniciales y finales, estado, método y tiempo. Incluye la búsqueda larga. Si hubo duplicados, se conservó la ejecución que comenzó primero, con independencia del resultado. |
| [piloto_precpack_otto.zip](piloto_precpack_otto.zip) | Scripts, instrucciones, resultados y asignaciones de los pilotos a 5 s. |
| [evidencia_revision_BPP-GP.zip](evidencia_revision_BPP-GP.zip) | Parche, scripts, CSV, asignaciones y testigos de las acciones 1 y 2. **work/protocolo_revision.txt** contiene comandos de reproducción y **work/accion2_cruce/testigos_cruzados.csv** contiene los tres testigos cruzados. |
| [Guía de factibilidad revisada](Gu%C3%ADa%20de%20factibilidad%20BPP-GP%20revisada.docx) | Documento de decisión para revisión externa. |

**Cómo recalcular.** Emparejar por **(family, instance)** y comparar **upper** entre brazos, donde el menor es mejor. Contar certificados mediante **status = OPTIMAL**. Para reconstruir la evidencia combinada de la acción 2, unir las referencias con los testigos cruzados por la misma clave, tomar el menor valor entre **upper_ref** y **upper_transferred** cuando exista transferencia y restarlo de **upper75**. Cada caso cuenta una sola vez. Las asignaciones del paquete permiten verificar la capacidad, las precedencias y el valor de objetivo frente al grafo de la revisión fijada.
