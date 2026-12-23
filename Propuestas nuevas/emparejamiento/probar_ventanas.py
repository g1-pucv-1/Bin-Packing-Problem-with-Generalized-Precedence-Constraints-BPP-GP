"""Haz + ventanas en los 47 pares (25 del diagnostico y 22 de diseno). Uso: probar_ventanas.py seg seg_haz Lmax ancho_ventana azar semilla salida [procesos]"""
import sys, csv, subprocess, json, os
from concurrent.futures import ThreadPoolExecutor
sys.path[:0] = [".", "../sondas"]
from comun import leer_instancia, leer_grafo
seg, segh, Lm, anv, azar, sem, sal = sys.argv[1:8]; np_ = int(sys.argv[8]) if len(sys.argv) > 8 else 4
P = [(r['inst'], r['fam'], int(r['n']), max(int(r['lb_emp']), int(r['lb600'])), int(r['ub600']), 'diag') for r in csv.DictReader(open('haz_25_8s.csv'))]
P += [(r['inst'], r['fam'], int(r['n']), max(int(r['lb_emp']), int(r['pp_lb75'])), int(r['pp_ub75']), 'dis') for r in csv.DictReader(open('haz_diseno_8s.csv'))]
if os.environ.get('GRUPO'): P = [p for p in P if p[5] == os.environ['GRUPO']]
def uno(p):
    x, fam, n, lb, ub, g = p; C, w = leer_instancia(n, x); arcs = leer_grafo('separation-' + fam, n, x)
    ent = f"{n} {C} {len(arcs)}\n{' '.join(map(str, w))}\n" + "\n".join("%d %d %d" % a for a in arcs) + f"\n{lb} {seg} {sem} 4 {segh} {Lm} {anv} {azar}\n"
    o = subprocess.run(["./ventanas.exe"], input=ent, capture_output=True, text=True).stdout.split("\n")
    H, tm, wm, tt, H0, pr, co, me = o[0].split(); pos = list(map(int, o[1].split())); c = {}
    for i, k in enumerate(pos): c[k] = c.get(k, 0) + w[i]
    assert len(pos) == n and min(pos) >= 1 and max(pos) == int(H) and max(c.values()) <= C and all(pos[j] - pos[i] >= t for i, j, t in arcs)
    if os.environ.get('POS'): json.dump(pos, open(f"{os.environ['POS']}/{x}_{fam}.json", 'w'))
    return dict(grupo=g, inst=x, fam=fam, n=n, lb=lb, ub_pp=ub, haz=int(H0), H=int(H), t=tm, vent=pr, comp=co, meseta=me)
with ThreadPoolExecutor(np_) as e: R = list(e.map(uno, P))
w = csv.DictWriter(open(sal, "w", newline=""), R[0].keys()); w.writeheader(); w.writerows(R)
b = sorted(r['H'] - r['lb'] for r in R)
print(sal, "| brecha mediana", b[len(b)//2], "suma", sum(b), "| cierran", sum(x == 0 for x in b), "a 1:", sum(x == 1 for x in b), "| comp. por par", sum(int(r['comp']) for r in R) / len(R), "ventanas", sum(int(r['vent']) for r in R) // len(R), "meseta", sum(int(r['meseta']) for r in R) // len(R))
