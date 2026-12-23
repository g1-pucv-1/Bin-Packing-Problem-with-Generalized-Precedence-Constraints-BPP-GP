"""Genera las 1.575 instancias nuevas (500, 750 y 1.000 items) en DESTINO, con la estructura de carpetas de PrecPack.
Mismos items y arcos que separation-03; cada desfase se sortea uniforme en {0,1,2,3} con una semilla propia por instancia:
random.Random("20261223-<n>-<k>"). Escribe lista_cribado.csv e imprime la huella del conjunto (nombre y contenido, en orden)."""
import csv, hashlib, random, shutil, sys
from collections import Counter
from pathlib import Path
A = Path(__file__).resolve().parent; W = Path("C:/Users/ignac/Documents/Codex/2026-12-11/ne/work"); R, D = W / "PrecPack", W / "replica_desfases"; FAM = "separation-03"
h, c, F, iguales, seqs = hashlib.sha256(), Counter(), [], 0, set()
for n in (500, 750, 1000):
    for k in range(1, 526):
        x = f"instance_n={n}_{k}"; it = Path(f"data/instances/otto/n_{n:04d}/{x}.txt"); gr = Path(f"data/bpp-gp-graphs/{FAM}/n_{n:04d}/{x}.graph"); rng = random.Random(f"20261223-{n}-{k}"); o, s = [], []
        for l in (R / gr).read_text().splitlines():
            t = l.split()
            if len(t) == 3: v = rng.randrange(4); c[v] += 1; s.append(v); iguales += v == int(t[2]); l = f"{t[0]} {t[1]} {v}"
            o.append(l)
        for p in (it, gr): (D / p).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(R / it, D / it); (D / gr).write_text("\n".join(o) + "\n", newline="\n"); seqs.add(tuple(s[:40]))
        for p in (it, gr): h.update(p.as_posix().encode()); h.update((D / p).read_bytes())
        F.append(dict(n=n, family=FAM, instance=x))
w = csv.DictWriter(open(A / "lista_cribado.csv", "w", newline="", encoding="utf-8"), F[0].keys()); w.writeheader(); w.writerows(F)
t = sum(c.values()); print(len(F), "instancias;", t, "arcos; proporciones", {k: round(v / t, 4) for k, v in sorted(c.items())}, "; iguales al original", round(iguales / t, 4), "; secuencias distintas", len(seqs)); print("huella", h.hexdigest())
if len(sys.argv) > 1: sys.exit(0 if h.hexdigest() == sys.argv[1] else "La huella no coincide")
