# Gurobi en PrecPack: instalación, compilación y alcance real (17-12-2026)

## Instalación y compilación

- **Gurobi Optimizer 13.0.2** (build v13.0.2rc1, win64), la versión del artículo, con licencia académica válida hasta el 17-12-2027. `GUROBI_HOME=C:\gurobi1302\win64\win64`. Se verificó con `gurobi_cl` sobre `coins.lp`.
- **Compilador:** Visual Studio Community 2026 (MSVC 19.52), porque la biblioteca C++ de Gurobi para Windows (`gurobi_c++md2017.lib`) solo enlaza con MSVC.
- **Dos compilaciones del mismo código:** PrecPack e1c4291 con el parche de reparación, en Release, sin IPO y con 24 GiB, igual que `buildplain`.
  - `work/buildmsvc_grb`: con Gurobi; CMake encontró la versión 13.0.2.
  - `work/buildmsvc_plain`: sin Gurobi.
- **Pruebas del repositorio:** pasan en las dos (2/2, exactitud e interfaz).
- **Prueba de humo** (`humo_msvc/`): 2 pares, 20 s y 24 GiB con `buildplain`, `buildmsvc_plain` y `buildmsvc_grb`. La versión con Gurobi corrió con `PRECPACK_REQUIRE_GUROBI_RUNTIME=1`. El punto de reparación funciona y las cotas son las mismas en los tres binarios. 12 corridas sin fallas.
- **Pila de 8 MB:** con la pila por defecto de MSVC (1 MB), PrecPack se cae por desbordamiento de pila (`0xC00000FD`) en algunos pares, por ejemplo 500_2 y 500_97 de familia 0–3 y 0–1. El binario MinGW de las evaluaciones no tiene el problema. Las dos compilaciones MSVC se rehicieron con `-DCMAKE_EXE_LINKER_FLAGS=/STACK:8388608`, el mismo tamaño que la pila principal en macOS, la plataforma del artículo, y las pruebas siguen pasando.
- **Huellas:** en `huellas_gurobi.txt`, ya con los binarios recompilados.

## Hallazgo: con 500 a 1.000 ítems, PrecPack no usa Gurobi

- **Qué hace Gurobi en PrecPack:** solo el refuerzo de la cota en la raíz por generación de columnas (`solver.cpp`, después del punto de reparación).
- **Cuándo se ejecuta:** solo si la instancia que queda tras el preprocesamiento tiene a lo más `kMaximumPositionFreeRootItems = 100` ítems (`root_column_generation.hpp`). El preprint lo dice igual (sección 2.4): "invoked only when |I| ≤ 100".
- **Medición** (`tamano_busqueda.py`, con una copia del código que imprime ese tamaño; los binarios congelados no se tocaron): en los **248 pares** de las dos evaluaciones (151 + 97), la instancia tras el preprocesamiento conserva **todos sus ítems**, entre 500 y 1.000. **Ninguno** queda en 100 o menos.
- **Consecuencias:**
  - En esta población, PrecPack con Gurobi ejecuta el mismo algoritmo que sin Gurobi. El entorno de Gurobi ni siquiera se crea, porque se inicializa de forma diferida.
  - Las cifras de la tabla 5 del preprint para 250 a 1.000 ítems también se obtuvieron, en la práctica, sin el refuerzo con Gurobi.
  - Nuestras evaluaciones a 75 s ya están en la configuración de referencia en todo lo que afecta al algoritmo: 75 s, 24 GiB, un hilo y Gurobi inactivo por tamaño. Las diferencias que quedan son de hardware (Apple M4 Pro frente a Ryzen 9 6900HX) y de compilador (Clang frente a MinGW).

## Qué cambia en la acción 1

- **Repetir las evaluaciones a 75 s con Gurobi no aporta información** sobre el algoritmo. Basta con documentar el hallazgo, con el código y la medición. Opcionalmente, una comprobación corta (unos 20 pares, binario con y sin Gurobi) daría evidencia empírica directa.
- **Re-cribar la brecha tampoco es necesario:** el punto de reparación va antes del refuerzo, y el refuerzo no se ejecuta.
- **Sigue pendiente lo de la memoria:** repetir la prueba a 300 s con 24 GiB y sin sobresuscribir la memoria. Para eso no hace falta Gurobi, y la limitación de este equipo (15,3 GB) se mantiene.

## Comprobación empírica (17-12-2026)

`comparar_gurobi.py` (análisis en `analizar_comparar_gurobi.py`; resultados en `comparar_gurobi.csv` y `comparar_gurobi_corridas/`).

- **Pares:** 20, con una regla fija: 1 de cada 15 de la evaluación de brecha 1 y 1 de cada 10 de la de brecha 2–3.
- **Corridas:** brazo original a 75 s y 24 GiB, con el binario con Gurobi (`PRECPACK_REQUIRE_GUROBI_RUNTIME=1`) y sin él. 40 corridas, sin fallas.

**Resultados:**
- **Mismo estado y mismas cotas con y sin Gurobi en los 20 pares.** Los dos certifican los mismos 10.
- **Tiempo** (con Gurobi menos sin Gurobi) en los 10 certificados: mediana −0,05 s, entre −0,80 y +1,13 s, es decir, ruido.
- **Frente al binario MinGW de las evaluaciones:** los 10 certificados coinciden. En 19 de 20 pares las cotas finales son las mismas. En 1000_377, que nadie certifica, la cota superior final es 161 con MSVC y 158 con MinGW, porque las heurísticas iniciales dependen del tiempo y del compilador.

**Conclusión:** en esta población, Gurobi no cambia el resultado de PrecPack, como se esperaba por el código. Las evaluaciones a 75 s ya están en la configuración de referencia en lo que respecta al algoritmo.
