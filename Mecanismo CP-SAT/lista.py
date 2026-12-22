"""Heuristicas de lista (sin CP-SAT) en los 86 pares. Posicion k: entre los items listos que caben, primero el de clave menor.
cola = desfase maximo hacia los sucesores. inv = resolver tambien el problema invertido y quedarse con el mejor."""
import sys; sys.path.insert(0, "."); from base import *
import random, heapq
from multiprocessing import Pool
def topo(n, suc, pre):
    d = [len(p) for p in pre]; o = [i for i in range(n) if not d[i]]
    for i in o:
        for j, _ in suc[i]:
            d[j] -= 1
            if not d[j]: o.append(j)
    return o
def construir(w, C, suc, pre, clave):
    n = len(w); f = [len(p) for p in pre]; e = [1] * n; pos = [0] * n; k = 0; q = n
    listos = sorted((clave[i], i) for i in range(n) if not f[i])
    while q:
        k += 1; r = C; cambio = True
        while cambio:
            cambio = False
            for t in listos:
                i = t[1]
                if e[i] <= k and w[i] <= r:
                    pos[i] = k; r -= w[i]; q -= 1; listos.remove(t); nuevos = False
                    for j, l in suc[i]:
                        e[j] = max(e[j], k + l); f[j] -= 1
                        if not f[j]: listos.append((clave[j], j)); nuevos = True
                    if nuevos: listos.sort()
                    cambio = True; break
    return pos, k
def reglas(w, C, cola, rng):
    n = len(w); z = [rng.random() for _ in w]
    return {"cola,indice": [(-cola[i], 0) for i in range(n)], "cola,pesado": [(-cola[i], -w[i]) for i in range(n)], "cola,liviano": [(-cola[i], w[i]) for i in range(n)],
            "cola,azar": [(-cola[i], z[i]) for i in range(n)], "solo peso": [(-w[i], 0) for i in range(n)], "solo indice": [(0, 0)] * n}
def uno(k):
    I, lb, ub = cargar(*k); w, C = list(I.weights), I.capacity; n = len(w); suc = [[] for _ in w]; pre = [[] for _ in w]
    for i, j, t in I.arcs: suc[i].append((j, t)); pre[j].append((i, t))
    o = topo(n, suc, pre); cola = [0] * n; cab = [0] * n
    for i in reversed(o): cola[i] = max([cola[j] + t for j, t in suc[i]], default=0)
    for i in o: cab[i] = max([cab[j] + t for j, t in pre[i]], default=0)
    rng = random.Random(1); t0 = time.perf_counter(); R = {}
    for nom, c in reglas(w, C, cola, rng).items():
        p, H = construir(w, C, suc, pre, c); I.validate(p, H); R[nom] = H
    R["s_regla"] = round((time.perf_counter() - t0) / 6, 3)
    c = reglas(w, C, cab, rng)["cola,pesado"]; p, H = construir(w, C, pre, suc, c); R["inversa pesado"] = H
    r = RES[k]; return dict(family=k[0], instance=k[1], lb=lb, ub=ub, G=int(r["repair_ub"]) if r["repair_ub"] else ub, **R)
if __name__ == "__main__":
    with Pool(6) as p: T = p.map(uno, sorted(RES), chunksize=2)
    w = csv.DictWriter(open("lista.csv", "w", newline="", encoding="utf-8"), T[0].keys()); w.writeheader(); w.writerows(T)
    for f in ("separation-03", "separation-01"):
        q = [t for t in T if t["family"] == f]; print(f, len(q))
        for m in [c for c in T[0] if c not in ("family", "instance", "lb", "s_regla")]:
            g = sorted(t[m] - t["lb"] for t in q); print(f"  {m:16} llega LB {sum(x <= 0 for x in g):3}  brecha mediana {g[len(g)//2]:3}  max {g[-1]:3}  | frente a G: mejor {sum(t[m] < t['G'] for t in q)} igual {sum(t[m] == t['G'] for t in q)} peor {sum(t[m] > t['G'] for t in q)}")
        print("  segundos por regla (Python)", max(t["s_regla"] for t in q))
