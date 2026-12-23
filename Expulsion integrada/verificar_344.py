"""Cota 386 de 750_344 (0-1): dual del LP redondeado a enteros y comprobado con CP-SAT (toda posicion factible suma <= K)."""
import sys, math
from pathlib import Path
import numpy as np
A = Path(__file__).resolve().parent; sys.path[:0] = [str(A.parent / "Propuestas nuevas" / d) for d in ("emparejamiento", "sondas")] + ["C:/Users/ignac/Documents/Codex/2026-12-11/ne/work/pydeps"]
from comun import leer_instancia, leer_grafo
from cota_emp import Cota
from cota_masa import Masa
from ortools.sat.python import cp_model
n, x, fam = 750, "instance_n=750_344", "separation-01"; C, w = leer_instancia(n, x); arcs = leer_grafo(fam, n, x); K = Cota(w, C, arcs); M = Masa(K)
v = M.lp(np.arange(n), 30); u = M.U[1]; Q = 10**6; U = [int(math.floor(z * Q + 1e-9)) for z in u]; print("LP global", v, "suma del dual", sum(U) / Q)
# clausura propia: pares con desfase >= 1 no pueden compartir posicion; desfase 0 arrastra a los intermedios
suc = [[] for _ in range(n)]; [suc[i].append((j, t)) for i, j, t in arcs]; o = K.orden; m = cp_model.CpModel(); X = [m.NewBoolVar("") for _ in range(n)]
m.Add(sum(w[i] * X[i] for i in range(n)) <= C)
for s in range(n):
    d = {s: 0}
    for i in o:
        if i in d:
            for j, t in suc[i]: d[j] = max(d.get(j, -1), d[i] + t)
    for j, t in d.items():
        if j != s and t >= 1: m.AddBoolOr([X[s].Not(), X[j].Not()])
# arcos 0: si s y j comparten posicion, los intermedios de sus caminos tambien
D = K.D
for s in range(n):
    for j in np.flatnonzero(D[s] == 0):
        for k in np.flatnonzero((D[s] == 0) & (D[:, j] == 0)):
            if k not in (s, j): m.AddBoolOr([X[s].Not(), X[int(j)].Not(), X[int(k)]])
m.Maximize(sum(U[i] * X[i] for i in range(n))); S = cp_model.CpSolver(); S.parameters.num_workers = 8; S.parameters.max_time_in_seconds = 80; e = S.Solve(m)
mx = int(S.BestObjectiveBound()); print(S.StatusName(e), "maximo por posicion <=", mx / Q, "| cota comprobada", -(-sum(U) // mx))
