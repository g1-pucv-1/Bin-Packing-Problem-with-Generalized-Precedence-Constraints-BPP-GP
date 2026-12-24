# BM-ILS como control de la expulsión (ítems grandes)

**Fecha:** 23-12-2026 · **Estado:** congelado, sin lanzar (experimento 40)

## Pregunta

Con las mismas cotas, el mismo punto de PrecPack y el mismo tiempo, ¿la búsqueda por expulsión certifica más o deja menos brecha que BM-ILS, la heurística publicada para el BPP-GP?

## Diseño

- **Pares:** los 96 del experimento 38 (`../Expulsion integrada/lista.csv`). Tienen brecha inicial ≥ 4, 16 por familia y tamaño.
- **Brazo nuevo `bmils`:** idéntico a `expulsion`, salvo la búsqueda. Mismo binario, 75 s, hasta 30 s de búsqueda, hasta 10 s de cota por masa dual, semilla 1, 1 núcleo por proceso, 4 procesos y 4 GiB. Parte de la solución de PrecPack si es mejor que la suya.
- **Brazos ya corridos:** `original`, `haz` y `expulsion` se toman del experimento 38, sin repetirlos.
- **Implementación:** la nuestra (`../Propuestas nuevas/bmils/LEEME.md`), que en ítems grandes reproduce las brechas publicadas. No se ajustó nada en estos pares.

## Análisis prefijado

Expulsión frente a BM-ILS en certificados a 75 s y en brecha final. Prueba del signo bilateral, con Holm sobre las dos. Para cada medida: gana la expulsión, gana BM-ILS (p Holm < 0,05) o no concluyente. Los intervalos bootstrap, los grupos y BM-ILS frente a PrecPack y haz son descriptivos.

**Consecuencia:**

- **Gana la expulsión en alguna medida y no pierde en la otra:** se mantiene como búsqueda del método.
- **No concluyente en las dos:** la ganancia se atribuye a las cotas más una buena búsqueda, no a la expulsión en particular.
- **Gana BM-ILS en alguna:** se revisa la elección de búsqueda antes de seguir.

## Límites

- El resultado de la expulsión en estos pares ya se conoce (22 cierres, brecha mediana 2); el de BM-ILS no.
- El brazo nuevo se corre en otro momento, con el mismo equipo y configuración. La carga del equipo podría diferir algo.
- Una sola semilla.
- La expulsión se ajustó en pares de este tipo y con estos topes; BM-ILS usa los parámetros de su artículo.

## Prueba de humo

4 pares de ajuste de la expulsión, 45 s, 0 fallas. BM-ILS cierra 1 y la expulsión 2; las brechas son 0, 1, 10 y 14 frente a 0, 0, 9 y 10.

## Duración

96 corridas; como máximo ~32 min.

```bash
bash lanzar.sh
```

Reanudable con el mismo comando. Huellas en `huellas.txt`.
