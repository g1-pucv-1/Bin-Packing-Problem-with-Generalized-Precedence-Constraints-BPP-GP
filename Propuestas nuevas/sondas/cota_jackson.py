"""Cota 'grandes en una maquina': items con w > C/2 ocupan posiciones distintas.
Cabeza r_i y cola q_i por caminos con desfases t_ij; 1|r,q,p=1|Cmax exacto por Jackson."""
import heapq, collections, statistics as st, sys, csv
from comun import pares, leer_instancia, leer_grafo
def topo(n, arcs):
    suc = [[] for _ in range(n)]; pre = [[] for _ in range(n)]; deg = [0]*n
    for i, j, t in arcs: suc[i].append((j, t)); pre[j].append((i, t)); deg[j] += 1
    q = [i for i in range(n) if deg[i] == 0]; order = []
    while q:
        i = q.pop(); order.append(i)
        for j, _ in suc[i]:
            deg[j] -= 1
            if deg[j] == 0: q.append(j)
    return order, suc, pre
def jackson(jobs):  # jobs: (r, q) unit times, posiciones desde 1; devuelve makespan + cola
    jobs = sorted(jobs); h = []; k = 0; t = 0; best = 0
    while k < len(jobs) or h:
        if not h: t = max(t, jobs[k][0])
        while k < len(jobs) and jobs[k][0] <= t:
            heapq.heappush(h, -jobs[k][1]); k += 1
        q = -heapq.heappop(h); best = max(best, t + q); t += 1
    return best
out = []
for r in pares():
    n, lb, ub = int(r['n']), int(r['lb_init']), int(r['ub_init'])
    C, w = leer_instancia(n, r['instance']); arcs = leer_grafo(r['family'], n, r['instance'])
    order, suc, pre = topo(n, arcs)
    head = [1]*n
    for i in order:
        for j, t in suc[i]: head[j] = max(head[j], head[i] + t)
    tail = [1]*n   # posiciones ocupadas desde la de i hasta el final (incluida)
    for i in reversed(order):
        for j, t in suc[i]: tail[i] = max(tail[i], tail[j] + t)
    for frac in (2,):
        S = [i for i in range(n) if frac * w[i] > C]
        b = jackson([(head[i], tail[i] - 1) for i in S]) if S else 0
    out.append(dict(fam=r['family'][-2:], n=n, ipb=n/lb, lb=lb, ub=ub, gap=ub-lb, jack=b, big=len(S)))
w = csv.DictWriter(open("cota_jackson.csv", "w", newline=""), fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
for fam in ('01', '03'):
    for name, cond in (("<2.5 it/pos", lambda o: o['ipb'] < 2.5), (">=2.5 it/pos", lambda o: o['ipb'] >= 2.5)):
        g = [o for o in out if o['fam'] == fam and cond(o) and o['gap'] >= 4]
        if not g: continue
        d = [o['jack'] - o['lb'] for o in g]
        print(fam, name, "gap>=4:", len(g), "| jack-lb med", st.median(d), "max", max(d), "| sube LB en", sum(x > 0 for x in d),
              "| cierra brecha en", sum(o['jack'] >= o['ub'] for o in g), "| frac de brecha cerrada med", round(st.median(max(0, o['jack']-o['lb'])/o['gap'] for o in g), 3))
