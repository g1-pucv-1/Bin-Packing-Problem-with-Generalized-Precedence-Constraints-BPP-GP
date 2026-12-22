"""Regla de cola (directa e inversa, desempate por peso) en los 3.150 pares, frente a LB y UB de PrecPack en el punto de reparacion."""
import sys; sys.path.insert(0, "."); from base import *; from lista import topo, construir
from multiprocessing import Pool
def uno(r):
    n = int(r["n"]); I = Instance.read(*paths(REPO, n, r["family"], r["instance"])); w, C = list(I.weights), I.capacity; suc = [[] for _ in w]; pre = [[] for _ in w]
    for i, j, t in I.arcs: suc[i].append((j, t)); pre[j].append((i, t))
    o = topo(n, suc, pre); cola = [0] * n; cab = [0] * n
    for i in reversed(o): cola[i] = max([cola[j] + t for j, t in suc[i]], default=0)
    for i in o: cab[i] = max([cab[j] + t for j, t in pre[i]], default=0)
    t0 = time.perf_counter(); p, a = construir(w, C, suc, pre, [(-cola[i], -w[i]) for i in range(n)]); I.validate(p, a)
    q, b = construir(w, C, pre, suc, [(-cab[i], -w[i]) for i in range(n)]); I.validate([b + 1 - x for x in q], b)
    return dict(n=n, family=r["family"], instance=r["instance"], lb=int(r["lb_init"]), ub=int(r["ub_init"]), directa=a, inversa=b, regla=min(a, b), s=round(time.perf_counter() - t0, 4))
if __name__ == "__main__":
    P = list(csv.DictReader(open(B / "Familia 0-1/estructura_pares.csv", encoding="utf-8")))
    with Pool(8) as p: T = p.map(uno, P, chunksize=20)
    w = csv.DictWriter(open("poblacion.csv", "w", newline="", encoding="utf-8"), T[0].keys()); w.writeheader(); w.writerows(T)
