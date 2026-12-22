"""CP-SAT global (minimiza la ultima posicion) y despues la reparacion iterativa guiada, sin cambios."""
import sys, time
from pathlib import Path
B = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(B / "Fase B seguimiento"))
from comun import REPO  # noqa: E402,F401  (agrega las rutas del proyecto)
from ortools.sat.python import cp_model  # noqa: E402
from reparacion_iterativa import run_iterative  # noqa: E402


class _CB(cp_model.CpSolverSolutionCallback):
    def __init__(s, x, t0): super().__init__(); s.x, s.t0, s.sol, s.tray = x, t0, None, []
    def on_solution_callback(s):
        sol = [s.value(v) for v in s.x]
        if s.sol is None or max(sol) < max(s.sol): s.sol = sol; s.tray.append((round(time.perf_counter() - s.t0, 2), max(sol)))


def global_min(inst, inc, lb, limite, workers=1, pista=True, intercalar=False):
    """limite incluye construir el modelo. Devuelve (mejor solucion o inc, estado, trayectoria)."""
    t0 = time.perf_counter(); H = max(inc); m = cp_model.CpModel()
    x = [m.new_int_var(1, H, "") for _ in inc]
    m.add_cumulative([m.new_fixed_size_interval_var(v, 1, "") for v in x], inst.weights, inst.capacity)
    for i, j, t in inst.arcs: m.add(x[j] - x[i] >= t)
    z = m.new_int_var(lb, H, ""); m.add_max_equality(z, x); m.minimize(z)
    if pista:
        for v, k in zip(x, inc): m.add_hint(v, k)
    s = cp_model.CpSolver(); p = s.parameters
    p.max_time_in_seconds = max(0.1, limite - (time.perf_counter() - t0)); p.num_workers = workers; p.random_seed = 1
    p.interleave_search = intercalar
    cb = _CB(x, t0); st = s.solve(m, cb)
    sol = cb.sol if cb.sol is not None and max(cb.sol) < H else list(inc)
    return sol, s.status_name(st), cb.tray


def global_y_reparar(inst, inc, lb, total, seg_global, **kw):
    t0 = time.perf_counter()
    g, est, tray = global_min(inst, inc, lb, seg_global, **kw); tg = time.perf_counter() - t0
    r, cuenta, _, pasos = run_iterative(inst, g, lb, max(0.0, total - tg)) if max(g) > lb else (g, {}, 0, 0)
    return dict(ub_global=max(g), estado_global=est, s_global=round(tg, 2), tray=tray, ub=max(r), pasos=pasos, s=round(time.perf_counter() - t0, 2)), r
