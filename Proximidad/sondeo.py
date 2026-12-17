"""Sondeo (no es parte del protocolo): tiempo de construcción y de primera solución
del modelo de proximidad completo en 2 pares con brecha 1 que la guiada no certificó."""
import sys, time, csv
from pathlib import Path
BPP = Path(__file__).resolve().parent.parent
TRABAJO = Path("C:/Users/ignac/Documents/Codex/2026-12-11/ne/work")
for r in (BPP / "Medicion", BPP / "Prueba Piloto", TRABAJO / "pydeps"): sys.path.insert(0, str(r))
sys.stdout.reconfigure(encoding="utf-8")
from evaluar_75 import paths
from piloto_otto import Instance, read_solution, candidate_deletions
from ortools.sat.python import cp_model

class Primera(cp_model.CpSolverSolutionCallback):
    def __init__(s, t0): super().__init__(); s.t0 = t0; s.t = None
    def on_solution_callback(s):
        if s.t is None: s.t = time.perf_counter() - s.t0
        s.stop_search()

def proximidad(inst, inc, limite, workers, radio=None):
    t0 = time.perf_counter()
    h = max(inc) - 1
    ranked, _, _ = candidate_deletions(inst, inc)
    m = cp_model.CpModel()
    x = [m.new_int_var(1, h, f"b{i}") for i in range(len(inc))]
    q = m.new_int_var(1, h + 1, "q")
    m.add_cumulative([m.new_fixed_size_interval_var(v, 1, f"s{i}") for i, v in enumerate(x)], inst.weights, inst.capacity)
    for i, j, lag in inst.arcs: m.add(x[j] - x[i] >= lag)
    mov = []
    for i, (v, b) in enumerate(zip(x, inc)):
        z = m.new_bool_var(""); m.add(q <= b - 1).only_enforce_if(z); m.add(q >= b).only_enforce_if(z.Not())
        e = m.new_bool_var(""); m.add(v == b - z).only_enforce_if(e); mov.append(e.Not())
        m.add_hint(v, min(h, b - (b > ranked[0])))
    m.add_hint(q, ranked[0])
    if radio: m.add(sum(mov) <= radio)
    m.minimize(sum(mov))
    tb = time.perf_counter() - t0
    s = cp_model.CpSolver(); s.parameters.max_time_in_seconds = limite
    s.parameters.num_workers = workers; s.parameters.random_seed = 1
    cb = Primera(t0); st = s.solve(m, cb)
    return dict(construir=round(tb, 2), estado=s.status_name(st), primera=None if cb.t is None else round(cb.t, 2), total=round(time.perf_counter() - t0, 2))

for inst_id, n, fam, conj in (("instance_n=750_208", 750, "separation-03", "evaluacion"), ("instance_n=500_204", 500, "separation-01", "diseno")):
    f = BPP / "Cribado brecha 1" / f"resultados_{conj}_brecha1.csv"
    r = next(r for r in csv.DictReader(open(f, encoding="utf-8")) if r["arm"] == "guided" and r["instance"] == inst_id and r["family"] == fam)
    items, graph = paths(TRABAJO / "PrecPack", n, fam, inst_id)
    inst = Instance.read(items, graph)
    inc = read_solution(BPP / "Cribado brecha 1" / r["assignment"].replace("\\", "/"), n)
    for w in (1, 8):
        print(inst_id, fam, "workers", w, proximidad(inst, inc, 15, w), flush=True)
