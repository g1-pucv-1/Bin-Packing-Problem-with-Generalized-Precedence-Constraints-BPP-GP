"""Corre los cuatro brazos a 75 s sobre una lista de instancias (diseño o reservada).

Reutiliza solve() de evaluar_75.py, el mismo código de la acción 1. Cambios respecto
de su modo "pilot":
  * La lista de casos viene de un CSV con columnas n, family, instance
    (por ejemplo, Evaluacion reservada/instancias_reservadas.csv).
  * Admite ambas familias de separaciones.
  * Protege el conjunto reservado: si la lista coincide con la huella congelada,
    exige --confirmar-reservadas.

Cada corrida deja telemetry.json en --work; si se interrumpe, al relanzar se
reutilizan las corridas terminadas.

Ejemplo:
  python ejecutar_brazos.py --lista lista_diseno.csv --work corridas/diseno \
      --results resultados_diseno.csv --cores 0 2 4 6
"""

from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
import argparse
import csv
import hashlib
import multiprocessing as mp
import os
import random
import sys

AQUI = Path(__file__).resolve().parent
TRABAJO = Path("C:/Users/ignac/Documents/Codex/2026-12-11/ne/work")
for ruta in (AQUI, AQUI.parent / "Prueba Piloto", TRABAJO / "pydeps"):
    if ruta.is_dir() and str(ruta) not in sys.path:
        sys.path.insert(0, str(ruta))

# PrecPack se compiló con WinLibs: sus DLL (libstdc++, etc.) deben cargarse antes que
# otras de MinGW en el PATH, como las de Git Bash, que provocan el error 0xC0000139.
WINLIBS = Path(os.environ.get("LOCALAPPDATA", "")) / (
    "Microsoft/WinGet/Packages/BrechtSanders.WinLibs.POSIX.UCRT_Microsoft.Winget.Source_"
    "8wekyb3d8bbwe/mingw64/bin")
if WINLIBS.is_dir():
    os.environ["PATH"] = str(WINLIBS) + os.pathsep + os.environ.get("PATH", "")

from evaluar_75 import ARMS, SEED, init_worker, save, solve  # noqa: E402

HUELLA_RESERVADAS = "e0b3e92c837123e24f1e399c402d95b380845dd6ef61e06abf581e6f9efd2633"


def caso(args, n, familia, nombre, rango, replica=False):
    # "baseline_rep" no activa ninguna variable de entorno: es una segunda corrida
    # del original, en su propia carpeta, para medir el ruido de tiempo.
    brazos = list(ARMS) + (["baseline_rep"] if replica else [])
    random.Random(SEED + rango).shuffle(brazos)
    filas = []
    for brazo in brazos:
        fila = solve(args, n, familia, nombre, brazo, rango)
        filas.append(fila)
        print(f"{nombre} {familia} {brazo} {fila['lower']}..{fila['upper']} "
              f"{fila['status']} {fila['solver_s']:.2f}s", flush=True)
    return filas


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--lista", type=Path, required=True)
    parser.add_argument("--repo", type=Path, default=TRABAJO / "PrecPack")
    parser.add_argument("--exe", type=Path, default=TRABAJO / "buildplain" / "precpack.exe")
    parser.add_argument("--work", type=Path, required=True)
    parser.add_argument("--results", type=Path, required=True)
    parser.add_argument("--cores", type=int, nargs="+", required=True)
    parser.add_argument("--confirmar-reservadas", action="store_true")
    args = parser.parse_args()

    if hashlib.sha256(args.lista.read_bytes()).hexdigest() == HUELLA_RESERVADAS \
            and not args.confirmar_reservadas:
        raise SystemExit("La lista es el conjunto reservado. Use --confirmar-reservadas "
                         "solo para la evaluación final con el protocolo congelado.")

    with args.lista.open(newline="", encoding="utf-8") as archivo:
        filas_lista = list(csv.DictReader(archivo))
    casos = [(int(r["n"]), r["family"], r["instance"]) for r in filas_lista]
    replicas = [r.get("replica_original") == "1" for r in filas_lista]
    if len(set(casos)) != len(casos):
        raise SystemExit("La lista tiene casos repetidos")

    ctx = mp.get_context("spawn")
    cola = ctx.Queue()
    for nucleo in args.cores:
        cola.put(nucleo)
    filas = []
    with ProcessPoolExecutor(len(args.cores), mp_context=ctx,
                             initializer=init_worker, initargs=(cola,)) as pool:
        futuros = [pool.submit(caso, args, n, familia, nombre, rango, replica)
                   for rango, ((n, familia, nombre), replica)
                   in enumerate(zip(casos, replicas), 1)]
        fallas = 0
        for futuro in as_completed(futuros):
            try:
                filas.extend(futuro.result())
            except Exception as error:  # se reporta y se sigue; no se reemplaza el caso
                fallas += 1
                print(f"FALLA {error}", flush=True)
                continue
            save(sorted(filas, key=lambda r: (r["family"], r["n"], r["sample_rank"], r["arm"])),
                 args.results)
    print(f"{len(filas)} corridas guardadas en {args.results}; casos con falla: {fallas}")


if __name__ == "__main__":
    main()
