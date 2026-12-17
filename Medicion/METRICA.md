# Medición del tiempo hasta el certificado (punto 3)

**Fecha:** 14 de diciembre de 2026.

## Qué se mide

Para cada caso (instancia base + familia) y cada brazo se registra **T**, el tiempo hasta el primer certificado de optimalidad.

- **Hay certificado** cuando PrecPack termina con `status = OPTIMAL` (cota inferior = cota superior) dentro del límite de 75 s.
  - PrecPack se detiene apenas certifica, así que su tiempo `solver_s` es exactamente T.
- **No hay certificado** cuando la corrida llega al límite sin certificar. Entonces T queda **censurado**: solo se sabe que T > 75 s.
  - No se trata como si fuera 75 s exactos.
  - Tampoco se descarta la corrida.
- **El tiempo incluye la reparación.**
  - Mientras CP-SAT repara, PrecPack espera con su reloj corriendo.
  - En la acción 1, `solver_s` y el tiempo de reloj difieren en menos de 0,1 s.
  - Por eso la comparación entre brazos es justa: la reparación descuenta tiempo del mismo total de 75 s.

## Métricas que se reportan

| Métrica | Qué es | Para qué |
|---|---|---|
| **Certificadas a 5, 30 y 75 s** | Cuántos casos tienen T ≤ corte. | Es la lectura directa: cuántas instancias quedan resueltas en cada momento. |
| **RMST(75 s)**, métrica principal | Media de min(T, 75). Es el área sobre la curva de certificación. | Resume en un número "cuánto se tarda en certificar", usando bien los casos censurados. |
| Media geométrica desplazada (1 s) | Media geométrica de T + 1, menos 1. | Es la medida habitual en optimización: evita que unos pocos casos largos dominen el promedio. |
| **Comparación pareada** | Por caso: solo el brazo certifica, solo la referencia certifica, ambos o ninguno. Prueba del signo sobre los casos donde certifica solo uno. | Es el resultado decisivo: certificar donde el otro no. |
| Δ RMST con IC 95 % | Diferencia media de min(T, 75) contra la referencia, con intervalo bootstrap que remuestrea **instancias base**. | Las dos familias de una base no son independientes, por eso se remuestrean juntas. |
| Costo de la reparación | Cuántas veces se intentó, cuántas se aceptaron y su tiempo medio. | Muestra cuánto cuesta reparar cuando no sirve. |
| Curva de certificación | Fracción certificada en cada segundo, de 0 a 75 s, por brazo. | Sirve para el gráfico del artículo. |

**Nota sobre los cortes de 5 y 30 s.** Se leen dentro de corridas configuradas desde el inicio para 75 s. No equivalen a una corrida con límite de 5 s, porque PrecPack ajusta su inicialización al límite total: usa min(3 s, 10 % del límite).

## Validación con la acción 1

`analizar_certificacion.py` sobre `accion_1_precpack_75s.csv` reproduce las cifras ya publicadas en el resumen experimental. El detalle está en `informe_accion_1.md` y la curva en `curva_accion_1.csv`.

| Brazo | A 5 s | A 30 s | A 75 s | RMST(75 s) |
|---|---:|---:|---:|---:|
| Original | 4/12 | 5/12 | 6/12 | 44,16 s |
| Inicialización ampliada | 4/12 | 5/12 | 6/12 | 44,44 s |
| Aleatoria | 4/12 | 5/12 | 6/12 | 44,62 s |
| Guiada | 6/12 | 7/12 | 8/12 | 32,49 s |

### Hallazgos al instrumentar

1. **Doce casos no bastan para concluir nada.**
   - La guiada certifica 2 casos que el original no, y el original ninguno que la guiada no.
   - La prueba del signo da p = 0,50 y el intervalo de Δ RMST incluye el cero: [−29,7; +0,6] s.
   - Para p < 0,05 hacen falta al menos **6 casos decisivos** a favor y ninguno en contra.
   - En los 120 reservados, si se mantiene la tasa del piloto (2 de 12), cabe esperar unos 20 casos decisivos.
2. **Reparar tiene costo cuando no ayuda.**
   - En 750_427 y 1000_426, todos los brazos certifican, pero la guiada tarda +1,9 s y +2,6 s más que el original.
   - Eso es más que los 0,75 s de reparación. Puede ser ruido de medición o un efecto real sobre la búsqueda.
   - Para distinguirlo, conviene medir el ruido repitiendo el original en algunos casos.
3. **Corrida fuera de límite.**
   - La aleatoria en 750_23 terminó en 76,16 s.
   - El script la censura en 75 s y deja un aviso en el informe.

## Prueba de humo del ejecutor (14 de diciembre)

Se corrieron 2 casos del conjunto de diseño con los 4 brazos, en 2 núcleos. Los resultados están en `prueba_humo/`.

- `ejecutar_brazos.py` rechaza la lista reservada si no se usa `--confirmar-reservadas`.
- **500_215 en la familia 0–1**, la primera corrida de esa familia con el ejecutor nuevo: los 4 brazos certifican 108 en 0,17 s.
- **500_72 en la familia 0–3**: repite la acción 1. Los 4 brazos certifican 113, con estos tiempos:

  | Brazo | Prueba de humo | Acción 1 |
  |---|---:|---:|
  | Original | 3,67 s | 3,99 s |
  | Guiada | 3,09 s | 3,08 s |
  | Aleatoria | 3,03 s | 3,07 s |
  | Inicialización ampliada | 4,44 s | 4,67 s |

  El ruido entre repeticiones del mismo brazo es del orden de 0,2 a 0,3 s.
- **Requisito de entorno:** las DLL de WinLibs deben cargarse antes que las de Git Bash. Si no, PrecPack falla con el error 0xC0000139. `ejecutar_brazos.py` lo resuelve anteponiendo WinLibs al `PATH`.

## Binario y entorno

- **Binario:** `buildplain/precpack.exe`, en la carpeta de trabajo del 11 de diciembre (`Documents/Codex/2026-12-11/ne/work`).
  - Es PrecPack `e1c4291` con el parche de revisión, compilado en Release con `-O3`, sin `-march=native` y sin LTO.
  - Sus pruebas terminaron a las 13:07:06 y la acción 1 empezó a las 13:07:13.
  - Las carpetas `build` y `build75` usan `-march=native` y **no** deben usarse: el protocolo indica que esa compilación falló la prueba de exactitud.
- **OR-Tools 9.15.6755:** en `work/pydeps`.
- **Instancias:** clon de PrecPack en `work/PrecPack`.

## Archivos

| Archivo | Uso |
|---|---|
| `analizar_certificacion.py` | Calcula todas las métricas a partir de un CSV de resultados. Opciones: `--ref`, `--salida` y `--curva`. |
| `ejecutar_brazos.py` | Corre los 4 brazos a 75 s sobre una lista CSV (`n`, `family`, `instance`), en ambas familias. Rechaza la lista reservada salvo con `--confirmar-reservadas`. |
| `evaluar_75.py` | Copia sin cambios del script de la acción 1, del que `ejecutar_brazos.py` reutiliza la función `solve`. |
| `informe_accion_1.md`, `curva_accion_1.csv` | Salida de la validación. |
