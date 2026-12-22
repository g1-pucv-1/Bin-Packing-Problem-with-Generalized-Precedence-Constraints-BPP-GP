"""Evaluacion integrada en PrecPack, 75 s, 24 GiB, 1 hilo (PROTOCOLO.md). Brazos:
  baseline  PrecPack original
  global    si brecha >= 4 y n/LB >= 6 en el punto de reparacion: CP-SAT global sin pista, hasta 5 s
  haz       misma regla y mismo tope; busqueda en haz, sin CP-SAT
El tiempo de ambos metodos cuenta dentro de los 75 s. Reanudable (telemetry.json).
Uso: python -I ejecutar.py --lista lista.csv --work corridas --results resultados.csv --cores 0 2 4 6"""
import sys, csv, random, argparse, subprocess, time, multiprocessing as mp
from collections import Counter
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor, as_completed
A = Path(__file__).resolve().parent; B = A.parent
sys.path[:0] = [str(B / "Global y reparacion"), str(B / "Fase B seguimiento")]
from comun import EXE, REPO
import ejecutar_fase2 as f2
from ejecutar_b3 import original
from metodo import global_min
from evaluar_75 import SEED, init_worker, save
BRAZOS = ("baseline", "global", "haz"); TOPE = 5.0
HAZ = B / "Propuestas nuevas/emparejamiento/haz.exe"


def aplica(n, lb, ub): return ub - lb >= 4 and n / lb >= 6


def reparar(arm, I, bins, lb, budget, rango):
    t0 = time.perf_counter(); n = len(bins)
    if not aplica(n, lb, max(bins)): return list(bins), Counter(NO_APLICA=1), 0.0, 0
    if arm == "global":
        sol, est, _ = global_min(I, bins, lb, budget, pista=False)
    else:
        e = f"{n} {I.capacity} {len(I.arcs)}\n{' '.join(map(str, I.weights))}\n" + "\n".join("%d %d %d" % tuple(a) for a in I.arcs)
        o = subprocess.run([str(HAZ)], input=e + f"\n{lb} {max(0.1, budget - (time.perf_counter() - t0)):.2f} 1 1\n", capture_output=True, text=True, check=True).stdout.split("\n")
        p = list(map(int, o[1].split())); est = "HAZ"; sol = p if p and max(p) < max(bins) else list(bins)
    return sol, Counter({est: 1}), time.perf_counter() - t0, int(max(sol) < max(bins))


f2.reparar = reparar; f2.PRESUPUESTO = TOPE


def caso(a, n, fam, x, k):
    br = list(BRAZOS); random.Random(SEED + k).shuffle(br); R = []
    for b in br:
        r = original(a, n, fam, x, k) if b == "baseline" else f2.solve(a, n, fam, x, b, k); R.append(r)
        print(x, fam, b, f"{r['lower']}..{r['upper']}", r["status"], round(r["solver_s"], 1), "s | punto", r["hook_lb"], r["hook_ub"], "->", r["repair_ub"], round(r["repair_s"], 2), "s", r["statuses"], flush=True)
    return R


def main():
    ap = argparse.ArgumentParser(); [ap.add_argument(o, type=Path, required=True) for o in ("--lista", "--work", "--results")]
    ap.add_argument("--cores", type=int, nargs="+", required=True); ap.add_argument("--limite", type=float, default=75); a = ap.parse_args(); a.work = a.work.resolve()
    a.repo, a.exe = REPO, EXE.resolve(); L = list(csv.DictReader(open(a.lista, encoding="utf-8"))); ctx = mp.get_context("spawn"); q = ctx.Queue(); T, mal = [], 0
    for c in a.cores: q.put(c)
    with ProcessPoolExecutor(len(a.cores), mp_context=ctx, initializer=init_worker, initargs=(q,)) as ex:
        fu = {ex.submit(caso, a, int(r["n"]), r["family"], r["instance"], int(r["sample_rank"])): r for r in L}
        for f in as_completed(fu):
            try: T.extend(f.result())
            except Exception as e: mal += 1; print("FALLA", fu[f]["instance"], fu[f]["family"], repr(e), flush=True)
            if T: save(sorted(T, key=lambda r: (r["family"], r["n"], r["instance"], r["arm"])), a.results)
    print("FIN:", len(T), "corridas,", mal, "pares con falla", flush=True)


if __name__ == "__main__": main()
