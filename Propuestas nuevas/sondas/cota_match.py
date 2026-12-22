"""Cota por emparejamiento: sin los items 'chicos' (w <= C/3), cada posicion tiene <= 2 items.
Dos items pueden compartir posicion si caben juntos y no hay camino con desfase total >= 1 entre ellos.
LB_match = (n - |chicos|) - nu(G).  Se compara con LB del gancho, L2 y UB."""
import sys, csv, time, random, statistics as st
sys.path.insert(0, "C:/Users/ignac/Documents/Codex/2026-12-11/ne/work/pydeps")
import networkx as nx
import numpy as np
from comun import pares, leer_instancia, leer_grafo
from cota_l2_fn import L2
def maxlag_closure(n, arcs):
    suc = [[] for _ in range(n)]; deg = [0]*n
    for i, j, t in arcs: suc[i].append((j, t)); deg[j] += 1
    order = []; q = [i for i in range(n) if deg[i] == 0]
    while q:
        i = q.pop(); order.append(i)
        for j, _ in suc[i]:
            deg[j] -= 1
            if deg[j] == 0: q.append(j)
    D = np.full((n, n), -1, dtype=np.int16)   # D[i,j] = max desfase de i a j (-1 si no hay camino)
    for i in reversed(order):
        for j, t in suc[i]:
            np.maximum(D[i], np.where(D[j] >= 0, D[j] + t, -1).astype(np.int16), out=D[i]); D[i, j] = max(D[i, j], t)
    return D
random.seed(1)
P = [r for r in pares() if int(r['n']) / int(r['lb_init']) < 2.5 and int(r['gap_init']) >= 4 and r['n'] == '500']
random.shuffle(P)
import csv as _csv; _f = open("cota_match.csv", "w", newline=""); _w = _csv.writer(_f); _w.writerow(["inst", "fam", "lb_gancho", "l2", "match_sin_prec", "match_con_prec", "ub"])
for r in P[:int(sys.argv[1])]:
    n = 500; C, w = leer_instancia(n, r['instance']); arcs = leer_grafo(r['family'], n, r['instance'])
    t0 = time.time(); D = maxlag_closure(n, arcs)
    big = [i for i in range(n) if 3 * w[i] > C]
    G = nx.Graph(); G.add_nodes_from(big)
    for a in range(len(big)):
        i = big[a]
        for b in range(a + 1, len(big)):
            j = big[b]
            if w[i] + w[j] <= C and D[i, j] < 1 and D[j, i] < 1: G.add_edge(i, j)
    G0 = nx.Graph(); G0.add_nodes_from(big)
    G0.add_edges_from((big[a], big[b]) for a in range(len(big)) for b in range(a+1, len(big)) if w[big[a]] + w[big[b]] <= C)
    nu = len(nx.max_weight_matching(G, maxcardinality=True)); nu0 = len(nx.max_weight_matching(G0, maxcardinality=True))
    lbm = len(big) - nu; lbm0 = len(big) - nu0
    _w.writerow([r["instance"], r["family"][-2:], r["lb_init"], L2(w, C), lbm0, lbm, r["ub_init"]]); _f.flush()
    print(r["instance"], r["family"][-2:], "lb_gancho", r['lb_init'], "L2", L2(w, C), "match_sin_prec", lbm0, "match_con_prec", lbm, "ub", r['ub_init'],
          "chicos", n - len(big), "aristas", G.number_of_edges(), f"{time.time()-t0:.0f}s", flush=True)
