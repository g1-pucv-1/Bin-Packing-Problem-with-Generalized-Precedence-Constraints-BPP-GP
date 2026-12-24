"""1) vecindarios contra fuerza bruta (compilado con -DPRUEBA); 2) optimo exacto con CP-SAT en instancias pequenas; las soluciones se validan aparte."""
import random, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from comun_bm import *
from ortools.sat.python import cp_model
def azar(s, n):
    r = random.Random(s); C = 100; f = s % 3; w = [min(C, max(1, round(r.gauss((10, 50, r.choice((10, 50)))[f], (5, 10, 8)[f])))) for _ in range(n)]; p = r.choice((.03, .1, .25)); tm = r.choice((0, 1, 3))
    return C, w, [(i, j, r.randint(0, tm)) for i in range(n) for j in range(i + 1, n) if r.random() < p]
def bruta(s):
    C, w, arcs = azar(s, 24); e = f"{len(w)} {C} {len(arcs)}\n{' '.join(map(str, w))}\n" + "\n".join("%d %d %d" % a for a in arcs) + f"\n0 0.6 {s}\n"
    p = subprocess.run([str(A / "bmils_prueba.exe")], input=e, capture_output=True, text=True); return s, p.returncode, p.stdout[:120] if p.returncode else "", int(p.stderr or 0)
def exacto(s):
    C, w, arcs = azar(1000 + s, 16); r = correr(C, w, arcs, 0, 0.5, s); n = len(w); U = r["H"]; m = cp_model.CpModel(); x = [[m.NewBoolVar("") for _ in range(U)] for _ in range(n)]; b = [sum(p * x[i][p] for p in range(U)) for i in range(n)]; H = m.NewIntVar(1, U, "")
    for i in range(n): m.AddExactlyOne(x[i]); m.Add(H >= b[i] + 1)
    for p in range(U): m.Add(sum(w[i] * x[i][p] for i in range(n)) <= C)
    for i, j, t in arcs: m.Add(b[j] - b[i] >= t)
    m.Minimize(H); S = cp_model.CpSolver(); S.parameters.num_workers = 1; S.parameters.max_time_in_seconds = 20; e = S.Solve(m); return U, int(S.ObjectiveValue()) if e == cp_model.OPTIMAL else None
if __name__ == "__main__":
    with ThreadPoolExecutor(7) as ex: B = list(ex.map(bruta, range(240))); X = list(ex.map(exacto, range(150)))
    print("vecindarios: instancias", len(B), "errores", [b for b in B if b[1]][:3], "movimientos comparados", sum(b[3] for b in B))
    X = [x for x in X if x[1]]; print("optimos: resueltas", len(X), "| BM-ILS = optimo", sum(a == b for a, b in X), "| por debajo del optimo (seria error)", sum(a < b for a, b in X), "| peor", [x for x in X if x[0] > x[1]][:8])
