"""modo 'cerca': 4 semillas x 40 s en los pares con brecha 1-3. modo 'diseno': 22 pares de Medicion/diseno, 8 s."""
import sys, csv, json, subprocess, os
from concurrent.futures import ThreadPoolExecutor
sys.path[:0] = [".", "../sondas"]
from comun import leer_instancia, leer_grafo
from cota_l2_fn import L2
P = {(r['inst'], r['fam']): r for r in csv.DictReader(open("cota_poblacion.csv", encoding="utf-8"))}
def haz(inst, fam, n, seg, sem, w0):
    C, w = leer_instancia(n, inst); arcs = leer_grafo("separation-" + fam, n, inst); p = P[inst, fam]
    lb = max(int(p['lb0']), int(p['l2']), int(p['emp']))
    ent = f"{n} {C} {len(arcs)}\n{' '.join(map(str, w))}\n" + "\n".join("%d %d %d" % a for a in arcs) + f"\n{lb} {seg} {sem} {w0}\n"
    o = subprocess.run(["./haz.exe"], input=ent, capture_output=True, text=True).stdout.split("\n"); pos = list(map(int, o[1].split()))
    c = [0] * (max(pos) + 1)
    for i, k in enumerate(pos): c[k] += w[i]
    assert min(pos) >= 1 and max(c) <= C and all(pos[j] - pos[i] >= t for i, j, t in arcs) and max(pos) == int(o[0].split()[0])
    return lb, max(pos), o[0]
if sys.argv[1] == "cerca":
    F = [f for f in csv.DictReader(open("haz_25_8s.csv", encoding="utf-8")) if int(f['haz']) - max(int(f['lb_emp']), int(f['lb600'])) <= 3]
    T = [(f['inst'], f['fam'], int(f['n']), 40, s, 32) for f in F for s in (1, 2)]
    with ThreadPoolExecutor(6) as p:
        for t, r in zip(T, p.map(lambda t: haz(*t), T)): print(t[0], t[1], "sem", t[4], "lb", r[0], "H", r[2], flush=True)
else:
    V = {(d['inst'], d['fam']): d for d in map(json.loads, open("../sondas/emp_2s.jsonl"))}
    K = list(V)
    with ThreadPoolExecutor(4) as p: R = list(p.map(lambda k: haz(k[0], k[1], V[k]['n'], 8, 1, 4), K))
    out = [dict(inst=k[0], fam=k[1], n=V[k]['n'], pp_lb75=V[k]['pp_lb75'], pp_ub75=V[k]['pp_ub75'], heur_previa=V[k]['emp'], lb_emp=r[0], haz=r[1]) for k, r in zip(K, R)]
    for f in out: print(*f.values(), sep="\t")
    w = csv.DictWriter(open("haz_diseno_8s.csv", "w", newline="", encoding="utf-8"), out[0].keys()); w.writeheader(); w.writerows(out)
    s = lambda a, b: [sum((f[a] > f[b]) - (f[a] < f[b]) == v for f in out) for v in (-1, 0, 1)]
    med = lambda x: sorted(x)[len(x) // 2]
    print("UB haz <,=,> PrecPack75", s('haz', 'pp_ub75'), "previa", s('haz', 'heur_previa'), "| LB emp <,=,> PrecPack75", s('lb_emp', 'pp_lb75'))
    print("brecha mediana PrecPack", med([f['pp_ub75'] - f['pp_lb75'] for f in out]), "cota+haz", med([f['haz'] - f['lb_emp'] for f in out]), "combinada", sorted(f['haz'] - max(f['lb_emp'], f['pp_lb75']) for f in out))
