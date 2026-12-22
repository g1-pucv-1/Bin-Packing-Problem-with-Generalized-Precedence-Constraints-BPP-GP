"""Reparacion desde la solucion de la regla de cola (PROTOCOLO.md). Uso: python -I probar.py [--humo]"""
import sys, csv, json, random, time
from pathlib import Path
from multiprocessing import Pool
A = Path(__file__).resolve().parent; B = A.parent; sys.path[:0] = [str(B / "Mecanismo CP-SAT")]
from base import REPO, Instance, paths
from lista import topo, construir
from reparacion_iterativa import run_iterative
from reparacion_fase2 import iterativa_aleatoria
def regla(I):
    w, C = list(I.weights), I.capacity; n = len(w); suc = [[] for _ in w]; pre = [[] for _ in w]
    for i, j, t in I.arcs: suc[i].append((j, t)); pre[j].append((i, t))
    o = topo(n, suc, pre); cola = [0] * n; cab = [0] * n
    for i in reversed(o): cola[i] = max([cola[j] + t for j, t in suc[i]], default=0)
    for i in o: cab[i] = max([cab[j] + t for j, t in pre[i]], default=0)
    p, a = construir(w, C, suc, pre, [(-cola[i], -w[i]) for i in range(n)]); q, b = construir(w, C, pre, suc, [(-cab[i], -w[i]) for i in range(n)])
    return p if a <= b else [b + 1 - x for x in q]
def uno(a):
    k, r = a; n, lb = int(r["n"]), int(r["lb"]); I = Instance.read(*paths(REPO, n, r["family"], r["instance"])); s0 = regla(I); I.validate(s0, max(s0)); assert max(s0) == int(r["regla"])
    out = dict(n=n, instance=r["instance"], grupo=r["grupo"], lb=lb, ub_precpack=int(r["ub"]), regla=max(s0)); br = ["g075", "g5", "a5"]; random.Random(20261224 + k).shuffle(br)
    for b in br:
        s, c, t, p = iterativa_aleatoria(I, list(s0), lb, 5.0, 20261224 + k) if b == "a5" else run_iterative(I, list(s0), lb, 5.0 if b == "g5" else .75)
        I.validate(s, max(s)); out[b] = max(s); out["s_" + b] = round(t, 2); out["est_" + b] = json.dumps(dict(c), sort_keys=True)
    return out
def pares():
    res = {r["instance"] for r in csv.DictReader(open(B / "Evaluacion reservada/instancias_reservadas.csv", encoding="utf-8-sig"))}; P = []
    E = {(e["family"], e["instance"]): e for e in csv.DictReader(open(B / "Familia 0-1/estructura_pares.csv", encoding="utf-8"))}
    for r in csv.DictReader(open(B / "Mecanismo CP-SAT/poblacion.csv", encoding="utf-8")):
        lb, ub, g = int(r["lb"]), int(r["ub"]), int(r["regla"])
        if r["family"].endswith("03") and int(r["n"]) / lb >= 2.5 and ub - lb >= 4 and 1 <= g - lb <= 3 and r["instance"] not in res:
            r["grupo"] = "camino" if int(E[r["family"], r["instance"]]["lb_camino"]) >= lb else "capacidad"; P.append(r)
    return P
if __name__ == "__main__":
    P = pares(); H = "--humo" in sys.argv; print("pares", len(P), {g: sum(r["grupo"] == g for r in P) for g in ("camino", "capacidad")}, {b: sum(int(r["regla"]) - int(r["lb"]) == b for r in P) for b in (1, 2, 3)}, flush=True)
    if "--contar" in sys.argv: raise SystemExit
    with Pool(4) as p: T = p.map(uno, list(enumerate(P[:4] if H else P)), chunksize=1)
    if not H:
        w = csv.DictWriter(open(A / "resultados.csv", "w", newline="", encoding="utf-8"), T[0].keys()); w.writeheader(); w.writerows(T)
    for g in (None, "camino", "capacidad", 1, 2, 3):
        q = [t for t in T if g in (None, t["grupo"], t["regla"] - t["lb"])]
        if q: print(g or "total", len(q), "| llegan a la LB:", {b: sum(t[b] == t["lb"] for t in q) for b in ("g075", "g5", "a5")}, "| mejoran la regla:", {b: sum(t[b] < t["regla"] for t in q) for b in ("g075", "g5", "a5")}, "| solo guiada/solo azar 5 s:", sum(t["g5"] == t["lb"] < t["a5"] for t in q), sum(t["a5"] == t["lb"] < t["g5"] for t in q))
