"""Captura la solución de PrecPack en el punto de reparación (sin reparar).

Lanza PrecPack con la misma configuración de los brazos (75 s, 24 GiB, punto de
reparación activado), lee la línea "REPAIR <lb> <restante> <posiciones>",
guarda LB e incumbente en <work>/<familia>/<instancia>/incumbente.json y detiene
el proceso. Es el mismo procedimiento del cribado (Cribado brecha 1/cribar_brecha.py),
que además guarda las posiciones.

Uso: python -I capturar_incumbentes.py --lista lista.csv --work incumbentes
"""
import argparse
import csv
import json
import os
import subprocess
import sys
import time
from pathlib import Path

AQUI = Path(__file__).resolve().parent
BPP = AQUI.parent
TRABAJO = Path("C:/Users/ignac/Documents/Codex/2026-12-11/ne/work")
for ruta in (BPP / "Medicion", BPP / "Prueba Piloto", TRABAJO / "pydeps"):
    if str(ruta) not in sys.path:
        sys.path.insert(0, str(ruta))
sys.stdout.reconfigure(encoding="utf-8")
WINLIBS = Path(os.environ.get("LOCALAPPDATA", "")) / (
    "Microsoft/WinGet/Packages/BrechtSanders.WinLibs.POSIX.UCRT_Microsoft.Winget.Source_"
    "8wekyb3d8bbwe/mingw64/bin")
if WINLIBS.is_dir():
    os.environ["PATH"] = str(WINLIBS) + os.pathsep + os.environ.get("PATH", "")
from evaluar_75 import paths  # noqa: E402
from piloto_otto import Instance  # noqa: E402

EXE = TRABAJO / "buildplain" / "precpack.exe"


def capturar(work, n, familia, nombre):
    destino = work / familia / nombre
    archivo = destino / "incumbente.json"
    if archivo.is_file():
        return json.loads(archivo.read_text())
    destino.mkdir(parents=True, exist_ok=True)
    items, grafo = paths(TRABAJO / "PrecPack", n, familia, nombre)
    env = os.environ.copy()
    env.pop("PRECPACK_PILOT_EXTRA_INIT", None)
    env["PRECPACK_PILOT_REPAIR_PIPE"] = "1"
    comando = [str(EXE), "--problem", "bpp-gp", "--instance", str(items), "--graph", str(grafo),
               "--output-dir", str(destino / "precpack"), "--time-limit", "75",
               "--memory-limit-mb", "24576"]
    fila = dict(n=n, family=familia, instance=nombre, lb=None, ub=None, hook_s=None, bins=None)
    inicio = time.monotonic()
    with (destino / "stderr.log").open("w") as stderr:
        proc = subprocess.Popen(comando, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                stderr=stderr, env=env, text=True)
        try:
            for linea in proc.stdout:
                if linea.startswith("REPAIR "):
                    _, lb, _, *pos = linea.split()
                    bins = list(map(int, pos))
                    fila.update(lb=int(lb), ub=max(bins), bins=bins,
                                hook_s=round(time.monotonic() - inicio, 3))
                    break
        finally:
            if proc.poll() is None:
                proc.kill()
            proc.wait()
    if fila["bins"] is not None:
        Instance.read(items, grafo).validate(fila["bins"], fila["ub"])
    archivo.write_text(json.dumps(fila))
    return fila


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lista", type=Path, required=True)
    ap.add_argument("--work", type=Path, required=True)
    a = ap.parse_args()
    filas = list(csv.DictReader(open(a.lista, encoding="utf-8")))
    for f in filas:
        r = capturar(a.work, int(f["n"]), f["family"], f["instance"])
        brecha = None if r["bins"] is None else r["ub"] - r["lb"]
        print(f["instance"], f["family"], "brecha", brecha, "en", r["hook_s"], "s", flush=True)


if __name__ == "__main__":
    main()
