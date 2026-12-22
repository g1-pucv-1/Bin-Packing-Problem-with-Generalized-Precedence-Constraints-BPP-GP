"""Sonda: CP-SAT (modelo cumulative) desde cero vs PrecPack 75 s en pares con brecha >= 4."""
import csv, sys, time, json
sys.path.insert(0, "C:/Users/ignac/Documents/Codex/2026-12-11/ne/work/pydeps")
from ortools.sat.python import cp_model
from comun import pares, leer_instancia, leer_grafo
est = {(r['family'], r['instance']): r for r in pares()}
res = list(csv.DictReader(open("C:/Users/ignac/OneDrive/Escritorio/BPP-GP/Medicion/diseno/resultados_diseno.csv", encoding="utf-8")))
casos = [r for r in res if r['arm'] == 'baseline' and int(est[(r['family'], r['instance'])]['gap_init']) >= 4]
LIM = float(sys.argv[1]); W = int(sys.argv[2])
print("casos", len(casos), file=sys.stderr)
for r in casos:
    e = est[(r['family'], r['instance'])]
    C, w = leer_instancia(r['n'], r['instance']); arcs = leer_grafo(r['family'], r['n'], r['instance'])
    H = int(e['ub_init']); LB0 = int(e['lb_init'])
    m = cp_model.CpModel()
    x = [m.new_int_var(1, H, f"x{i}") for i in range(len(w))]
    m.add_cumulative([m.new_fixed_size_interval_var(v, 1, f"s{i}") for i, v in enumerate(x)], w, C)
    for i, j, t in arcs: m.add(x[j] - x[i] >= t)
    mk = m.new_int_var(LB0, H, "mk"); m.add_max_equality(mk, x); m.minimize(mk)
    s = cp_model.CpSolver(); s.parameters.max_time_in_seconds = LIM; s.parameters.num_workers = W; s.parameters.random_seed = 1
    t0 = time.perf_counter(); st = s.solve(m); dt = time.perf_counter() - t0
    ub = int(s.objective_value) if st in (cp_model.OPTIMAL, cp_model.FEASIBLE) else None
    print(json.dumps(dict(inst=r['instance'], fam=r['family'][-2:], n=r['n'], ipb=round(int(r['n'])/LB0, 2), lb0=LB0, ub0=H,
        pp_lb=int(r['lower']), pp_ub=int(r['upper']), pp_st=r['status'], cp_lb=int(s.best_objective_bound), cp_ub=ub,
        cp_st=s.status_name(st), cp_s=round(dt, 1))), flush=True)
