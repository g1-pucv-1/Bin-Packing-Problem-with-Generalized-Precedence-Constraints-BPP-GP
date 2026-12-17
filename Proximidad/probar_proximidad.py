"""Prueba fuera de PrecPack del vecindario por proximidad (PROTOCOLO.md).

Casos: los 74 pares que la reparación no certificó a 75 s, con su asignación
final como incumbente (52 de brecha 1, guiada; 22 de brecha 2-3, iterativa).

Variantes:
  C   control: brecha 1 = todas las posiciones (experimento 12); brecha 2-3 =
      iterativa (que ya recorre todas las posiciones). 1 worker, 20 s.
  V1  vaciar: horizonte UB, pista = incumbente, minimizar la carga sobre la LB.
      8 workers, 20 s.
  V2  vaciar + proximidad: carga * (n + 1) + ítems movidos. 8 workers, 20 s.

Uso: python -I probar_proximidad.py --fase C --procesos 4
     python -I probar_proximidad.py --fase V --procesos 2
"""
import argparse, csv, json, sys, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

AQUI = Path(__file__).resolve().parent
BPP = AQUI.parent
TRABAJO = Path("C:/Users/ignac/Documents/Codex/2026-12-11/ne/work")
for ruta in (BPP / "Medicion", BPP / "Prueba Piloto", BPP / "Brecha 2-3",
             BPP / "Mejoras de la reparacion", TRABAJO / "pydeps"):
    if str(ruta) not in sys.path:
        sys.path.insert(0, str(ruta))
sys.stdout.reconfigure(encoding="utf-8")
from evaluar_75 import paths  # noqa: E402
from piloto_otto import Instance, read_solution  # noqa: E402
from probar_todas_posiciones import todas  # noqa: E402
from reparacion_iterativa import run_iterative  # noqa: E402
from ortools.sat.python import cp_model  # noqa: E402

LIMITE = 20.0
CORTES = (0.75, 5.0, 20.0)


def casos():
    clase = {(r["conjunto"], r["instance"], r["family"]): r["clase"]
             for r in csv.DictReader(open(BPP / "Diagnostico sin certificar/diagnostico.csv", encoding="utf-8"))}
    fuentes = (("brecha1", "evaluacion", BPP / "Cribado brecha 1", "resultados_evaluacion_brecha1.csv", "guided"),
               ("brecha1", "diseno", BPP / "Cribado brecha 1", "resultados_diseno_brecha1.csv", "guided"),
               ("brecha23", "evaluacion", BPP / "Brecha 2-3", "resultados_evaluacion_brecha23.csv", "iterativa"))
    out = []
    for conjunto, sub, base, nombre, metodo in fuentes:
        for r in csv.DictReader(open(base / nombre, encoding="utf-8")):
            if r["arm"] == metodo and r["status"] != "OPTIMAL":
                out.append(dict(conjunto=conjunto, sub=sub, n=int(r["n"]), family=r["family"],
                                instance=r["instance"], lb=int(r["lower"]), ub=int(r["upper"]),
                                clase=clase.get((sub, r["instance"], r["family"]), "") if conjunto == "brecha1" else "",
                                assignment=str(base / r["assignment"].replace("\\", "/"))))
    return out


def cargar(c):
    items, graph = paths(TRABAJO / "PrecPack", c["n"], c["family"], c["instance"])
    inst = Instance.read(items, graph)
    inc = read_solution(Path(c["assignment"]), c["n"])
    inst.validate(inc, c["ub"])
    assert max(inc) == c["ub"] > c["lb"]
    return inst, inc


class Registro(cp_model.CpSolverSolutionCallback):
    def __init__(s, x, t0, lb):
        super().__init__(); s.x, s.t0, s.lb = x, t0, lb
        s.mejor_ub, s.mejor_sol, s.mejoras = None, None, []

    def on_solution_callback(s):
        sol = [s.value(v) for v in s.x]
        ub = max(sol)
        if s.mejor_ub is None or ub < s.mejor_ub:
            s.mejor_ub, s.mejor_sol = ub, sol
            s.mejoras.append((round(time.perf_counter() - s.t0, 3), ub))
        if ub <= s.lb:
            s.stop_search()


def vaciar(inst, inc, lb, proximidad, workers=8, limite=None):
    t0 = time.perf_counter()
    H = max(inc)
    m = cp_model.CpModel()
    x = [m.new_int_var(1, H, f"b{i}") for i in range(len(inc))]
    m.add_cumulative([m.new_fixed_size_interval_var(v, 1, f"s{i}") for i, v in enumerate(x)],
                     inst.weights, inst.capacity)
    for i, j, lag in inst.arcs:
        m.add(x[j] - x[i] >= lag)
    carga, movidos = [], []
    for i, v in enumerate(x):
        e = m.new_bool_var(f"e{i}")
        m.add(v >= lb + 1).only_enforce_if(e)
        m.add(v <= lb).only_enforce_if(e.Not())
        carga.append(inst.weights[i] * e)
        if proximidad:
            q = m.new_bool_var(f"q{i}")  # q <=> se queda donde estaba
            m.add(v == inc[i]).only_enforce_if(q)
            m.add(v != inc[i]).only_enforce_if(q.Not())
            movidos.append(q.Not())
        m.add_hint(v, inc[i])
    if proximidad:
        m.minimize(sum(carga) * (len(inc) + 1) + sum(movidos))
    else:
        m.minimize(sum(carga))
    s = cp_model.CpSolver()
    s.parameters.max_time_in_seconds = limite or LIMITE
    s.parameters.num_workers = workers
    s.parameters.random_seed = 1
    cb = Registro(x, t0, lb)
    st = s.solve(m, cb)
    return s.status_name(st), cb, time.perf_counter() - t0


def control(inst, inc, c):
    t0 = time.perf_counter()
    if c["conjunto"] == "brecha1":
        sol, cuenta, intentos, info = todas(inst, inc, LIMITE)
        mejoras = [] if sol is None else [(round(info["s"], 3), max(sol))]
        return "", sol, mejoras, time.perf_counter() - t0
    # brecha 2-3: la iterativa registra solo el final; se mide el tiempo hasta cada paso
    sol, cuenta, seg, pasos = run_iterative(inst, inc, c["lb"], LIMITE)
    mejoras = [] if pasos == 0 else [(round(seg, 3), max(sol))]
    return "", (sol if pasos else None), mejoras, time.perf_counter() - t0


def resumen(c, variante, estado, sol, mejoras, seg, inst):
    fila = {k: c[k] for k in ("conjunto", "sub", "n", "family", "instance", "lb", "ub", "clase")}
    if sol is not None:
        inst.validate(sol, max(sol))
        assert max(sol) < c["ub"]
    mejor = c["ub"] if sol is None else max(sol)
    t_lb = next((t for t, u in mejoras if u <= c["lb"]), None)
    fila.update(variante=variante, estado=estado, mejor_ub=mejor, llega_lb=mejor <= c["lb"],
                t_lb=t_lb, segundos=round(seg, 2), mejoras=json.dumps(mejoras),
                **{f"lb_{k}s": t_lb is not None and t_lb <= k for k in CORTES})
    if mejor <= c["lb"]:
        d = AQUI / "soluciones"; d.mkdir(exist_ok=True)
        (d / f"{variante}_{c['sub']}_{c['family']}_{c['instance']}.json").write_text(json.dumps(sol))
    print(fila, flush=True)
    return fila


def correr_c(c):
    inst, inc = cargar(c)
    estado, sol, mejoras, seg = control(inst, inc, c)
    if sol is not None and mejoras and mejoras[-1][1] != max(sol):
        mejoras.append((mejoras[-1][0], max(sol)))
    return [resumen(c, "C", estado, sol, mejoras, seg, inst)]


def correr_v(c):
    inst, inc = cargar(c)
    out = []
    for variante, prox in (("V1", False), ("V2", True)):
        estado, cb, seg = vaciar(inst, inc, c["lb"], prox)
        sol = cb.mejor_sol if cb.mejor_ub is not None and cb.mejor_ub < c["ub"] else None
        mejoras = [(t, u) for t, u in cb.mejoras if u < c["ub"]]
        out.append(resumen(c, variante, estado, sol, mejoras, seg, inst))
    return out


def main():
    global LIMITE
    ap = argparse.ArgumentParser()
    ap.add_argument("--fase", choices=("C", "V"), required=True)
    ap.add_argument("--procesos", type=int, default=2)
    ap.add_argument("--solo", type=int)
    ap.add_argument("--limite", type=float, default=LIMITE)
    ap.add_argument("--salida", type=Path)
    a = ap.parse_args()
    LIMITE = a.limite
    lista = casos()
    if a.solo:
        lista = lista[:a.solo]
    print(f"fase {a.fase}: {len(lista)} casos, límite {LIMITE} s", flush=True)
    f = correr_c if a.fase == "C" else correr_v
    with ProcessPoolExecutor(a.procesos, initializer=_init, initargs=(LIMITE,)) as ex:
        filas = [r for rs in ex.map(f, lista) for r in rs]
    salida = a.salida or AQUI / f"resultados_{a.fase}.csv"
    with open(salida, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(filas[0])); w.writeheader(); w.writerows(filas)
    print("FIN:", len(filas), "filas;", {v: sum(r["llega_lb"] for r in filas if r["variante"] == v)
                                       for v in sorted({r["variante"] for r in filas})}, "llegan a la LB", flush=True)


def _init(limite):
    global LIMITE
    LIMITE = limite


if __name__ == "__main__":
    main()
