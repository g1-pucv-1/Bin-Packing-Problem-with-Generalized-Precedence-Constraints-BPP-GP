"""96 pares nuevos: 16 por familia y tamano, bases distintas, sin las bases de ajuste, comprobacion ni del experimento 35."""
import csv, random
from pathlib import Path
A = Path(__file__).resolve().parent; B = A.parent; E = B / "Propuestas nuevas/emparejamiento"; leer = lambda f: list(csv.DictReader(open(f, encoding="utf-8")))
P = [r for r in leer(E / "cota_poblacion.csv") if int(r["ub0"]) - int(r["lb0"]) >= 4]; en = {(r["inst"], r["fam"]) for r in P}
usadas = {r["inst"] for f in ("haz_25_8s.csv", "haz_diseno_8s.csv") for r in leer(E / f)} | {r["instance"] for r in leer(B / "Items grandes integrados/lista.csv")}
rng = random.Random(20261224); L = []; print(len(usadas), "bases excluidas;", sum(r["inst"] not in usadas for r in P), "pares disponibles")
for n in ("500", "750", "1000"):
    b = sorted({r["inst"] for r in P if r["n"] == n and r["inst"] not in usadas}); rng.shuffle(b)
    for fam in ("01", "03"):
        s = [x for x in b if (x, fam) in en][:16]; b = [x for x in b if x not in s]; assert len(s) == 16; L += [dict(n=n, family="separation-" + fam, instance=x) for x in s]
rng.shuffle(L); L = [dict(r, sample_rank=k) for k, r in enumerate(L)]; assert len({r["instance"] for r in L}) == 96 and not usadas & {r["instance"] for r in L}
w = csv.DictWriter(open(A / "lista.csv", "w", newline="", encoding="utf-8"), L[0].keys()); w.writeheader(); w.writerows(L); print(len(L), "pares en lista.csv")
