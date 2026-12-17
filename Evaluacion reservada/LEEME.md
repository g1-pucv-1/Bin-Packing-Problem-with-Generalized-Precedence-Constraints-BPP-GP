# Instancias reservadas para la evaluación confirmatoria

**Fecha de selección:** 14 de diciembre de 2026, antes de correr ninguna de estas instancias.
**Huella SHA-256 de `instancias_reservadas.csv`:** `e0b3e92c837123e24f1e399c402d95b380845dd6ef61e06abf581e6f9efd2633`

## Para qué sirve

Las decisiones del método (regla de activación, presupuesto de CP-SAT y tamaño del vecindario) se ajustan mirando resultados. Si después se evalúa con las mismas instancias, el método parece mejor de lo que es: queda **sobreajustado**. Para evitarlo se aparta ahora un conjunto de instancias que **nadie corre ni mira hasta la evaluación final** de las semanas 4 y 5. Las 120 instancias de este archivo son ese conjunto.

## Reglas de selección

| Regla | Qué se hizo | Por qué |
|---|---|---|
| Universo | Bases Otto de 500, 750 y 1.000 ítems de PrecPack, revisión `e1c4291`. Hay 525 por tamaño. | Son los tamaños de la pregunta de investigación y la misma versión del código usada en los pilotos. |
| Unidad de muestreo | La **instancia base**. Cada base elegida entra con sus dos grafos: `separation-01` y `separation-03`. | Las dos familias comparten pesos y estructura del grafo. Si una base quedara en diseño con una familia y en evaluación con la otra, se filtraría información. |
| Exclusión | Se excluyen las **64 bases** ya usadas en el proyecto. Ver `bases_excluidas.csv`. | Sus resultados ya se vieron, así que no sirven para evaluar de forma independiente. |
| Estratos | **20 bases por tamaño**, es decir 20 pares por cada combinación de tamaño y familia. | Permite reportar resultados por tamaño y por familia con muestras iguales. |
| Azar | `random.Random(20261214 + n).sample(...)` sobre las bases elegibles, ordenadas por número. | Es reproducible: cualquiera obtiene la misma lista con el script. |

**Resultado:** 60 bases × 2 familias = **120 pares**.

| Tamaño | Bases totales | Excluidas | Elegibles | Elegidas | Pares |
|---|---:|---:|---:|---:|---:|
| 500 | 525 | 10 | 515 | 20 | 40 |
| 750 | 525 | 32 | 493 | 20 | 40 |
| 1.000 | 525 | 22 | 503 | 20 | 40 |
| **Total** | 1.575 | **64** | 1.511 | **60** | **120** |

Detalle de las bases excluidas:

- **30 bases del piloto externo a 5 s**, 10 por tamaño. De ellas, 12 también se usaron en la acción 1, a 75 s.
- **34 bases cribadas en la acción 2**, con PrecPack a 75 s: 22 de 750 ítems y 12 de 1.000.
  - Se excluyen las 34, no solo las 19 que quedaron en la muestra de casos abiertos, porque de todas ya se conoce el resultado a 75 s.

## Qué se puede y qué no se puede hacer

- **Conjunto de diseño:** todas las bases que no están en `instancias_reservadas.csv`, incluidas las de los pilotos. Ahí se ajusta la regla de activación (punto 4) y se hacen las ablaciones (punto 5).
- **Conjunto reservado:** no se corre, no se criba y no se inspecciona hasta que el protocolo final quede congelado. Se corre una sola vez, con los cuatro brazos y 75 s.
- **Sin reemplazos:** si un par falla, por ejemplo por un error o por memoria, se reporta como falla. No se cambia por otro par.
- **Sin cambios:** cualquier cambio a esta lista se registra con su motivo y con la nueva huella SHA-256.

## Archivos

| Archivo | Contenido |
|---|---|
| `instancias_reservadas.csv` | 120 filas: `id` (R001–R120), `n`, `family`, `instance`, `base_number`, `rank_in_size` y las rutas relativas al repositorio de PrecPack de los ítems y del grafo. |
| `bases_excluidas.csv` | Las 64 bases excluidas y el motivo de cada una. |
| `seleccionar_reservadas.py` | Script que aplica las reglas. Lee las exclusiones de los CSV de `../Prueba Piloto`. |

## Cómo reproducir y verificar

```powershell
python seleccionar_reservadas.py
```

Debe imprimir la misma huella SHA-256 indicada arriba.

Con un clon de PrecPack en la revisión `e1c4291` también se verifica que existan los 240 archivos:

```powershell
python seleccionar_reservadas.py --repo ruta\a\PrecPack
```

Ya se comprobó contra el listado del repositorio en GitHub en esa revisión, el 14 de diciembre de 2026:

- los 120 pares tienen su archivo de ítems y su grafo;
- ninguna base elegida está entre las excluidas;
- cada estrato tiene exactamente 20 pares;
- las 60 bases aparecen con ambas familias.
