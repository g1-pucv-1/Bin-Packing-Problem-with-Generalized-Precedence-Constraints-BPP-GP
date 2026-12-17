"""Selecciona las 120 instancias BPP-GP reservadas para la evaluación confirmatoria.

Reglas (fijadas antes de mirar cualquier resultado de estas instancias):
  * Universo: bases Otto de 500, 750 y 1.000 ítems de PrecPack (revisión e1c4291),
    numeradas 1..525 en cada tamaño.
  * Unidad de muestreo: la instancia base. Cada base elegida aporta sus dos pares,
    separation-01 y separation-03, de modo que ambas etiquetas quedan juntas.
  * Exclusión: toda base ya usada en el proyecto (pilotos a 5 s, acción 1 y las
    61 corridas de cribado de la acción 2).
  * Estratos: 20 bases por tamaño -> 20 pares por tamaño y familia -> 120 pares.
  * Azar: random.Random(SEMILLA + n).sample sobre las bases elegibles ordenadas por número.

Uso:
  python seleccionar_reservadas.py                       # genera los CSV
  python seleccionar_reservadas.py --repo work/PrecPack  # además verifica los archivos
"""

from pathlib import Path
import argparse
import csv
import hashlib
import random

SEMILLA = 20261214
TAMANOS = (500, 750, 1000)
FAMILIAS = ("separation-01", "separation-03")
BASES_POR_TAMANO = 20
TOTAL_BASES = 525
COMMIT = "e1c4291888d3e2b9c4dd42ad80e2727ce4aab3c5"

AQUI = Path(__file__).resolve().parent
PILOTO = AQUI.parent / "Prueba Piloto"


def leer(nombre):
    with (PILOTO / nombre).open(newline="", encoding="utf-8") as archivo:
        return list(csv.DictReader(archivo))


def numero(base):
    return int(base.rsplit("_", 1)[1])


def bases_usadas():
    """Devuelve {base: motivo} con todas las bases ya vistas en el proyecto."""
    usadas = {}
    for fila in leer("accion_2_seleccion_otto.csv"):
        usadas[fila["instance"]] = "cribado acción 2 (PrecPack a 75 s)"
    for fila in leer("accion_1_precpack_75s.csv"):
        usadas[fila["instance"]] = "piloto a 5 s y acción 1 (75 s)"
    for fila in leer("resultados_otto.csv"):
        usadas.setdefault(fila["instance"], "piloto externo a 5 s")
    return usadas


def rutas(n, familia, base):
    tamano = f"n_{n:04d}"
    return (f"data/instances/otto/{tamano}/{base}.txt",
            f"data/bpp-gp-graphs/{familia}/{tamano}/{base}.graph")


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--repo", type=Path,
                        help="Clon de PrecPack en la revisión fijada, para verificar archivos.")
    args = parser.parse_args()

    usadas = bases_usadas()
    filas, excluidas = [], []
    for n in TAMANOS:
        todas = [f"instance_n={n}_{k}" for k in range(1, TOTAL_BASES + 1)]
        elegibles = [b for b in todas if b not in usadas]
        excluidas += [{"n": n, "instance": b, "motivo": usadas[b]}
                      for b in todas if b in usadas]
        elegidas = random.Random(SEMILLA + n).sample(elegibles, BASES_POR_TAMANO)
        for orden, base in enumerate(sorted(elegidas, key=numero), 1):
            for familia in FAMILIAS:
                items, grafo = rutas(n, familia, base)
                filas.append({"id": f"R{len(filas) + 1:03d}", "n": n, "family": familia,
                              "instance": base, "base_number": numero(base),
                              "rank_in_size": orden, "items_file": items,
                              "graph_file": grafo})

    if args.repo:
        faltan = [r for r in filas for p in (r["items_file"], r["graph_file"])
                  if not (args.repo / p).is_file()]
        if faltan:
            raise SystemExit(f"Faltan {len(faltan)} archivos en {args.repo}")
        print("Archivos verificados en", args.repo)

    salida = AQUI / "instancias_reservadas.csv"
    with salida.open("w", newline="", encoding="utf-8") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=list(filas[0]))
        escritor.writeheader()
        escritor.writerows(filas)
    with (AQUI / "bases_excluidas.csv").open("w", newline="", encoding="utf-8") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=["n", "instance", "motivo"])
        escritor.writeheader()
        escritor.writerows(sorted(excluidas, key=lambda r: (r["n"], numero(r["instance"]))))

    huella = hashlib.sha256(salida.read_bytes()).hexdigest()
    print(f"{len(filas)} pares de {len(filas) // 2} bases; {len(excluidas)} bases excluidas")
    print(f"SHA-256 de instancias_reservadas.csv: {huella}")


if __name__ == "__main__":
    main()
