"""Modelo global del experimento 29 con registro y parametros variables. Incumbente y LB: los del punto de reparacion."""
import sys, csv, json, time
from pathlib import Path
A = Path(__file__).resolve().parent; B = A.parent
sys.path[:0] = [str(B / "Global y reparacion"), str(B / "Fase B seguimiento")]
from comun import REPO
from evaluar_75 import paths
from piloto_otto import Instance
from ortools.sat.python import cp_model
RES = {(r["family"], r["instance"]): r for r in csv.DictReader(open(B / "Global integrado/resultados.csv", encoding="utf-8")) if r["arm"] == "global"}
def cargar(fam, x):
    r = RES[fam, x]; return Instance.read(*paths(REPO, int(r["n"]), fam, x)), int(r["hook_lb"]), int(r["hook_ub"])
def resolver(I, lb, H, limite=5, ajustar=None, decidir=None, log=False):
    t0 = time.perf_counter(); n = len(I.weights); m = cp_model.CpModel(); x = [m.new_int_var(1, H, f"x{i}") for i in range(n)]
    m.add_cumulative([m.new_fixed_size_interval_var(v, 1, "") for v in x], I.weights, I.capacity)
    for i, j, t in I.arcs: m.add(x[j] - x[i] >= t)
    z = m.new_int_var(lb, H, "z"); m.add_max_equality(z, x); m.minimize(z)
    if decidir: decidir(m, x)
    s = cp_model.CpSolver(); p = s.parameters; p.num_workers = 1; p.random_seed = 1
    if ajustar: ajustar(p)
    L = []
    if log: p.log_search_progress = True; p.log_to_stdout = False; s.log_callback = L.append
    p.max_time_in_seconds = max(.1, limite - (time.perf_counter() - t0)); st = s.solve(m)
    if st in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        sol = [s.value(v) for v in x]; I.validate(sol, max(sol)); ub = max(sol)
    else: ub = None
    return ub, s.status_name(st), round(time.perf_counter() - t0, 2), "\n".join(L), s
