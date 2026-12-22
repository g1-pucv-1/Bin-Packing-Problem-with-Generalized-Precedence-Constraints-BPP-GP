"""Todos los pares sin usar con brecha >= 4 y n/LB >= 6 en el cribado, ambas familias (PROTOCOLO.md)."""
import csv, random
from pathlib import Path
A = Path(__file__).resolve().parent; B = A.parent
leer = lambda f: list(csv.DictReader(open(f, encoding="utf-8-sig")))
usados = set()
for f in ("Medicion/diseno/lista_diseno.csv", "Brecha 4-6/lista_diseno_brecha46.csv", "Brecha 4-6/lista_evaluacion_brecha46.csv",
          "Diagnostico brecha 4+/lista.csv", "Evaluacion reservada/instancias_reservadas.csv", "Global y reparacion/lista.csv"):
    usados |= {r["instance"] for r in leer(B / f)}
F = [r for r in leer(B / "Familia 0-1/estructura_pares.csv") if int(r["gap_init"]) >= 4 and int(r["n"]) / int(r["lb_init"]) >= 6 and r["instance"] not in usados]
F.sort(key=lambda r: (r["family"], int(r["n"]), int(r["instance"].rsplit("_", 1)[1]))); random.Random(20261223).shuffle(F)
with open(A / "lista.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh); w.writerow(["n", "family", "instance", "gap_init", "sample_rank"])
    for k, r in enumerate(F): w.writerow([r["n"], r["family"], r["instance"], r["gap_init"], k])
print(len(F), {f: sum(r["family"] == f for r in F) for f in ("separation-01", "separation-03")}, "instancias base", len({r["instance"] for r in F}))
