import csv,random,shutil,sys
from collections import Counter
from pathlib import Path
R=Path("C:/Users/ignac/Documents/Codex/2026-12-11/ne/work/PrecPack"); S=Path(__file__).parent; D=S/"repo"
P=[r for r in csv.DictReader(open("Mecanismo CP-SAT/poblacion.csv",encoding="utf-8")) if r["family"]=="separation-03"]
# ¿los desfases originales comparten flujo entre archivos?
def sec(n,k): return [int(l.split()[2]) for l in open(R/f"data/bpp-gp-graphs/separation-03/n_{n:04d}/instance_n={n}_{k}.graph") if len(l.split())==3]
for n in (500,750,1000):
    q=[sec(n,k) for k in range(1,526,10)]; m=min(map(len,q)); c=[max(Counter(x[i] for x in q).values())/len(q) for i in range(min(m,300))]
    print(n,"arcos min",m,"| frecuencia maxima media por posicion entre archivos (independientes ~0.35):",round(sum(c)/len(c),3),"| pares con prefijo de 20 igual:",sum(q[i][:20]==q[j][:20] for i in range(len(q)) for j in range(i)))
L=random.Random(20261299).sample(P,100); g=random.Random(20261298); F=[]
for r in L:
    n=int(r["n"]);x=r["instance"]; a=R/f"data/instances/otto/n_{n:04d}/{x}.txt"; b=R/f"data/bpp-gp-graphs/separation-03/n_{n:04d}/{x}.graph"
    for o in (a,b): (D/o.relative_to(R)).parent.mkdir(parents=True,exist_ok=True)
    shutil.copy(a,D/a.relative_to(R)); o=[]
    for l in open(b):
        t=l.split(); o.append(f"{t[0]} {t[1]} {g.randrange(4)}" if len(t)==3 else l.rstrip("\n"))
    (D/b.relative_to(R)).write_text("\n".join(o)+"\n",newline="\n"); F.append(dict(n=n,family="separation-03",instance=x))
w=csv.DictWriter(open(S/"lista.csv","w",newline="",encoding="utf-8"),F[0].keys());w.writeheader();w.writerows(F)
