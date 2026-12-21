"""Criba fuera de PrecPack de los vecindarios por capacidad.

Para cada incumbente capturado con brecha 1 corre, con el mismo presupuesto y
1 worker de CP-SAT:
  iterativa  el método actual (run_iterative), como control;
  huecos, mixto, azar, bloque  las variantes de vecindario_capacidad.py.
Presupuestos: 0,75 s (el del método) y 5 s (secundario).
Mide si llega a la LB y en cuánto tiempo.

Uso: python -I probar_capacidad.py --work incumbentes --salida criba.csv --procesos 4
"""
import argparse
import csv
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

AQUI = Path(__file__).resolve().parent
BPP = AQUI.parent
TRABAJO = Path("C:/Users/ignac/Documents/Codex/2026-12-11/ne/work")
for ruta in (AQUI, BPP / "Medicion", BPP / "Prueba Piloto", BPP / "Brecha 2-3", TRABAJO / "pydeps"):
    if str(ruta) not in sys.path:
        sys.path.insert(0, str(ruta))
sys.stdout.reconfigure(encoding="utf-8")
from evaluar_75 import paths  # noqa: E402
from piloto_otto import Instance  # noqa: E402
from reparacion_iterativa import run_iterative  # noqa: E402
from vecindario_capacidad import run_capacidad  # noqa: E402

BRAZOS = ("iterativa", "huecos", "mixto", "azar", "bloque")
PRESUPUESTOS = (0.75, 5.0)
# Con --largo: solo bloque_largo e iterativa, con 5 y 20 s.
BRAZOS_LARGO = ("iterativa", "bloque_largo")
PRESUPUESTOS_LARGO = (5.0, 20.0)


def correr(caso):
    inst = Instance.read(*paths(TRABAJO / "PrecPack", caso["n"], caso["family"], caso["instance"]))
    bins, lb = caso["bins"], caso["lb"]
    inst.validate(bins, max(bins))
    semilla = 20261221 + int(caso["instance"].rsplit("_", 1)[1])
    filas = []
    for presupuesto in PRESUPUESTOS:
        for brazo in BRAZOS:
            if brazo == "iterativa":
                sol, cuentas, seg, pasos = run_iterative(inst, bins, lb, presupuesto)
            else:
                sol, cuentas, seg, pasos = run_capacidad(inst, bins, lb, presupuesto, brazo, semilla)
            inst.validate(sol, max(sol))
            filas.append(dict(n=caso["n"], family=caso["family"], instance=caso["instance"],
                              lb=lb, ub=max(bins), presupuesto=presupuesto, brazo=brazo,
                              llega_lb=max(sol) <= lb, segundos=round(seg, 3),
                              intentos=sum(cuentas.values()),
                              estados=json.dumps(dict(cuentas), sort_keys=True)))
    print(caso["instance"], caso["family"],
          {f"{r['brazo']}@{r['presupuesto']}": int(r["llega_lb"]) for r in filas}, flush=True)
    return filas


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", type=Path, required=True)
    ap.add_argument("--salida", type=Path, required=True)
    ap.add_argument("--procesos", type=int, default=4)
    ap.add_argument("--largo", action="store_true")
    a = ap.parse_args()
    global BRAZOS, PRESUPUESTOS
    if a.largo:
        BRAZOS, PRESUPUESTOS = BRAZOS_LARGO, PRESUPUESTOS_LARGO
    casos = []
    for f in sorted(a.work.rglob("incumbente.json")):
        c = json.loads(f.read_text())
        if c["bins"] is not None and c["ub"] - c["lb"] == 1:
            casos.append(c)
    print(f"{len(casos)} casos con brecha 1", flush=True)
    with ProcessPoolExecutor(a.procesos, initializer=_init, initargs=(BRAZOS, PRESUPUESTOS)) as ex:
        filas = [r for rs in ex.map(correr, casos) for r in rs]
    with open(a.salida, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(filas[0]))
        w.writeheader()
        w.writerows(filas)
    for p in PRESUPUESTOS:
        print(f"presupuesto {p} s:", {b: sum(r["llega_lb"] for r in filas if r["brazo"] == b and r["presupuesto"] == p)
                                      for b in BRAZOS}, f"de {len(casos)}", flush=True)


def _init(brazos, presupuestos):
    global BRAZOS, PRESUPUESTOS
    BRAZOS, PRESUPUESTOS = brazos, presupuestos


if __name__ == "__main__":
    main()
