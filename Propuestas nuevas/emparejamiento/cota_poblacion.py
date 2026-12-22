"""Cota por emparejamiento (sin propagar) en todos los pares del regimen M (n/LB0 < 2,5)."""
import sys, csv, time
from multiprocessing import Pool
sys.path[:0] = [".", "../sondas"]
import numpy as np
from comun import pares, leer_instancia, leer_grafo
from cota_l2_fn import L2
from cota_emp import Cota
def uno(r):
    n = int(r['n']); C, w = leer_instancia(n, r['instance']); arcs = leer_grafo(r['family'], n, r['instance'])
    t = time.time(); c = Cota(w, C, arcs); t1 = time.time(); m = c.M(np.arange(n))
    return dict(n=n, inst=r['instance'], fam=r['family'][-2:], lb0=int(r['lb_init']), ub0=int(r['ub_init']), l2=L2(w, C), emp=m, t_cierre=round(t1 - t, 2), t_emp=round(time.time() - t1, 2))
if __name__ == "__main__":
    k, K = int(sys.argv[1]), int(sys.argv[2])
    P = [r for r in pares() if int(r['n']) / int(r['lb_init']) < 2.5][k::K]
    out = []; t0 = time.time()
    with open(f"pob_{k}.csv", "w", newline="", encoding="utf-8") as fh:
        for r in P:
            f = uno(r)
            if not out: wr = csv.DictWriter(fh, f.keys()); wr.writeheader()
            wr.writerow(f); fh.flush(); out.append(f)
            if time.time() - t0 > 90: print("corte por tiempo", k, len(out), len(P)); break
