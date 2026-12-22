import csv, math, statistics as st
from comun import pares, leer_instancia
def L2(w, C):
    best = math.ceil(sum(w)/C)
    for a in sorted(set([0] + [x for x in w if 2*x <= C])):
        J1 = [x for x in w if x > C - a]; J2 = [x for x in w if C/2 < x <= C - a]; J3 = [x for x in w if a <= x <= C/2]
        best = max(best, len(J1) + len(J2) + max(0, math.ceil((sum(J3) - (len(J2)*C - sum(J2))) / C)))
    return best
out = []
for r in pares():
    n, lb, ub = int(r['n']), int(r['lb_init']), int(r['ub_init'])
    C, w = leer_instancia(n, r['instance'])
    out.append(dict(fam=r['family'][-2:], n=n, inst=r['instance'], ipb=n/lb, lb=lb, ub=ub, gap=ub-lb, l2=L2(w, C)))
csv.DictWriter(f := open("cota_l2.csv", "w", newline=""), fieldnames=list(out[0])).writeheader(); csv.DictWriter(f, fieldnames=list(out[0])).writerows(out); f.close()
for fam in ('01', '03'):
  for nm, c in (("<2.5", lambda o: o['ipb'] < 2.5), (">=2.5", lambda o: o['ipb'] >= 2.5)):
    for gb, gc in (("gap0", lambda o: o['gap'] == 0), ("gap1-3", lambda o: 1 <= o['gap'] <= 3), ("gap4+", lambda o: o['gap'] >= 4)):
        g = [o for o in out if o['fam'] == fam and c(o) and gc(o)]
        if not g: continue
        d = [o['l2'] - o['lb'] for o in g]
        print(fam, nm, gb, len(g), "| L2>LB en", sum(x > 0 for x in d), "| L2-LB med", st.median(d), "max", max(d),
              "| L2=UB (certifica)", sum(o['l2'] >= o['ub'] for o in g), "| brecha restante med", st.median(o['ub'] - max(o['lb'], o['l2']) for o in g))
