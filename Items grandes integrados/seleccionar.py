"""48 pares: 8 por familia y tamano, bases distintas entre si y ninguna de las 47 parejas de ajuste y comprobacion (se excluye la base en las dos familias)."""
import csv, random
from pathlib import Path
A = Path(__file__).resolve().parent; E = A.parent / "Propuestas nuevas/emparejamiento"; leer = lambda f: list(csv.DictReader(open(f, encoding="utf-8")))
P = [r for r in leer(E / "cota_poblacion.csv") if int(r["ub0"]) - int(r["lb0"]) >= 4]
usadas = {r["inst"] for f in ("haz_25_8s.csv", "haz_diseno_8s.csv") for r in leer(E / f)}; rng = random.Random(20261223); L = []
print(len(P), "pares del regimen con brecha >= 4;", len(usadas), "bases excluidas;", sum(r["inst"] not in usadas for r in P), "pares disponibles")
for n in ("500", "750", "1000"):
    b = sorted({r["inst"] for r in P if r["n"] == n and r["inst"] not in usadas}); rng.shuffle(b); en = {(r["inst"], r["fam"]) for r in P}
    for fam in ("01", "03"):
        s = [x for x in b if (x, fam) in en][:8]; b = [x for x in b if x not in s]; assert len(s) == 8
        L += [dict(n=n, family="separation-" + fam, instance=x) for x in s]
rng.shuffle(L); L = [dict(r, sample_rank=k) for k, r in enumerate(L)]; assert len({r["instance"] for r in L}) == 48
w = csv.DictWriter(open(A / "lista.csv", "w", newline="", encoding="utf-8"), L[0].keys()); w.writeheader(); w.writerows(L); print(len(L), "pares en lista.csv")
