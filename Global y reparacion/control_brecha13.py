"""POSTERIOR: CP-SAT global sin pista (1 hilo, 20 s) en los 36 pares de la fase B1 (brecha 1-3), mismos incumbentes."""
import sys, csv, json
from pathlib import Path
from multiprocessing import Pool
A = Path(__file__).resolve().parent; sys.path.insert(0, str(A))
from metodo import global_min, REPO, B
from evaluar_75 import paths
from piloto_otto import Instance
def uno(r):
    d = json.loads((B / "Fase B seguimiento/corridas_b1/incumbentes" / r["family"] / r["instance"] / "incumbente.json").read_text())
    I = Instance.read(*paths(REPO, int(r["n"]), r["family"], r["instance"])); s, e, t = global_min(I, d["bins"], d["lb"], 20, pista=False); I.validate(s, max(s))
    return dict(evaluacion=r["evaluacion"], family=r["family"], instance=r["instance"], gana=r["gana"], items_por_pos=round(int(r["n"]) / d["lb"], 2), lb=d["lb"], ub=d["ub"], G=max(s), estado=e, t=t[-1][0] if t else "")
if __name__ == "__main__":
    R = list(csv.DictReader(open(B / "Fase B seguimiento/lista_b1.csv", encoding="utf-8")))
    with Pool(6) as p: O = p.map(uno, R, chunksize=1)
    for o in sorted(O, key=lambda o: (o["family"], -o["items_por_pos"])): print(*o.values(), sep="\t")
    for f in ("separation-01", "separation-03"): q = [o for o in O if o["family"] == f]; print(f, len(q), "llegan a la LB", sum(o["G"] == o["lb"] for o in q), "a 0,75 s", sum(o["G"] == o["lb"] and o["t"] != "" and o["t"] <= .75 for o in q), "a 5 s", sum(o["G"] == o["lb"] and o["t"] != "" and o["t"] <= 5 for o in q))
    w = csv.DictWriter(open(A / "control_brecha13.csv", "w", newline="", encoding="utf-8"), O[0].keys()); w.writeheader(); w.writerows(O)
