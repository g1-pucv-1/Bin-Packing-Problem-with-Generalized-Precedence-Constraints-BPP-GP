"""¿Lleva más tiempo la UB hasta la LB? Pares de diseño con brecha 4-6 (fuera de PrecPack).

Para cada par del diseño con punto de reparación, se parte de la última solución
reparada por el brazo iterativo (repair.json) o, si no aceptó ningún paso, de su
asignación final. Se continúa con run_iterative hacia la LB del punto de
reparación con presupuestos de 0,75 s (control), 5 s y 20 s. Se registra la UB
alcanzada y el tiempo; para 20 s, también el tiempo en que se llegó a la LB.

Uso: python -I verificar_mas_tiempo46.py [--procesos 4]
"""
import argparse, csv, json, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

AQUI = Path(__file__).resolve().parent
BPP = AQUI.parent
TRABAJO = Path("C:/Users/ignac/Documents/Codex/2026-12-11/ne/work")
for ruta in (AQUI, BPP / "Brecha 2-3", BPP / "Medicion", BPP / "Prueba Piloto", TRABAJO / "pydeps"):
    if str(ruta) not in sys.path:
        sys.path.insert(0, str(ruta))
sys.stdout.reconfigure(encoding="utf-8")
from evaluar_75 import paths  # noqa: E402
from piloto_otto import Instance, read_solution  # noqa: E402
from reparacion_iterativa import run_iterative  # noqa: E402

PRESUPUESTOS = (0.75, 5, 20)


def correr(r):
    n = int(r["n"])
    items, graph = paths(TRABAJO / "PrecPack", n, r["family"], r["instance"])
    inst = Instance.read(items, graph)
    destino = AQUI / "corridas_diseno" / r["family"] / r["instance"] / "iterativa"
    if int(r["pasos"]) > 0:
        inicio = json.loads((destino / "repair.json").read_text())
    else:
        inicio = read_solution(Path(r["assignment"]), n)
    lb = int(r["hook_lb"])
    inst.validate(inicio, max(inicio))
    fila = dict(instance=r["instance"], family=r["family"], n=n, hook_ub=int(r["hook_ub"]), lb=lb,
                pasos_75=int(r["pasos"]), ub_inicio=max(inicio),
                certifica_75=r["status"] == "OPTIMAL", opt_75=r["upper"] if r["status"] == "OPTIMAL" else "")
    for p in PRESUPUESTOS:
        sol, cuenta, s, pasos = run_iterative(inst, inicio, lb, p)
        inst.validate(sol, max(sol))
        fila[f"ub_{p:g}s"] = max(sol)
        fila[f"seg_{p:g}s"] = round(s, 2)
    print(fila, flush=True)
    return fila


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--procesos", type=int, default=4)
    a = ap.parse_args()
    casos = [r for r in csv.DictReader(open(AQUI / "resultados_diseno_brecha46.csv", encoding="utf-8"))
             if r["arm"] == "iterativa" and r["hook_ub"]]
    with ProcessPoolExecutor(a.procesos) as ex:
        filas = list(ex.map(correr, casos))
    with open(AQUI / "verificar_mas_tiempo46.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(filas[0])); w.writeheader(); w.writerows(filas)
    for p in PRESUPUESTOS:
        k = f"ub_{p:g}s"
        print(f"{p:g} s: mejora {sum(f[k] < f['ub_inicio'] for f in filas)}, llega a LB"
              f" {sum(f[k] == f['lb'] for f in filas)} de {len(filas)}", flush=True)


if __name__ == "__main__":
    main()
