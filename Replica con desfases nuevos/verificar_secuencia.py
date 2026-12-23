from pathlib import Path
R=Path("C:/Users/ignac/Documents/Codex/2026-12-11/ne/work/PrecPack/data/bpp-gp-graphs"); M={}
for fam in("separation-01","separation-03"):
    for n in(250,500,750,1000):
        q={f.name:[int(t[2]) for l in open(f) if len(t:=l.split())==3] for f in (R/fam/f"n_{n:04d}").glob("*.graph")}
        m=max(q.values(),key=len); M[fam,n]=m; print(fam,n,"archivos",len(q),"prefijo exacto de una sola secuencia:",sum(v==m[:len(v)] for v in q.values()),"largo",min(map(len,q.values())),len(m))
for fam in("separation-01","separation-03"):
    for a,b in((250,500),(500,750),(750,1000)):
        x,y=M[fam,a],M[fam,b];k=min(len(x),len(y));print(fam,a,b,"coinciden",round(sum(u==v for u,v in zip(x,y))/k,3))
