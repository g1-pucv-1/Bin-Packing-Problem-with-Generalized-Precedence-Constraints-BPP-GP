"""Selecciona 60 pares nuevos para el conjunto de diseño (punto 4).

  * 10 bases por tamaño (500, 750 y 1.000), cada una con sus dos familias.
  * Excluye las 60 bases reservadas y las 64 ya usadas en el proyecto.
  * Semilla 20261215 + n. Las primeras 4 bases sorteadas de cada tamaño (24 pares)
    llevan además una repetición del original para medir el ruido de tiempo.
"""

from pathlib import Path
import csv
import random

SEMILLA = 20261215
AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]


def bases(ruta):
    with ruta.open(newline="", encoding="utf-8") as archivo:
        return {r["instance"] for r in csv.DictReader(archivo)}


prohibidas = (bases(RAIZ / "Evaluacion reservada/instancias_reservadas.csv")
              | bases(RAIZ / "Evaluacion reservada/bases_excluidas.csv"))
assert len(prohibidas) == 124

filas = []
for n in (500, 750, 1000):
    elegibles = [f"instance_n={n}_{k}" for k in range(1, 526)
                 if f"instance_n={n}_{k}" not in prohibidas]
    elegidas = random.Random(SEMILLA + n).sample(elegibles, 10)
    for orden, base in enumerate(elegidas, 1):
        for familia in ("separation-01", "separation-03"):
            filas.append({"n": n, "family": familia, "instance": base,
                          "replica_original": int(orden <= 4)})

with (AQUI / "lista_diseno.csv").open("w", newline="", encoding="utf-8") as archivo:
    escritor = csv.DictWriter(archivo, fieldnames=list(filas[0]))
    escritor.writeheader()
    escritor.writerows(filas)
print(len(filas), "pares;", sum(r["replica_original"] for r in filas), "con repetición del original")
