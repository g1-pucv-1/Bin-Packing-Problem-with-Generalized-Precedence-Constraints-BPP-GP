import sys, csv; from concurrent.futures import ProcessPoolExecutor
sys.path[:0] = [".", "../sondas"]
from comun import leer_instancia, leer_grafo
from cota_emp import Cota
from cota_masa import Masa
import numpy as np
def uno(r):
    n = int(r['n']); C, w = leer_instancia(n, r['instance']); c = Cota(w, C, leer_grafo(r['family'], n, r['instance'])); e = max(int(r['cota']), c.M(np.arange(n))); m = Masa(c); v = m.resolver(float(sys.argv[1])); assert v <= int(r['upper']), ("INVALIDA", r['instance'], v, r['upper'])
    return r['instance'][11:], r['family'][-2:], "emp", e, "lp", m.lp0, "prop", m.tras_prop, "masa", v, "orig_lb", ORI[r['instance'], r['family']], "ub", int(r['upper']), "t", round(m.t, 1), "lps", len(m.vistos)
A = list(csv.DictReader(open("../../Items grandes integrados/resultados.csv"))); ORI = {(r['instance'], r['family']): int(r['lower']) for r in A if r['arm'] == 'original'}
if __name__ == "__main__":
    with ProcessPoolExecutor(8) as e: R = list(e.map(uno, [r for r in A if r['arm'] == 'ventanas' and r['n'] in sys.argv[2:]]))
    w = csv.writer(open("cota_masa_48.csv", "w", newline="", encoding="utf-8")); w.writerow(["inst", "fam", "emp", "lp", "tras_propagar", "masa", "lb_precpack_75s", "ub_ventanas", "seg", "lps"]); w.writerows([x[0], x[1], *x[3::2]] for x in R)
    for x in R: print(*x)
    print("masa > emp", sum(x[9] > x[3] for x in R), "masa > lp", sum(x[9] > x[5] for x in R), "masa vs PrecPack 75 s <,=,>", [sum((x[9] > x[11]) - (x[9] < x[11]) == s for x in R) for s in (-1, 0, 1)], "de", len(R))
