import sys, csv, time; from concurrent.futures import ProcessPoolExecutor
sys.path[:0] = [".", "../sondas"]
from comun import leer_instancia, leer_grafo
from cota_emp import Cota
from cota_lp import LP
import numpy as np
def uno(r):
    n = int(r['n']); C, w = leer_instancia(n, r['instance']); c = Cota(w, C, leer_grafo(r['family'], n, r['instance'])); e = c.M(np.arange(n)); l = LP(c); v = l.resolver(20)
    return r['instance'][11:], r['family'][-2:], "chicos", len(l.P), "emp", e, "lp", v, round(l.best, 2), "z", round(l.z, 2), "ub", r['upper'], "orig_lb", r['lower'], "it", l.it, "t", round(l.t, 1)
if __name__ == "__main__":
    R = [r for r in csv.DictReader(open("../../Items grandes integrados/resultados.csv")) if r['arm'] == 'ventanas' and r['n'] in sys.argv[1:]]
    with ProcessPoolExecutor(8) as e:
        for x in e.map(uno, R): print(*x)
