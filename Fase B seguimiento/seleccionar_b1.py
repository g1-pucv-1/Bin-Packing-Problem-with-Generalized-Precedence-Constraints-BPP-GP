"""B1: pares decisivos entre el método y CP-SAT sobre el modelo completo en la fase 2.

Brecha 1: método = guided (corrida de la fase 2). Brecha 2-3: método = iterativa.
Decisivo = certifica a 75 s exactamente uno de los dos. Se incluyen ambas familias;
el análisis principal es la familia 0-3. Sin sorteo.
Uso: python -I seleccionar_b1.py  ->  lista_b1.csv
"""
import csv, sys
from collections import defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from comun import AQUI, FASE2

def ok(r):
    return r["status"] == "OPTIMAL" and float(r["solver_s"]) <= 75.0

filas = []
for ev, archivo, met in (("brecha1", "resultados_fase2_brecha1.csv", "guided"),
                         ("brecha23", "resultados_fase2_brecha23.csv", "iterativa")):
    d = defaultdict(dict)
    for r in csv.DictReader(open(FASE2 / archivo, encoding="utf-8")):
        d[(r["instance"], r["family"])][r["arm"]] = r
    for (inst, fam), v in sorted(d.items()):
        m, g = ok(v[met]), ok(v["global"])
        if m != g:
            filas.append(dict(evaluacion=ev, n=v[met]["n"], family=fam, instance=inst,
                              gana="metodo" if m else "global",
                              metodo_s=v[met]["solver_s"], hook_lb=v["global"]["hook_lb"],
                              hook_ub=v["global"]["hook_ub"]))
with open(AQUI / "lista_b1.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(filas[0])); w.writeheader(); w.writerows(filas)
from collections import Counter
print(len(filas), Counter((r["evaluacion"], r["family"], r["gana"]) for r in filas))
