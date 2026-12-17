"""Análisis de comparar_gurobi.csv: ¿mismo estado y mismas cotas con y sin Gurobi?"""
import csv, statistics as st, sys
from collections import defaultdict
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
F = Path(__file__).resolve().parent / "comparar_gurobi.csv"
d = defaultdict(dict)
for r in csv.DictReader(open(F, encoding="utf-8")):
    d[(r["conjunto"], r["instance"], r["family"])][r["binario"]] = r
iguales = difs = 0
dt = []
print("| Par | Con Gurobi | Sin Gurobi | MinGW (evaluación) |\n|---|---|---|---|")
for k, v in d.items():
    g, s = v["gurobi"], v["sin_gurobi"]
    ok = (g["status"], g["lower"], g["upper"]) == (s["status"], s["lower"], s["upper"])
    iguales += ok; difs += not ok
    if g["status"] == s["status"] == "OPTIMAL":
        dt.append(float(g["solver_s"]) - float(s["solver_s"]))
    f = lambda r, a="status", b="lower", c="upper", t="solver_s": f"{r[a]} {r[b]}–{r[c]} ({float(r[t]):.1f} s)"
    print(f"| {k[1]} {k[2][-2:]} | {f(g)} | {f(s)} | {f(s, 'mingw_status', 'mingw_lower', 'mingw_upper', 'mingw_s')} |")
print(f"\nMismo estado y cotas con y sin Gurobi: {iguales} de {iguales + difs} pares.")
if dt:
    print(f"Diferencia de tiempo (con − sin Gurobi) en {len(dt)} pares certificados por ambos: mediana {st.median(dt):+.2f} s, "
          f"mín {min(dt):+.2f}, máx {max(dt):+.2f}.")
cert = lambda b: sum(v[b]["status"] == "OPTIMAL" for v in d.values())
print(f"Certificados: con Gurobi {cert('gurobi')}, sin Gurobi {cert('sin_gurobi')}, "
      f"MinGW en la evaluación {sum(v['gurobi']['mingw_status'] == 'OPTIMAL' for v in d.values())}.")
