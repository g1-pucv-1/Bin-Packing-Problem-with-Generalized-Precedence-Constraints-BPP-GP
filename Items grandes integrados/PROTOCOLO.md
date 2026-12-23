# Cota de emparejamiento y ventanas integradas en PrecPack (ítems grandes)

**Fecha:** 23-12-2026 · **Estado:** congelado antes de correr ningún par de la lista (experimento 35)

## Pregunta

En pares con ítems grandes, ¿PrecPack con la cota de emparejamiento y la búsqueda por ventanas termina con menos brecha que PrecPack solo, en el mismo tiempo total? ¿Aportan las ventanas algo más que el haz?

## Pares

48 pares (`lista.csv`): 8 por familia (0–1, 0–3) y tamaño (500, 750, 1.000), sorteados con semilla fija (`seleccionar.py`) entre los 978 disponibles de ítems grandes con brecha inicial de 4 o más.

- Las 48 bases son distintas entre sí, y se excluyen, en las dos familias, las 36 bases usadas para ajustar y comprobar el haz y las ventanas.
- La cota sí se calculó antes en todo el régimen (experimento 27). Las búsquedas no se han corrido en estos pares.

## Brazos (75 s, 1 núcleo por proceso, 4 procesos, límite de 4 GiB)

| Brazo | Al terminar la inicialización de PrecPack |
|---|---|
| `original` | Nada |
| `haz` | Cota de emparejamiento y haz solo, 8 s en total |
| `ventanas` (método) | Cota de emparejamiento, 0,5 s de haz y ventanas, 8 s en total |

- Los 8 s corren dentro del reloj de PrecPack. Después sigue su búsqueda exacta con la mejor LB y la mejor UB.
- Parámetros de las ventanas, sin cambios desde el experimento 34: hasta 100 posiciones, ancho 8, semilla 1. Única novedad: los dos brazos parten de la solución de PrecPack si es mejor que la del haz.
- Los tres brazos usan el mismo binario, compilado con las opciones de `buildplain` y con `parche/precpack_cota_externa.patch` sobre el parche anterior.
- Se bajó el límite de memoria de 24 a 4 GiB para proteger el equipo de 16 GB. En 22 pares parecidos el pico a 75 s fue de 2,4 GiB.
- Toda solución se revisa con `Instance.validate` y ninguna cota puede superar una solución de otro brazo.

## Análisis prefijado

**Medida principal:** brecha final (UB − LB de cada brazo). Ventanas frente a cada control con la prueba del signo bilateral y Holm sobre las dos comparaciones.

- **Supera a los dos controles:** p Holm < 0,05 a favor en las dos.
- **Supera a PrecPack, no al haz:** las ventanas no aportan sobre lo más simple.
- **No supera a ninguno**, o solo al haz.

**Descriptivo:** UB y LB por separado, pares cerrados, familia, tamaño e intervalo bootstrap de la diferencia media. Los pares sin los tres brazos se excluyen y se informan.

## Lo que ya se sabe

Fuera de PrecPack, las ventanas mejoraron la UB de PrecPack en 22 de 22 pares de comprobación. Se espera mejora de brecha y pocos cierres. Un resultado a favor no implica ventaja en certificados.

## Prueba de humo

6 pares de ajuste, 18 corridas con límite de 15 s, 0 fallas (`prueba_humo/`).

## Duración

144 corridas; como máximo ~46 min.

```bash
bash lanzar.sh
```

Reanudable con el mismo comando. Huellas en `huellas.txt`. En la lista de huellas están también los dos ejecutables, que no se suben al repositorio.
