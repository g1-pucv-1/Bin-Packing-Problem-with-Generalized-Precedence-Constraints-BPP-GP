"""Haz (1 hilo, <seg> s) en los 25 pares; LB = cota por emparejamiento. Uso: probar_haz.py seg ancho salida"""
import sys, csv, subprocess, json, os
os.makedirs('soluciones', exist_ok=True)
from concurrent.futures import ThreadPoolExecutor
sys.path[:0] = [".", "../sondas"]
from comun import leer_instancia, leer_grafo
from cota_l2_fn import L2
seg, w0, sal = sys.argv[1:4]
EMP = {}
import glob
for g in glob.glob("cota_poblacion.csv"):
    for r in csv.DictReader(open(g, encoding="utf-8")): EMP[r['inst'], r['fam']] = int(r['emp'])
def validar(pos, w, C, arcs):
    c = {}
    for i, k in enumerate(pos): c[k] = c.get(k, 0) + w[i]
    assert min(pos) >= 1 and max(c.values()) <= C and all(pos[j] - pos[i] >= t for i, j, t in arcs)
def uno(r):
    n = int(r['n']); C, w = leer_instancia(n, r['instance'])
    if sum(2 * x > C for x in w) < .3 * n: return None
    arcs = leer_grafo(r['family'], n, r['instance']); fam = r['family'][-2:]
    lb = max(int(r['lb_init']), L2(w, C), EMP.get((r['instance'], fam), 0))
    ent = f"{n} {C} {len(arcs)}\n{' '.join(map(str, w))}\n" + "\n".join("%d %d %d" % a for a in arcs) + f"\n{lb} {seg} 1 {w0}\n"
    o = subprocess.run(["./haz.exe"], input=ent, capture_output=True, text=True).stdout.split("\n")
    H, tm, wm, tt = o[0].split(); pos = list(map(int, o[1].split())); validar(pos, w, C, arcs); assert max(pos) == int(H)
    json.dump(pos, open(f"soluciones/{r['instance']}_{fam}.json", 'w'))
    return dict(n=n, inst=r['instance'], fam=fam, lb0=r['lb_init'], ub0=r['ub_init'], lb600=int(r['lb1']), ub600=int(r['ub1']), ub_cpsat=r['ub2'], lb_emp=lb, haz=int(H), t_mejor=tm, ancho=wm, t=tt)
with ThreadPoolExecutor(4) as p: R = [f for f in p.map(uno, csv.DictReader(open("../../Diagnostico brecha 4+/resultados.csv", encoding="utf-8"))) if f]
for f in R: print(*f.values(), sep="\t")
w = csv.DictWriter(open(sal, "w", newline="", encoding="utf-8"), R[0].keys()); w.writeheader(); w.writerows(R)
g = sorted(f['haz'] - max(f['lb_emp'], f['lb600']) for f in R); g0 = sorted(f['ub600'] - f['lb600'] for f in R)
print("haz <,=,> UB600:", *[sum((f['haz'] > f['ub600']) - (f['haz'] < f['ub600']) == s for f in R) for s in (-1, 0, 1)], "| brecha mediana", g[len(g)//2], "frente a", g0[len(g0)//2], "| cierran con lb_emp:", sum(f['haz'] == f['lb_emp'] for f in R), g)
