"""PrecPack con la regla de cola, sin y con reparacion (PROTOCOLO.md). 75 s, 24 GiB. En el punto de reparacion:
  regla       entrega la solucion de la regla si mejora la UB
  regla_rep   si la regla llega a la LB, la entrega; si no, reparacion iterativa guiada (0,75 s, sin cambios) desde la
              solucion de PrecPack, y entrega la mejor de las dos (la reparada si empatan)
Uso: python -I ejecutar.py --lista lista.csv --work corridas --results resultados.csv --cores 0 2 4 6"""
import sys, csv, random, argparse, time, multiprocessing as mp
from collections import Counter
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor, as_completed
A = Path(__file__).resolve().parent; B = A.parent
sys.path[:0] = [str(B / "Regla y reparacion"), str(B / "Mecanismo CP-SAT"), str(B / "Global y reparacion"), str(B / "Fase B seguimiento")]
from comun import EXE, REPO
import ejecutar_fase2 as f2
from probar import regla
from reparacion_iterativa import run_iterative
from evaluar_75 import SEED, init_worker, save
BRAZOS = ("regla", "regla_rep")


def reparar(arm, I, bins, lb, budget, rango):
    t0 = time.perf_counter(); ub = max(bins); s = regla(I); h = max(s); c = Counter({f"REGLA_{'LB' if h <= lb else 'MEJORA' if h < ub else 'NO'}": 1}); mejor = s if h < ub else list(bins)
    if arm == "regla_rep" and h > lb:
        r, est, _, pasos = run_iterative(I, bins, lb, max(0.0, budget - (time.perf_counter() - t0))); c.update(est); c["PASOS"] = pasos
        if max(r) <= max(mejor): mejor = r
    return mejor, c, time.perf_counter() - t0, int(max(mejor) < ub)


f2.reparar = reparar


def caso(a, r):
    br = list(BRAZOS); k = int(r["sample_rank"]); random.Random(SEED + k).shuffle(br); R = []
    for b in br:
        x = dict(f2.solve(a, int(r["n"]), r["family"], r["instance"], b, k), evaluacion=r["evaluacion"]); R.append(x)
        print(r["evaluacion"], r["instance"], r["family"], b, f"{x['lower']}..{x['upper']}", x["status"], round(x["solver_s"], 1), "s | punto", x["hook_lb"], x["hook_ub"], "->", x["repair_ub"], round(x["repair_s"], 2), "s", flush=True)
    return R


def main():
    ap = argparse.ArgumentParser(); [ap.add_argument(o, type=Path, required=True) for o in ("--lista", "--work", "--results")]
    ap.add_argument("--cores", type=int, nargs="+", required=True); ap.add_argument("--limite", type=float, default=75); a = ap.parse_args(); a.work = a.work.resolve()
    a.repo, a.exe = REPO, EXE.resolve(); L = list(csv.DictReader(open(a.lista, encoding="utf-8"))); ctx = mp.get_context("spawn"); q = ctx.Queue(); T, mal = [], 0
    for c in a.cores: q.put(c)
    with ProcessPoolExecutor(len(a.cores), mp_context=ctx, initializer=init_worker, initargs=(q,)) as ex:
        fu = {ex.submit(caso, a, r): r for r in L}
        for f in as_completed(fu):
            try: T.extend(f.result())
            except Exception as e: mal += 1; print("FALLA", fu[f]["instance"], fu[f]["family"], repr(e), flush=True)
            if T: save(sorted(T, key=lambda r: (r["evaluacion"], r["family"], r["n"], r["instance"], r["arm"])), a.results)
    print("FIN:", len(T), "corridas,", mal, "pares con falla", flush=True)


if __name__ == "__main__": main()
