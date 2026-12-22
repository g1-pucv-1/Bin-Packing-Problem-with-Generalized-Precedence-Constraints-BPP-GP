"""Variante: modelo cumulative + restricciones redundantes del regimen de items medianos + cota L2."""
import csv, sys, time, json
sys.path.insert(0, "C:/Users/ignac/Documents/Codex/2026-12-11/ne/work/pydeps")
from ortools.sat.python import cp_model
from comun import pares, leer_instancia, leer_grafo
from cota_l2_fn import L2
est = {(r['family'], r['instance']): r for r in pares()}
res = list(csv.DictReader(open("C:/Users/ignac/OneDrive/Escritorio/BPP-GP/Medicion/diseno/resultados_diseno.csv", encoding="utf-8")))
casos = [r for r in res if r['arm'] == 'baseline' and int(est[(r['family'], r['instance'])]['gap_init']) >= 4]
LIM = float(sys.argv[1]); W = int(sys.argv[2])
for r in casos:
    e = est[(r['family'], r['instance'])]
    C, w = leer_instancia(r['n'], r['instance']); arcs = leer_grafo(r['family'], r['n'], r['instance'])
    H = int(e['ub_init']); LB0 = max(int(e['lb_init']), L2(w, C)); n = len(w)
    m = cp_model.CpModel()
    x = [m.new_int_var(1, H, f"x{i}") for i in range(n)]
    iv = [m.new_fixed_size_interval_var(v, 1, f"s{i}") for i, v in enumerate(x)]
    m.add_cumulative(iv, w, C)
    for i, j, t in arcs: m.add(x[j] - x[i] >= t)
    big = [i for i in range(n) if 2 * w[i] > C]
    if len(big) > 1: m.add_all_different([x[i] for i in big])
    for k in (3, 4):  # items > C/k: a lo mas k-1 por posicion
        S = [i for i in range(n) if k * w[i] > C]
        if len(S) > k - 1: m.add_cumulative([iv[i] for i in S], [1] * len(S), k - 1)
    mk = m.new_int_var(LB0, H, "mk"); m.add_max_equality(mk, x); m.minimize(mk)
    s = cp_model.CpSolver(); s.parameters.max_time_in_seconds = LIM; s.parameters.num_workers = W; s.parameters.random_seed = 1
    t0 = time.perf_counter(); st = s.solve(m); dt = time.perf_counter() - t0
    ub = int(s.objective_value) if st in (cp_model.OPTIMAL, cp_model.FEASIBLE) else None
    print(json.dumps(dict(inst=r['instance'], fam=r['family'][-2:], n=r['n'], ipb=round(int(r['n'])/int(e['lb_init']), 2), lb0=int(e['lb_init']), l2=LB0, ub0=H,
        pp_lb=int(r['lower']), pp_ub=int(r['upper']), pp_st=r['status'], cp_lb=int(s.best_objective_bound), cp_ub=ub,
        cp_st=s.status_name(st), cp_s=round(dt, 1))), flush=True)
