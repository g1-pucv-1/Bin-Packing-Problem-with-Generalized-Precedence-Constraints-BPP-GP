# Estado del proyecto BPP-GP

**Fecha:** 24-12-2026 · **Fuentes:** [bitácora](Registro%20de%20experimentos%20BPP-GP.md) (experimentos 1 a 40 y análisis A4), informes de cada carpeta y sus CSV. Los certificados y las brechas medianas de las tablas se recalcularon hoy desde los CSV y coinciden (el exp. 32, solo en sus 78 pares corridos de nuevo); el resto de las cifras se cita de los informes.

**Decisiones (24-12):** el **artículo 1** es la reparación con brecha 1–3, para *INFORMS Journal on Computing*, con entrega en **febrero de 2027**. Los ítems grandes con expulsión (**artículo 2**) son un trabajo opcional: puede ir en paralelo o fusionarse con el 1, según convenga. El acceso a un equipo de 32 GB está por averiguar.

## 1. Lo hecho

**Artículo 1: reparación guiada con CP-SAT dentro de PrecPack.** Certificados a 75 s; todas las evaluaciones tienen protocolo prefijado.

| Evaluación (exp.) | Pares | Control | Método | Solo método – solo control |
|---|---:|---:|---:|---:|
| Brecha 1, frente al original (10) | 151 | 84 | 120 | 36–0 |
| Brecha 1, frente a reparación aleatoria (10) | 151 | 104 | 120 | 16–0 |
| Brecha 2–3, frente al original (14) | 97 | 57 | 75 | 18–0 |
| Brecha 2–3, frente a iterativa aleatoria (20) | 97 | 61 | 75 | 14–0 |
| Con regla de lista en ambos brazos (32) | 151 / 97 | 84 / 65 | 121 / 79 | 37–0 / 14–0 |
| Réplica con desfases nuevos, familia 0–3 (33) | 155 / 136 | 91 / 94 | 134 / 103 | 43–0 / 9–0 |

- **Robustez:** se mantiene con tres semillas de CP-SAT (exp. 24). A 300 s y 12 GiB, el original certifica 15 de los 54 pares decisivos (exp. 21).
- **Alcance:** el 12,3 % de los 3.150 pares tiene brecha 1–3; el efecto se concentra en la familia 0–3 (9,3 %).

**Artículo 2 (opcional): ítems grandes con brecha ≥ 4.** 96 pares nuevos, 75 s, 4 GiB, una semilla (exp. 38 y 40).

| | PrecPack | Cotas + haz | Cotas + BM-ILS | Cotas + expulsión |
|---|---:|---:|---:|---:|
| Certificados | 0 | 2 | 7 | **22** |
| Brecha mediana | 14 | 5 | 3 | **2** |

- Los certificados se comprobaron aparte. BM-ILS es una versión propia, válida como control solo en ítems grandes (exp. 39).
- **Novedad:** ningún componente es nuevo por separado; el aporte defendible es la adaptación al BPP-GP y su integración.

## 2. Lo que no funcionó

| Intento (exp.) | Resultado |
|---|---|
| Reparar fuera de PrecPack (1) | Quita tiempo a la búsqueda exacta: 19 retrocesos de UB en 26 instancias |
| Reparación con brecha 4–6 (16, 17) | 33 frente a 31 de 53 (p = 0,5); con 20 s tampoco alcanza nuevas LB |
| Más presupuesto con brecha 2–3 (15) | Con 20 s, 2 de los 22 pares pendientes |
| Familia 0–1 (10, 22) | 4–0, no significativo (p = 0,12); los vecindarios por capacidad suman a lo más 2 de 38 |
| Réplica con 250 ítems (25) | Ningún caso decisivo: los tres brazos certifican 60 de 63 |
| CP-SAT global con brecha ≥ 4 (29, 30) | Ganaba 26 a 9, pero una regla de lista clásica logra 27: el mérito no era de CP-SAT |
| Regla de lista y luego reparación (31) | 0 de 102 llegan a la LB |
| Precios del LP como guía (37) | Sin mejora clara frente a las ventanas |

## 3. Cómo reproducirlo

Requisitos y rutas: [README](README.md#reproducir). Probado hoy en este equipo, desde un clon limpio de PrecPack `e1c4291`.

1. **Compilar** con los pasos 1 a 3 del README. El 24-12 se corrigió la receta: le faltaban dos opciones (`-DPRECPACK_HAS_MARCH_NATIVE=OFF` y `-DPRECPACK_HAS_MTUNE_NATIVE=OFF`) y sin ellas el binario se cae (`0xC0000005`).

2. **Artículo 1, prueba de 1 min**, desde `Brecha 2-3/`. Hoy los tres brazos certificaron 69: iterativa en 13,4 s, original en 24,4 s y guiada de un paso en 23,8 s.

   ```powershell
   python -I ejecutar_brecha23.py --lista lista_diseno_brecha23.csv --work prueba --results prueba.csv --cores 0 --solo 1 --repo <PrecPack> --exe <precpack.exe>
   ```

3. **Artículo 2:** paso 6 del README (segundo parche, `scipy` y programas en C++). Hoy se repitió solo el par 500_44 (0–1), con todo recompilado y límite de 45 s: la expulsión certificó 259 en 5,7 s y PrecPack quedó en 259..267.

**Cuidado:**
- `lanzar.sh` reutiliza las corridas guardadas. Para repetirlas de verdad hay que usar otra carpeta en `--work`.
- También exige las huellas de los ejecutables originales, que no están en el repositorio: con binarios nuevos se detiene.
- El `PROTOCOLO.md` de `Brecha 2-3`, `Proximidad`, `Robustez 300s` y `Robustez 12GiB` ya no coincide con su huella, y git no guarda la versión congelada. Las listas y los scripts sí coinciden.

## 4. Plan hasta febrero de 2027

| # | Paso | Terminado cuando |
|---|---|---|
| 1 | **Validar la reproducción** con el README ya corregido, en otro equipo | Otra persona corre las dos pruebas solo con el README |
| 2 | **Cerrar el artículo 1** sobre el borrador _16: alcance en brecha 1–3, titular global y familia 0–3 como heterogeneidad exploratoria; ítems grandes como trabajo futuro, salvo que se fusionen (paso 5) | Hay un borrador completo para revisión |
| 3 | **Resolver los 24 GiB:** averiguar el equipo en enero. Si lo hay, 300 s en los 54 decisivos (~4,5 h); si no, declarar 12 GiB como limitación | El resultado o la limitación está en el texto |
| 4 | **Material suplementario y entrega:** tablas por instancia (~1 día), código y datos según pide la revista | Artículo 1 entregado en febrero |
| 5 | **Opcional: artículo 2 (ítems grandes).** Se puede desarrollar en paralelo o fusionar con el 1 en un solo artículo, según convenga. En ambos casos: lecturas pendientes, búsqueda en Scopus o Web of Science, más semillas y, si se puede, el código original de BM-ILS | Se decidió si va aparte o fusionado, y la novedad está revisada |
