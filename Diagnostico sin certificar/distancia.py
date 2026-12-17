"""Distancia entre el incumbente de la guiada y la solución con una posición menos.

Para cada par de clase A (con testigo.json), compara la asignación final de la
guiada (UB posiciones) con el testigo (UB - 1 posiciones):

  * desplazamiento simple: se elimina una posición p y todo lo posterior baja 1,
    igual que en la reparación; se cuentan los ítems cuya posición no coincide,
    con el mejor p;
  * alineación monótona: cada posición del incumbente se lleva a una del testigo
    con pasos de 0, 1 o 2 (fusionar, conservar o abrir hueco); programación
    dinámica que maximiza los ítems que coinciden. Es una cota optimista.

Con --cpsat SEG además busca, con CP-SAT y el mejor p, la solución de UB - 1
posiciones más cercana al incumbente desplazado (mínimo de ítems movidos), con
el testigo como pista. Informa la cota inferior y la mejor distancia hallada.

Uso: python -I distancia.py [--cpsat 30] [--workers 8]
"""
import argparse, csv, json, sys, time
from pathlib import Path

AQUI = Path(__file__).resolve().parent
BPP = AQUI.parent
TRABAJO = Path("C:/Users/ignac/Documents/Codex/2026-12-11/ne/work")
for ruta in (AQUI, BPP / "Medicion", BPP / "Prueba Piloto", TRABAJO / "pydeps"):
    if str(ruta) not in sys.path:
        sys.path.insert(0, str(ruta))
sys.stdout.reconfigure(encoding="utf-8")
from evaluar_75 import paths  # noqa: E402
from piloto_otto import Instance, read_solution, candidate_deletions  # noqa: E402
from ortools.sat.python import cp_model  # noqa: E402

CRIBADO = BPP / "Cribado brecha 1"
FUENTES = {"evaluacion": CRIBADO / "resultados_evaluacion_brecha1.csv",
           "diseno": CRIBADO / "resultados_diseno_brecha1.csv"}


def asignaciones():
    out = {}
    for conj, f in FUENTES.items():
        for r in csv.DictReader(open(f, encoding="utf-8")):
            if r["arm"] == "guided":
                out[(conj, r["instance"], r["family"])] = CRIBADO / r["assignment"].replace("\\", "/")
    return out


def desplazamiento(inc, wit):
    ub = max(inc)
    mejor = None
    for p in range(1, ub + 1):
        m = sum((b - (b > p)) != w for b, w in zip(inc, wit))
        if mejor is None or m < mejor[0]:
            mejor = (m, p)
    return mejor


def alineacion(inc, wit):
    ub, h = max(inc), max(wit)
    cuenta = {}
    for b, w in zip(inc, wit):
        cuenta[(b, w)] = cuenta.get((b, w), 0) + 1
    NEG = -1
    dp = [NEG] * (h + 2)
    for f in (1, 2):  # f(1) en 1 o 2
        if f <= h:
            dp[f] = cuenta.get((1, f), 0)
    for b in range(2, ub + 1):
        nd = [NEG] * (h + 2)
        for f in range(1, h + 1):
            best = max((dp[f - s] for s in (0, 1, 2) if f - s >= 1 and dp[f - s] >= 0), default=NEG)
            if best >= 0:
                nd[f] = best + cuenta.get((b, f), 0)
        dp = nd
    return len(inc) - max(dp)


def mas_cercana(inst, inc, wit, p, segundos, workers):
    """La posición eliminada q es variable: el ítem i queda quieto si
    x_i = b_i - [b_i > q]. Se minimiza el número de ítems que se mueven."""
    h = max(inc) - 1
    m = cp_model.CpModel()
    x = [m.new_int_var(1, h, f"b{i}") for i in range(len(inc))]
    q = m.new_int_var(1, h + 1, "q")
    iv = [m.new_fixed_size_interval_var(v, 1, f"s{i}") for i, v in enumerate(x)]
    m.add_cumulative(iv, inst.weights, inst.capacity)
    for i, j, lag in inst.arcs:
        m.add(x[j] - x[i] >= lag)
    mov = []
    for i, (v, b) in enumerate(zip(x, inc)):
        z = m.new_bool_var(f"z{i}")  # z <=> q < b
        m.add(q <= b - 1).only_enforce_if(z)
        m.add(q >= b).only_enforce_if(z.Not())
        e = m.new_bool_var(f"e{i}")
        m.add(v == b - z).only_enforce_if(e)
        mov.append(e.Not())
        m.add_hint(v, wit[i])
    m.add_hint(q, p)
    m.minimize(sum(mov))
    s = cp_model.CpSolver()
    s.parameters.max_time_in_seconds = segundos
    s.parameters.num_search_workers = workers
    s.parameters.random_seed = 1
    st = s.solve(m)
    if st in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        sol = [s.value(v) for v in x]
        inst.validate(sol, h)
        return s.status_name(st), int(s.best_objective_bound), int(s.objective_value)
    return s.status_name(st), int(s.best_objective_bound), None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cpsat", type=float, default=0)
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--salida", type=Path, default=AQUI / "distancia.csv")
    a = ap.parse_args()
    asig = asignaciones()
    filas = []
    for r in csv.DictReader(open(AQUI / "diagnostico.csv", encoding="utf-8")):
        if r["clase"] != "A":
            continue
        n = int(r["n"])
        items, graph = paths(TRABAJO / "PrecPack", n, r["family"], r["instance"])
        inst = Instance.read(items, graph)
        inc = read_solution(asig[(r["conjunto"], r["instance"], r["family"])], n)
        wit = json.loads((AQUI / "corridas" / r["conjunto"] / r["family"] / r["instance"] / "testigo.json").read_text())
        ub = max(inc)
        inst.validate(inc, ub)
        inst.validate(wit, ub - 1)
        m, p = desplazamiento(inc, wit)
        ranked, _, _ = candidate_deletions(inst, inc)
        rango_p = ranked.index(p) + 1
        fila = dict(conjunto=r["conjunto"], n=n, family=r["family"], instance=r["instance"], ub=ub,
                    metodo=r["metodo"], movidos_desplazamiento=m, p=p, rango_p_reparacion=rango_p,
                    movidos_alineacion=alineacion(inc, wit))
        if a.cpsat:
            t = time.monotonic()
            st, lb, best = mas_cercana(inst, inc, wit, p, a.cpsat, a.workers)
            fila.update(cpsat_estado=st, cpsat_cota=lb, cpsat_mejor=best,
                        cpsat_s=round(time.monotonic() - t, 1))
        print(fila, flush=True)
        filas.append(fila)
    with open(a.salida, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(filas[0]))
        w.writeheader(); w.writerows(filas)


if __name__ == "__main__":
    main()
