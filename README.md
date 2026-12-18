# BPP-GP (Bin Packing Problem with Generalized Precedence Constraints)

El BPP-GP pide asignar ítems a contenedores numerados de capacidad C, respetando que ciertos pares de ítems queden separados al menos por una distancia mínima de contenedores, y usando el menor número de contenedores posible. Es una extensión del Bin Packing Problem original y fue formulado por Kramer, Dell'Amico e Iori (SBPO 2015; IJPR 2017), motivado por líneas de ensamblaje donde dos operaciones deben quedar suficientemente separadas para garantizar propiedades estructurales del producto.

## Propuesta

Integrar en **PrecPack** (Wang et al., 2026), el solucionador exacto abierto de referencia para BPP-GP, un módulo de **reparación con CP-SAT**. Al terminar la inicialización, el módulo intenta construir una solución con una posición menos que la mejor conocida (UB − 1), liberando un vecindario elegido por el grafo de precedencias. Si la brecha entre cotas es de una posición, cada reparación exitosa certifica el óptimo de inmediato. Una variante iterativa repite la reparación para brechas de 2 y 3.

## Estado (17-12-2026)

| Resultado | Cifras |
|---|---|
| Evaluación con brecha 1 (151 pares, 75 s, protocolo congelado) | Guiada 120 certificados frente a 84 del original (36–0), 86 con inicialización ampliada (34–0) y 104 con reparación aleatoria (16–0) |
| Extensión a brecha 2–3 (97 pares) | Iterativa 75 frente a 57 del original (18–0) y 59 de un paso (16–0) |
| Por familia | El efecto está en la familia 0–3 (brecha 1: 32–0); en la 0–1 no es significativo (4–0, p = 0,12) |
| Alcance | 12,3 % de los pares de 500 a 1.000 ítems tienen brecha 1 a 3; con efecto demostrado, 9,3 % (familia 0–3) |
| Resultados negativos | Brecha 4–6 sin efecto; más presupuesto de reparación no ayuda |
| Controles (fase 2) | La guiada vence a CP-SAT sobre el modelo completo (18–0) y la iterativa a la iterativa aleatoria (14–0); con brecha 1 la iterativa iguala a la guiada (121 frente a 120), así que se presenta un solo método |
| Gurobi | PrecPack solo lo usa con ≤ 100 ítems tras el preprocesamiento: en los 248 pares evaluados no se activa (comprobado en 20 pares) |
| Pendiente | Prueba a 300 s con 24 GiB (requiere un equipo con más memoria) |

El detalle de cada experimento está en [`Registro de experimentos BPP-GP.md`](Registro%20de%20experimentos%20BPP-GP.md), y la respuesta a la revisión en [`Plan de respuesta a la revisión.md`](Plan%20de%20respuesta%20a%20la%20revisi%C3%B3n.md).

## Estructura

| Carpeta o archivo | Contenido |
|---|---|
| `Prueba Piloto/` | Piloto integrado y módulo base de reparación (`piloto_otto.py`) |
| `Medicion/` | Métrica de tiempo hasta el certificado y primer diseño (`evaluar_75.py`, `analizar_certificacion.py`) |
| `Evaluacion reservada/` | Selección de instancias reservadas |
| `Cribado brecha 1/` | Cribado de 3.150 pares, diseño y evaluación confirmatoria con brecha 1 |
| `Diagnostico sin certificar/` | Diagnóstico de los pares no certificados y distancia a la solución |
| `Mecanismo de la reparacion/` | Análisis del mecanismo |
| `Mejoras de la reparacion/` | Reparación con todas las posiciones |
| `Brecha 2-3/` | Reparación iterativa: diseño, evaluación y más presupuesto |
| `Brecha 4-6/` | Diseño con brecha 4–6 (resultado negativo) |
| `Robustez 300s/` | Prueba preliminar con 300 s y 4 GiB |
| `Proximidad/` | Vecindario por proximidad (experimento 19) |
| `Respuesta revision/` | Tabla por familia, comprobación de Gurobi y controles de la fase 2 (protocolo, scripts, corridas e informe) |
| `parche/` | Diff sobre PrecPack e1c4291 que agrega el punto de reparación |
| `*.docx`, `*.pptx` | Últimas versiones del borrador, la guía de factibilidad, la guía de seguimiento, el guion y las presentaciones |

Cada carpeta de experimento contiene su `PROTOCOLO.md` (congelado antes de correr, con huellas SHA-256), las listas de pares, los scripts, los CSV de resultados, los informes y las carpetas `corridas*` con la telemetría y las soluciones validadas de cada corrida.

## Reproducir

1. Clonar PrecPack en la revisión `e1c4291` y aplicar el parche: `git apply parche/precpack_e1c4291_reparacion.patch`.
2. Compilar en Release. Las evaluaciones usaron MinGW (WinLibs, GCC 16.2) sin Gurobi; con Visual Studio hace falta una pila de 8 MB (`/STACK:8388608`).
3. Python 3.11 con OR-Tools 9.15.
4. La reparación se activa con la variable de entorno `PRECPACK_PILOT_REPAIR_PIPE=1`: PrecPack imprime `REPAIR lb tiempo posiciones…` al terminar la inicialización y lee de vuelta `ub posiciones…` o `0`. Los scripts `ejecutar_*.py` de cada carpeta implementan el otro extremo.
5. Las rutas a PrecPack y a sus instancias están fijadas en los scripts (`TRABAJO = ...`); ajustarlas al equipo local.

Las instancias Otto y los grafos BPP-GP se descargan del repositorio de PrecPack (`data/instances/otto`, `data/bpp-gp-graphs`). El preprint de PrecPack se cita y no se incluye.
