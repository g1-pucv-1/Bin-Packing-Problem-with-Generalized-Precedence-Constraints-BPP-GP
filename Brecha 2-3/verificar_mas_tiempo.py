"""¿Avanza la reparación iterativa con más tiempo? (fuera de PrecPack, sin corridas nuevas de PrecPack)

Casos: los pares de la evaluación con brecha 2-3 que la iterativa no certificó.
  * con avance: se parte de la última solución reparada (repair.json);
  * sin avance: se parte de la asignación final del brazo iterativo.
Se continúa con run_iterative hasta la LB del punto de reparación, con
presupuestos de 0,75 s (control) y --presupuestos (por defecto 5 y 20 s).

Uso: python -I verificar_mas_tiempo.py
"""
import argparse, csv, json, sys, time
from pathlib import Path

AQUI = Path(__file__).resolve().parent
BPP = AQUI.parent
TRABAJO = Path("C:/Users/ignac/Documents/Codex/2026-12-11/ne/work")
for ruta in (AQUI, BPP / "Medicion", BPP / "Prueba Piloto", TRABAJO / "pydeps"):
    if str(ruta) not in sys.path:
        sys.path.insert(0, str(ruta))
sys.stdout.reconfigure(encoding="utf-8")
from evaluar_75 import paths  # noqa: E402
from piloto_otto import Instance, read_solution  # noqa: E402
from reparacion_iterativa import run_iterative  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--presupuestos", type=float, nargs="+", default=[0.75, 5, 20])
a = ap.parse_args()
filas = []
for r in csv.DictReader(open(AQUI / "resultados_evaluacion_brecha23.csv", encoding="utf-8")):
    if r["arm"] != "iterativa" or r["status"] == "OPTIMAL":
        continue
    n = int(r["n"])
    items, graph = paths(TRABAJO / "PrecPack", n, r["family"], r["instance"])
    inst = Instance.read(items, graph)
    destino = AQUI / "corridas_evaluacion" / r["family"] / r["instance"] / "iterativa"
    if int(r["pasos"]) > 0:
        inicio = json.loads((destino / "repair.json").read_text())
        grupo = "con avance"
    else:
        inicio = read_solution(Path(r["assignment"]), n)
        grupo = "sin avance"
    lb = int(r["hook_lb"])
    inst.validate(inicio, max(inicio))
    fila = dict(instance=r["instance"], n=n, grupo=grupo, hook_ub=int(r["hook_ub"]), lb=lb,
                ub_inicio=max(inicio), final_75=f"{r['lower']}..{r['upper']}")
    for p in a.presupuestos:
        sol, cuenta, s, pasos = run_iterative(inst, inicio, lb, p)
        inst.validate(sol, max(sol))
        fila[f"ub_{p:g}s"] = max(sol)
        fila[f"seg_{p:g}s"] = round(s, 2)
    print(fila, flush=True)
    filas.append(fila)
with open(AQUI / "verificar_mas_tiempo.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(filas[0])); w.writeheader(); w.writerows(filas)
for g in ("con avance", "sin avance"):
    fs = [f for f in filas if f["grupo"] == g]
    msg = [f"{g}: {len(fs)} pares"]
    for p in a.presupuestos:
        msg.append(f"{p:g} s -> mejora {sum(f[f'ub_{p:g}s'] < f['ub_inicio'] for f in fs)}, "
                   f"llega a LB {sum(f[f'ub_{p:g}s'] == f['lb'] for f in fs)}")
    print(" | ".join(msg))
