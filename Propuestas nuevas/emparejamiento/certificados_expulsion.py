"""Cierres con expulsion: cota de emparejamiento recalculada desde los datos y solucion revisada con Instance.validate. Uso: certificados_expulsion.py seg semillas [48]
Sin '48': pares de ajuste y comprobacion que cierran. Con '48': los pares del experimento 35 (deja expulsion_48.csv)."""
import sys, csv, subprocess, json
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
sys.path[:0] = [".", "../sondas", "../../Prueba Piloto", "C:/Users/ignac/Documents/Codex/2026-12-11/ne/work/pydeps"]
from comun import DATOS, leer_instancia, leer_grafo
from cota_l2_fn import L2
from cota_emp import Cota
from piloto_otto import Instance
import numpy as np
def uno(a):
    x, fam, sem = a; n = int(x.split("_")[0]); x = "instance_n=" + x; g = "separation-" + fam; C, w = leer_instancia(n, x); arcs = leer_grafo(g, n, x); lb = max(L2(w, C), Cota(w, C, arcs).M(np.arange(n)))
    e = f"{n} {C} {len(arcs)}\n{' '.join(map(str, w))}\n" + "\n".join("%d %d %d" % z for z in arcs) + f"\n{lb} {sys.argv[1]} {sem} 4 0.5 100 8 1\n0.5 10 0 0\n{' '.join(['0'] * n)}\n"
    o = subprocess.run(["./expulsion.exe"], input=e, capture_output=True, text=True).stdout.split("\n"); pos = list(map(int, o[1].split())); H = max(pos)
    Instance.read(Path(f"{DATOS}/instances/otto/n_{n:04d}/{x}.txt"), Path(f"{DATOS}/bpp-gp-graphs/{g}/n_{n:04d}/{x}.graph")).validate(pos, H)
    if H == lb: json.dump(pos, open(f"soluciones/certificado_{x[11:]}_{fam}.json", "w"))
    return x[11:], fam, sem, lb, H, float(o[0].split()[1])
if __name__ == "__main__":
    if "48" in sys.argv[3:]:
        A = {(r["instance"][11:], r["family"][-2:]): r for r in csv.DictReader(open("../../Items grandes integrados/resultados.csv")) if r["arm"] == "ventanas"}; T = [(*k, 1) for k in A]
    else: T = [(x, f, s) for x, f in (("500_347", "01"), ("500_347", "03"), ("750_196", "01"), ("750_196", "03"), ("1000_120", "03"), ("500_50", "01"), ("750_178", "03"), ("750_326", "01")) for s in map(int, sys.argv[2].split(","))]
    with ProcessPoolExecutor(8) as e: R = list(e.map(uno, T))
    if "48" in sys.argv[3:]:
        w = csv.writer(open("expulsion_48.csv", "w", newline="")); w.writerow(["inst", "fam", "semilla", "lb_emp", "expulsion", "seg", "ventanas_integrada"]); w.writerows([*r, A[r[0], r[1]]["upper"]] for r in R)
        d = [r[4] - int(A[r[0], r[1]]["upper"]) for r in R]; b = sorted(r[4] - max(r[3], int(A[r[0], r[1]]["lower"])) for r in R); print("expulsion 8 s frente a ventanas integradas <,=,>:", sum(x < 0 for x in d), sum(x == 0 for x in d), sum(x > 0 for x in d), "| brecha mediana", (b[23] + b[24]) / 2, b, "| cierres", [r[:2] + (r[4],) for r in R if r[3] == r[4]])
    else: [print(*r, "CERRADO" if r[3] == r[4] else "abierto") for r in R]
