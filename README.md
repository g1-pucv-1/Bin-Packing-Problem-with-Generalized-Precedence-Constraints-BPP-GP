# BPP-GP (Bin Packing Problem with Generalized Precedence Constraints)

El BPP-GP pide asignar ítems a contenedores numerados de capacidad C, respetando que ciertos pares de ítems queden separados al menos por una distancia mínima de contenedores, y usando el menor número de contenedores posible. Es una extensión del Bin Packing Problem original y fue formulado por Kramer, Dell'Amico e Iori (SBPO 2015; IJPR 2017), motivado por líneas de ensamblaje donde dos operaciones deben quedar suficientemente separadas para garantizar propiedades estructurales del producto.

## Propuesta

Integrar en **PrecPack** (Wang et al., 2026), el solucionador exacto abierto de referencia para BPP-GP, un módulo de **reparación con CP-SAT**. Al terminar la inicialización, el módulo intenta construir una solución con una posición menos que la mejor conocida (UB − 1), liberando un vecindario elegido por el grafo de precedencias. Si la brecha entre cotas es de una posición, cada reparación exitosa certifica el óptimo de inmediato. Una variante iterativa repite la reparación para brechas de 2 y 3.

## Estado (23-12-2026)

| Resultado | Cifras |
|---|---|
| Evaluación con brecha 1 (151 pares, 75 s, protocolo congelado) | Guiada 120 certificados frente a 84 del original (36–0), 86 con inicialización ampliada (34–0) y 104 con reparación aleatoria (16–0) |
| Extensión a brecha 2–3 (97 pares) | Iterativa 75 frente a 57 del original (18–0) y 59 de un paso (16–0) |
| Por familia | El efecto está en la familia 0–3 (brecha 1: 32–0); en la 0–1 no es significativo (4–0, p = 0,12) |
| Alcance | 12,3 % de los pares de 500 a 1.000 ítems tienen brecha 1 a 3; con efecto demostrado, 9,3 % (familia 0–3) |
| Resultados negativos | Brecha 4–6 sin efecto; más presupuesto de reparación no ayuda |
| Controles (fase 2) | La guiada vence a CP-SAT sobre el modelo completo (18–0) y la iterativa a la iterativa aleatoria (14–0); con brecha 1 la iterativa iguala a la guiada (121 frente a 120), así que se presenta un solo método |
| Gurobi | PrecPack solo lo usa con ≤ 100 ítems tras el preprocesamiento: en los 248 pares evaluados no se activa (comprobado en 20 pares) |
| Robustez 12 GiB | A 300 s con 12 GiB, de los 54 decisivos el original certifica 15 (adelanto), agota el tiempo en 33 y la memoria en 6; el método certifica los 54 en unos 3 s (resultado intermedio) |
| Familia 0–1 (análisis A4 y exp. 22) | En 0–1 con brecha 1 hay que empaquetar casi sin holgura (mediana 0,16 posiciones) y las precedencias no orientan el vecindario; los vecindarios por capacidad suman como mucho 2 de 38 pares, así que no se integran |
| Brecha ≥ 4 (exp. 26) | Lectura prefijada mixta: la LB cierra cerca de 1/5 de la brecha y la UB cerca de la mitad. Hay dos regímenes: el habitual (brecha 4–9) lo certifica casi entero PrecPack; el de ítems grandes (la mitad mayores que C/2, el 39 % de los pares) queda abierto y necesita ambas cotas |
| Regla de lista (exp. 28 a 31, exploratorios) | En brecha ≥ 4, una regla de lista clásica iguala a CP-SAT sobre el modelo completo (27 y 26 de 37 pares 0–3, frente a 9 del original). No se encadena con la reparación (0 de 102) |
| Reparación frente a PrecPack con la regla (exp. 32, protocolo congelado) | En los mismos 248 pares, 121 certificados frente a 84 con brecha 1 (37–0) y 79 frente a 65 con brecha 2–3 (14–0) |
| Réplica con desfases nuevos (exp. 33, protocolo congelado) | 291 pares 0–3 nunca corridos: 134 frente a 91 de 155 con brecha 1 (43–0) y 103 frente a 94 de 136 con brecha 2–3 (9–0, efecto menor). Los grafos originales comparten la secuencia de desfases |
| Ítems grandes (exp. 35, protocolo congelado) | En 48 pares nuevos, la brecha final mediana baja de 14 a 4 con la cota de emparejamiento y la búsqueda por ventanas (47 mejor, 1 peor); con cota y haz queda en 5,5. Cierra 2 pares frente a 0 |
| Ítems grandes (exp. 38, protocolo congelado) | En 96 pares nuevos, las cotas nuevas y la búsqueda por expulsión certifican 22 óptimos en 75 s; PrecPack solo, 0, y las mismas cotas con haz, 2. La brecha mediana es 2, 14 y 5 |
| Expulsión frente a BM-ILS (exp. 40, protocolo congelado) | En los mismos 96 pares, con iguales cotas y tiempo, la expulsión certifica 22 y BM-ILS (Kramer et al., 2017; versión propia) 7. La brecha mediana es 2 y 3 |
| Pendiente | La prueba con 24 GiB requiere un equipo con más memoria |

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
| `Robustez 12GiB/` | Fase 4: los 39 decisivos con 300 s y 12 GiB (exp. 21) |
| `Familia 0-1/` | Análisis A4: por qué la familia 0–1 no responde, y criba de vecindarios por capacidad (experimento 22, resultado negativo) |
| `Diagnostico brecha 4+/` | Diagnóstico de brecha ≥ 4 (experimento 26): protocolo, scripts, corridas, informe prefijado y análisis complementario |
| `Propuestas nuevas/emparejamiento/` | Cota por emparejamiento, búsqueda en haz, ventanas y expulsión para ítems grandes (experimentos 27, 34, 36 y 37, exploratorios) |
| `Items grandes integrados/` | Evaluación de la cota y las ventanas integradas en PrecPack (experimento 35, protocolo congelado) |
| `Propuestas nuevas/bmils/` | Reimplementación de BM-ILS (Kramer et al., 2017) y su validación contra las tablas publicadas (experimento 39) |
| `Control BM-ILS/` | Comparación de BM-ILS con la expulsión en los mismos 96 pares (experimento 40, protocolo congelado) |
| `Expulsion integrada/` | Evaluación de las cotas nuevas y la búsqueda por expulsión integradas en PrecPack (experimento 38, protocolo congelado) y verificación de sus certificados |
| `Global y reparacion/` | CP-SAT global antes de la reparación en brecha ≥ 4 (experimento 28): protocolo, scripts e informe |
| `Global integrado/` | CP-SAT global integrado en PrecPack, 86 pares nuevos (experimento 29): protocolo, scripts, corridas e informes |
| `Mecanismo CP-SAT/` | Por qué funcionaba CP-SAT global: una regla de lista lo iguala (experimento 30) |
| `Regla y reparacion/` | Reparación desde la solución de la regla de lista: resultado negativo (experimento 31) |
| `Comparacion con regla/` | Reparación frente a PrecPack con la regla de lista: la ventaja se sostiene (experimento 32) |
| `Replica con desfases nuevos/` | Réplica en instancias con desfases nuevos: la ventaja se confirma (experimento 33) |
| `Proximidad/` | Vecindario por proximidad (experimento 19) |
| `Respuesta revision/` | Tabla por familia, comprobación de Gurobi y controles de la fase 2 (protocolo, scripts, corridas e informe) |
| `parche/` | Diff sobre PrecPack e1c4291 que agrega el punto de reparación |
| `*.docx`, `*.pptx` | Versión vigente de cada documento: borrador _16, guía de factibilidad _13, guía de seguimiento _6, guion _5 y dos presentaciones (`BPP-GP reparación CP-SAT en PrecPack.pptx`, diapositivas 1–3; `BPP-GP avances y resultados.pptx`, diapositivas 4–6). Al crear una versión nueva se elimina la anterior; las versiones previas quedan en el historial de git |

Cada carpeta de experimento contiene su `PROTOCOLO.md` (congelado antes de correr, con huellas SHA-256), las listas de pares, los scripts, los CSV de resultados, los informes y las carpetas `corridas*` con la telemetría y las soluciones validadas de cada corrida.

## Reproducir

La propuesta tiene dos partes: un **parche a PrecPack**, que abre un punto de reparación al terminar la inicialización, y los **scripts de Python**, que reciben la solución por ese punto, la reparan con CP-SAT y la devuelven. Los pasos siguientes reconstruyen el entorno de las evaluaciones y corren el método en un par, en unos minutos. Después se puede repetir cualquier experimento con los comandos de su `PROTOCOLO.md`.

### 0. Requisitos

| Componente | Versión usada | Nota |
|---|---|---|
| Sistema | Windows 11 (Ryzen 9 6900HX, 8 núcleos, 15,3 GB) | Los scripts también corren en Linux: fijan el núcleo con `os.sched_setaffinity`. En macOS esa llamada no existe |
| Compilador | GCC 16.2 (WinLibs POSIX UCRT, `winget install BrechtSanders.WinLibs.POSIX.UCRT`) | Cualquier compilador C++20 sirve; con MSVC hay que agrandar la pila (ver el paso 1) |
| CMake y Ninja | CMake ≥ 3.20 | PrecPack exige 3.20 |
| Python | 3.11.9 | `ortools==9.15.6755` (instala numpy y protobuf). Para los ítems grandes (exp. 27 y 34 a 40), también `scipy` (aquí, 1.17.1); `Propuestas nuevas/sondas/cota_match.py` usa además `networkx` |
| Gurobi | No | PrecPack solo lo usa con 100 ítems o menos tras el preprocesamiento, y ningún par evaluado baja de 500 (`Respuesta revision/NOTA_gurobi.md`) |
| Memoria | 24 GiB de tope por proceso (`--memory-limit-mb 24576`) | Es un tope de PrecPack, no memoria reservada: a 75 s el pico máximo fue de 3,4 GiB. Las pruebas a 300 s sí la agotan (ver `Robustez 300s/` y `Robustez 12GiB/`) |

### 1. Compilar PrecPack con el punto de reparación

Desde la carpeta de trabajo (`<TRABAJO>`, ver el paso 3):

```powershell
git clone https://github.com/Sunkanghong-Wang/PrecPack.git
cd PrecPack
git checkout e1c4291
git apply <ruta a este repositorio>\parche\precpack_e1c4291_reparacion.patch
cmake -S code -B ..\buildplain -G Ninja -DCMAKE_BUILD_TYPE=Release -DPRECPACK_GUROBI=OFF -DPRECPACK_ENABLE_IPO=OFF -DPRECPACK_HAS_MARCH_NATIVE=OFF -DPRECPACK_HAS_MTUNE_NATIVE=OFF "-DCMAKE_EXE_LINKER_FLAGS=-Wl,--stack,67108864"
cmake --build ..\buildplain
```

**No quitar las dos opciones `NATIVE=OFF`.** Sin ellas, PrecPack se compila con `-march=native`; con GCC 16.2 en este equipo, ese binario se cae (`0xC0000005`) y falla `precpack_exactness_tests.exe` (comprobado el 24-12-2026).

- **Configuración:** es la del binario de las evaluaciones, `buildplain/precpack.exe`, con `-O3`, sin instrucciones nativas, sin IPO, sin Gurobi y con una pila de 64 MB. Su SHA-256 es `76c8bb55…a565c3`. Otro compilador da otra huella, aunque el algoritmo es el mismo.
- **Pruebas de PrecPack:** `buildplain/precpack_exactness_tests.exe` y `buildplain/precpack_interface_tests.exe` deben pasar.
- **Con Visual Studio (MSVC):** usar `-DCMAKE_EXE_LINKER_FLAGS=/STACK:8388608`. Con la pila por defecto de 1 MB, PrecPack se cae en algunos pares (`0xC00000FD`).

**Qué cambia el parche.** Solo agrega dos variables de entorno; sin ellas, PrecPack se comporta como el original:

- **`PRECPACK_PILOT_REPAIR_PIPE=1`**, el punto de reparación. Se activa en BPP-GP cuando, al terminar la inicialización, la UB es mayor que la LB y quedan más de 0,1 s. Entonces PrecPack:
  1. escribe en la salida estándar una línea `REPAIR <LB> <segundos restantes> <p_1> … <p_n>`, con la posición de cada ítem (numerada desde 1);
  2. espera en la entrada estándar `0` (sin reparación) o `<UB nueva> <p_1> … <p_n>`;
  3. valida la solución recibida (horizonte, capacidad y separaciones) y, si es correcta, la usa como incumbente antes de la búsqueda exacta.

  La espera cuenta en el reloj de PrecPack, así que el tiempo hasta el certificado incluye la reparación.
- **`PRECPACK_PILOT_EXTRA_INIT=1`**: suma 0,75 s a la inicialización. Es el brazo de control "inicialización ampliada".

### 2. Preparar Python

```powershell
py -3.11 -m venv .venv
.venv\Scripts\python -m pip install ortools==9.15.6755 scipy==1.17.1
```

Los scripts se corren con `python -I` (modo aislado) para que no los afecten variables de entorno ni paquetes del usuario. En las evaluaciones, OR-Tools estaba instalado con `pip install --target <TRABAJO>\pydeps`, y los scripts agregan esa carpeta al `sys.path`. Con un entorno virtual no hace falta.

### 3. Ajustar las rutas

Los scripts buscan PrecPack en una carpeta de trabajo fijada en la constante `TRABAJO` (valor original: `C:/Users/ignac/Documents/Codex/2026-12-11/ne/work`). Se espera esta estructura:

```
<TRABAJO>/
├── PrecPack/              # el repositorio clonado en el paso 1 (instancias en data/)
├── buildplain/            # el binario compilado (precpack.exe)
├── buildlb/               # el binario con el segundo parche, solo para ítems grandes (paso 6)
└── pydeps/                # opcional: OR-Tools instalado con --target
```

Hay dos formas de ajustarla:
- **Recomendada:** crear esa estructura y cambiar `TRABAJO` en los scripts que se vayan a usar. Para listarlos, desde la raíz de este repositorio:

  ```powershell
  Select-String -Path *\*.py, *\*\*.py -Pattern '^TRABAJO = '
  ```
- **Sin editar:** los scripts que lanzan PrecPack (`ejecutar_*.py`, `cribar_brecha.py`) aceptan `--repo <PrecPack>` y `--exe <precpack.exe>`.

Las instancias (Otto, `data/instances/otto`) y los grafos BPP-GP (`data/bpp-gp-graphs/separation-01` y `separation-03`) vienen con PrecPack. Un "par" es una instancia base con una de las dos familias de separaciones, 0–1 o 0–3.

### 4. Prueba rápida: el método en un par (~1 min)

Desde `Brecha 2-3/`, corre el primer par de la lista de diseño con los tres brazos (original, guiada de un paso e iterativa), a 75 s y en el núcleo 0:

```powershell
python -I ejecutar_brecha23.py --lista lista_diseno_brecha23.csv --work prueba --results prueba.csv --cores 0 --solo 1
python -I analizar_certificacion.py prueba.csv --ref baseline
```

**Resultado esperado** (comprobado el 21-12-2026): `instance_n=500_15 separation-03`, con el punto de reparación en LB 69 y UB 72.

| Brazo | Repara a | Certifica 69 en |
|---|---|---|
| Original (`baseline`) | — | ~25 s |
| Guiada de un paso (`guided`) | 71 | ~23 s |
| Iterativa (`iterativa`, el método actual) | 70, en 2 pasos | ~13 s |

Los tiempos varían algo con el equipo. Cada corrida deja en `prueba/<familia>/<instancia>/<brazo>/` un `telemetry.json` y la solución validada:
- `hook_lb` y `hook_ub`: las cotas en el punto de reparación;
- `repair_ub`: la UB que devolvió la reparación;
- `statuses`: el resultado de cada intento de CP-SAT;
- `status` y `solver_s`: el estado final y el tiempo.

**Dónde está el método:**
- `Brecha 2-3/reparacion_iterativa.py` (`run_iterative`): la reparación iterativa guiada;
- `Prueba Piloto/piloto_otto.py`: el vecindario guiado por precedencias (`candidate_deletions`, `neighborhood`) y el subproblema CP-SAT (`repair`);
- `Medicion/evaluar_75.py` (`solve`): el otro extremo del punto de reparación.

### 5. Repetir los experimentos

Cada carpeta tiene su `PROTOCOLO.md`, con las reglas, las semillas, los comandos y las huellas SHA-256 de las listas y los scripts. Para comprobar que un archivo es el congelado, usar `Get-FileHash -Algorithm SHA256 <archivo>` y compararlo con el protocolo o con `huellas.txt`. Los ejecutores se pueden reanudar: si se interrumpen, se vuelve a lanzar el mismo comando y se saltan las corridas que ya tienen `telemetry.json`.

- **Para repetir de verdad un experimento**, usar carpetas y archivos nuevos en `--work` y `--results`. Con los nombres de la tabla se reutilizan las corridas guardadas en el repositorio.
- **Huellas que no coinciden:** el `PROTOCOLO.md` de `Brecha 2-3/`, `Proximidad/`, `Robustez 300s/` y `Robustez 12GiB/` contiene hoy los resultados, agregados después de congelarlo, y git no guarda la versión congelada. El de `Diagnostico brecha 4+/` también cambió, pero su versión congelada está en el commit `d40002cd`. En las cinco carpetas, los demás archivos de `huellas.txt` coinciden (comprobado el 24-12-2026).

| Experimento | Carpeta | Comandos principales | Duración aproximada |
|---|---|---|---|
| Cribado de 3.150 pares (exp. 8) | `Cribado brecha 1/` | `python -I cribar_brecha.py --todos --work corridas_cribado --results cribado_completo.csv --cores 0 2 4 6`; después `python -I seleccionar_brecha1.py` | 30 min |
| Evaluación con brecha 1 (exp. 10) | `Cribado brecha 1/` | `python -I ..\Medicion\ejecutar_brazos.py --lista lista_evaluacion_brecha1.csv --work corridas_evaluacion --results resultados_evaluacion_brecha1.csv --cores 0 2 4 6`; después `python -I ..\Medicion\analizar_certificacion.py resultados_evaluacion_brecha1.csv --ref baseline` | 3–4 h |
| Evaluación con brecha 2–3 (exp. 14) | `Brecha 2-3/` | `python -I ejecutar_brecha23.py --lista lista_evaluacion_brecha23.csv --work corridas_evaluacion --results resultados_evaluacion_brecha23.csv --cores 0 2 4 6`; después `analizar_certificacion.py` | 1,5–2 h |
| Controles de la fase 2 (exp. 20) | `Respuesta revision/Fase 2/` | `python -I ejecutar_fase2.py --evaluacion brecha1 ...` y `--evaluacion brecha23 ...`; después `python -I analizar_fase2.py` | 4–5 h |
| Robustez a 300 s (exp. 18 y 21) | `Robustez 300s/`, `Robustez 12GiB/` | los de cada `PROTOCOLO.md` (3 procesos con 4 GiB, o 1 proceso con 12 GiB) | 3–4 h cada uno |
| Análisis por familia (A4) | `Familia 0-1/` | `python -I analizar_familia.py > informe_familia.md` (sin corridas) | 1 min |

**Para que las cifras coincidan:**
- **Núcleos:** usar núcleos físicos distintos (en un procesador con SMT, núcleos lógicos pares: `--cores 0 2 4 6`).
- **Carga del equipo:** no correr otros procesos pesados al mismo tiempo.
- **Variación esperable:** la inicialización de PrecPack depende del tiempo, así que en cerca del 3 % de los pares la brecha en el punto de reparación cambia en una posición entre corridas (exp. 7). Entre corridas idénticas, el tiempo varía con una mediana de 0,01 s y un máximo de 0,7 s.
- **Análisis por intención de tratar:** vale la brecha medida en el cribado.

### 6. Ítems grandes: cotas nuevas y expulsión (exp. 35, 38 y 40)

Usan otro binario de PrecPack, con un segundo parche que permite recibir también una cota inferior (`PRECPACK_PILOT_EXTERNAL_LB=1`), y cuatro programas propios en C++. Desde `<TRABAJO>\PrecPack`, después del paso 1:

```powershell
git apply <ruta a este repositorio>\parche\precpack_cota_externa.patch
cmake -S code -B ..\buildlb -G Ninja -DCMAKE_BUILD_TYPE=Release -DPRECPACK_GUROBI=OFF -DPRECPACK_ENABLE_IPO=OFF -DPRECPACK_HAS_MARCH_NATIVE=OFF -DPRECPACK_HAS_MTUNE_NATIVE=OFF "-DCMAKE_EXE_LINKER_FLAGS=-Wl,--stack,67108864"
cmake --build ..\buildlb
```

El `buildlb` de las evaluaciones se enlazó con la pila por defecto (2 MB); el resto de las opciones es igual. Los programas propios se compilan desde `Propuestas nuevas/`:

```powershell
foreach ($p in 'emparejamiento\haz', 'emparejamiento\ventanas', 'emparejamiento\expulsion', 'bmils\bmils') { g++ -O3 -march=native -std=c++20 -static -o "$p.exe" "$p.cpp" }
```

**Rutas.** Estos scripts no aceptan `--repo` ni `--exe`: hay que cambiar `W` en `Items grandes integrados/ejecutar.py` y `DATOS` en `Propuestas nuevas/sondas/comun.py`.

**Prueba rápida (~1 min)**, desde `Expulsion integrada/`, con un par y un límite de 45 s:

```powershell
Get-Content lista.csv | Select-String '^n,', '500_44,' | ForEach-Object Line | Set-Content -Encoding ascii prueba_lista.csv
python evaluar.py --lista prueba_lista.csv --work prueba --results prueba.csv --cores 0 --limite 45
```

**Resultado esperado** (comprobado el 24-12-2026 con todos los binarios recompilados), `instance_n=500_44 separation-01`:

| Brazo | Resultado |
|---|---|
| PrecPack solo (`original`) | 259..267 a los 45 s |
| Cotas y haz (`haz`) | certifica 259 en ~12 s |
| Cotas y expulsión (`expulsion`) | certifica 259 en ~6 s |

**Evaluaciones completas.** Con binarios recompilados no sirve `lanzar.sh`: exige las huellas de los ejecutables originales y reutiliza las corridas guardadas. En su lugar, con una carpeta nueva:

| Experimento | Carpeta | Comando | Duración máxima |
|---|---|---|---|
| 35 | `Items grandes integrados/` | `python ejecutar.py --lista lista.csv --work corridas_nuevas --results resultados_nuevos.csv --cores 0 2 4 6` | ~46 min |
| 38 | `Expulsion integrada/` | `python evaluar.py --lista lista.csv --work corridas_nuevas --results resultados_nuevos.csv --cores 0 2 4 6` | ~92 min |
| 40 | `Control BM-ILS/` | `python evaluar.py --lista "../Expulsion integrada/lista.csv" --work corridas_nuevas --results resultados_nuevos.csv --cores 0 2 4 6` | ~32 min |

Si `precpack.exe` falla con `0xC0000139`, está cargando las DLL de otro MinGW, por ejemplo las de Git Bash: poner la carpeta `mingw64\bin` de WinLibs primero en el `PATH`.

### Datos no incluidos

- **Instancias y grafos:** se descargan con PrecPack.
- **Preprint de PrecPack:** se cita y no se incluye (`Fuentes/` está en `.gitignore`).
- **Telemetría y soluciones:** las carpetas `corridas*` de cada experimento sí están en el repositorio, con la telemetría y las soluciones validadas de cada corrida.
