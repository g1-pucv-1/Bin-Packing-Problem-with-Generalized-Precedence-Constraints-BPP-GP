"""Cribado de la brecha UB - LB al terminar la inicialización de PrecPack.

Para cada par lanza PrecPack con la configuración de los brazos (75 s) y el punto
de reparación activado. Al recibir la línea "REPAIR <lb> <restante> <posiciones>"
registra LB y UB y detiene el proceso, sin reparar ni correr la búsqueda exacta.
Si PrecPack termina sin esa línea, la inicialización ya certificó (brecha 0).

Guarda un JSON por par en --work (se reutiliza si se relanza) y un CSV al final.

Uso:
  python cribar_brecha.py --lista pares.csv --work corridas --results cribado.csv --cores 0 2 4 6
  python cribar_brecha.py --todos ...      # los 3.150 pares de 500, 750 y 1.000 ítems
"""

from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
import argparse
import csv
import json
import multiprocessing as mp
import os
import subprocess
import sys
import time

AQUI = Path(__file__).resolve().parent
MEDICION = AQUI.parent / "Medicion"
TRABAJO = Path("C:/Users/ignac/Documents/Codex/2026-12-11/ne/work")
for ruta in (MEDICION, AQUI.parent / "Prueba Piloto", TRABAJO / "pydeps"):
    if ruta.is_dir() and str(ruta) not in sys.path:
        sys.path.insert(0, str(ruta))

WINLIBS = Path(os.environ.get("LOCALAPPDATA", "")) / (
    "Microsoft/WinGet/Packages/BrechtSanders.WinLibs.POSIX.UCRT_Microsoft.Winget.Source_"
    "8wekyb3d8bbwe/mingw64/bin")
if WINLIBS.is_dir():
    os.environ["PATH"] = str(WINLIBS) + os.pathsep + os.environ.get("PATH", "")

from evaluar_75 import init_worker, paths  # noqa: E402

CAMPOS = ["n", "family", "instance", "lb_init", "ub_init", "gap_init", "hook_s", "final_status"]


def cribar(args, n, familia, nombre):
    destino = args.work / familia / nombre
    archivo = destino / "cribado.json"
    if archivo.is_file():
        return json.loads(archivo.read_text())
    destino.mkdir(parents=True, exist_ok=True)
    items, grafo = paths(args.repo, n, familia, nombre)
    env = os.environ.copy()
    env.pop("PRECPACK_PILOT_EXTRA_INIT", None)
    env["PRECPACK_PILOT_REPAIR_PIPE"] = "1"
    comando = [str(args.exe.resolve()), "--problem", "bpp-gp", "--instance", str(items),
               "--graph", str(grafo), "--output-dir", str(destino), "--time-limit", "75",
               "--memory-limit-mb", "24576"]
    fila = {"n": n, "family": familia, "instance": nombre, "lb_init": None,
            "ub_init": None, "gap_init": None, "hook_s": None, "final_status": None}
    inicio = time.monotonic()
    with (destino / "stderr.log").open("w") as stderr:
        proc = subprocess.Popen(comando, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                stderr=stderr, env=env, text=True)
        try:
            for linea in proc.stdout:
                if linea.startswith("REPAIR "):
                    _, lb, _, *pos = linea.split()
                    ub = max(map(int, pos))
                    fila.update(lb_init=int(lb), ub_init=ub, gap_init=ub - int(lb),
                                hook_s=round(time.monotonic() - inicio, 3))
                    break
        finally:
            if proc.poll() is None:
                proc.kill()
            proc.wait()
    if fila["gap_init"] is None:
        # Sin punto de reparación: la inicialización certificó o algo falló.
        resultados = destino / "BPP-GP_Results.csv"
        if not resultados.is_file():
            raise RuntimeError(f"{nombre} {familia}: terminó sin resultados (código {proc.returncode})")
        with resultados.open(newline="") as f:
            r, = list(csv.DictReader(f))
        lb, ub = int(r["lower_bound"]), int(r["upper_bound"])
        fila.update(lb_init=lb, ub_init=ub, gap_init=ub - lb, final_status=r["status"],
                    hook_s=round(time.monotonic() - inicio, 3))
    archivo.write_text(json.dumps(fila))
    return fila


def guardar(filas, ruta):
    temporal = ruta.with_suffix(".tmp")
    with temporal.open("w", newline="", encoding="utf-8") as f:
        escritor = csv.DictWriter(f, fieldnames=CAMPOS)
        escritor.writeheader()
        escritor.writerows(sorted(filas, key=lambda r: (r["n"], r["family"],
                                                        int(r["instance"].rsplit("_", 1)[1]))))
    temporal.replace(ruta)


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    grupo = parser.add_mutually_exclusive_group(required=True)
    grupo.add_argument("--lista", type=Path, help="CSV con columnas n, family, instance")
    grupo.add_argument("--todos", action="store_true")
    parser.add_argument("--repo", type=Path, default=TRABAJO / "PrecPack")
    parser.add_argument("--exe", type=Path, default=TRABAJO / "buildplain" / "precpack.exe")
    parser.add_argument("--work", type=Path, required=True)
    parser.add_argument("--results", type=Path, required=True)
    parser.add_argument("--cores", type=int, nargs="+", required=True)
    args = parser.parse_args()

    if args.todos:
        pares = [(n, f, f"instance_n={n}_{k}") for n in (500, 750, 1000) for k in range(1, 526)
                 for f in ("separation-01", "separation-03")]
    else:
        with args.lista.open(newline="", encoding="utf-8") as f:
            pares = [(int(r["n"]), r["family"], r["instance"]) for r in csv.DictReader(f)]

    ctx = mp.get_context("spawn")
    cola = ctx.Queue()
    for nucleo in args.cores:
        cola.put(nucleo)
    filas, fallas = [], 0
    with ProcessPoolExecutor(len(args.cores), mp_context=ctx,
                             initializer=init_worker, initargs=(cola,)) as pool:
        futuros = [pool.submit(cribar, args, *p) for p in pares]
        for i, futuro in enumerate(as_completed(futuros), 1):
            try:
                filas.append(futuro.result())
            except Exception as error:
                fallas += 1
                print(f"FALLA {error}", flush=True)
            if i % 50 == 0 or i == len(futuros):
                guardar(filas, args.results)
                print(f"{i}/{len(futuros)} pares; brecha 1: "
                      f"{sum(r['gap_init'] == 1 for r in filas)}", flush=True)
    print(f"{len(filas)} pares cribados; fallas: {fallas}")


if __name__ == "__main__":
    main()
