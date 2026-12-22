"""Cota propagada en los 25 pares de items grandes del diagnostico de brecha >= 4."""
import sys, csv, time
from pathlib import Path
from multiprocessing import Pool
sys.path[:0] = [".", "../sondas"]
from comun import leer_instancia, leer_grafo
from cota_l2_fn import L2
from cota_emp import Cota
F = [r for r in csv.DictReader(open("../../Diagnostico brecha 4+/resultados.csv", encoding="utf-8"))]
def uno(r):
    n = int(r['n']); C, w = leer_instancia(n, r['instance'])
    if sum(2 * x > C for x in w) < .3 * n: return None
    arcs = leer_grafo(r['family'], n, r['instance']); f = dict(n=n, inst=r['instance'], fam=r['family'][-2:], lb0=int(r['lb_init']), l2=L2(w, C), lb600=int(r['lb1']), ub=min(int(x) for x in (r['ub1'], r['ub2']) if x))
    t = time.time(); c = Cota(w, C, arcs); f['emp'] = c.M(__import__('numpy').arange(n)); f['t_emp'] = round(time.time() - t, 1)
    c.ventanas(); f['prop'] = c.global_(base=max(f['emp'], f['l2'])); f['t_prop'] = round(time.time() - t, 1)
    f['destr'] = c.destructiva(max(f['prop'], f['lb0'])); f['t_destr'] = round(time.time() - t, 1)
    return f
if __name__ == "__main__":
    out = []
    with Pool(6) as p:
        for f in p.imap_unordered(uno, F):
            if f: out.append(f); print(*f.values(), sep="\t", flush=True)
    w = csv.DictWriter(open("cotas_25.csv", "w", newline="", encoding="utf-8"), out[0].keys()); w.writeheader(); w.writerows(out)
    print("n", len(out), "invalidas (> UB):", sum(f['destr'] > f['ub'] for f in out), "| destr >,=,< LB600:", *[sum((f['destr'] > f['lb600']) - (f['destr'] < f['lb600']) == s for f in out) for s in (1, 0, -1)])
