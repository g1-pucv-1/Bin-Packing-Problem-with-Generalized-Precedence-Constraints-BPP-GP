"""Compara la cota con el optimo exacto (CP-SAT) en instancias aleatorias chicas."""
import sys, random
sys.path.insert(0, "."); sys.path.insert(0, "C:/Users/ignac/Documents/Codex/2026-12-11/ne/work/pydeps")
from cota_emp import Cota
from ortools.sat.python import cp_model
def optimo(w, C, arcs):
    n = len(w); m = cp_model.CpModel(); H = 2 * n
    x = [m.new_int_var(1, H, "") for _ in w]; z = m.new_int_var(1, H, "")
    for v in x: m.add(v <= z)
    for i, j, t in arcs: m.add(x[j] >= x[i] + t)
    m.add_cumulative([m.new_fixed_size_interval_var(v, 1, "") for v in x], w, C)
    m.minimize(z); s = cp_model.CpSolver(); s.parameters.max_time_in_seconds = 10; s.parameters.num_workers = 1
    return int(s.objective_value) if s.solve(m) == cp_model.OPTIMAL else None
rng = random.Random(int(sys.argv[1])); mal = igual = tot = 0; gana = 0
for k in range(150):
    n = rng.randint(8, 16); C = 100; T = rng.choice([1, 3]); p = rng.choice([.05, .15, .3])
    w = [min(98, max(5, int(rng.gauss(50, 16)))) for _ in range(n)]
    arcs = [(i, j, rng.randint(0, T)) for i in range(n) for j in range(i + 1, n) if rng.random() < p]
    o = optimo(w, C, arcs)
    if o is None: continue
    c = Cota(w, C, arcs).ventanas(); g = c.global_(); d = c.destructiva(g)
    c0 = Cota(w, C, arcs).ventanas(simple=True); s = max(-(-sum(w) // C), int((c0.h + c0.q).max()) + 1)
    tot += 1; mal += d > o; igual += d == o; gana += d > s
print(f"{tot} casos; cota > optimo: {mal}; cota = optimo: {igual}; mejor que max(capacidad, camino): {gana}")
