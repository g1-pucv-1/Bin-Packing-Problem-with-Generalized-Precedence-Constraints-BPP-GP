"""Pares de la fase 2 (151 de brecha 1 y 97 de brecha 2-3) en que la regla mejora la UB del cribado. Los demas se reutilizan."""
import csv
from pathlib import Path
A = Path(__file__).resolve().parent; B = A.parent; leer = lambda f: list(csv.DictReader(open(f, encoding="utf-8")))
R = {(t["family"], t["instance"]): t for t in leer(B / "Mecanismo CP-SAT/poblacion.csv")}; F = []
for ev in ("brecha1", "brecha23"):
    v = {(r["family"], r["instance"]): r for r in leer(B / f"Respuesta revision/Fase 2/resultados_fase2_{ev}.csv") if r["arm"] == "iterativa"}
    for k, r in sorted(v.items(), key=lambda x: int(x[1]["sample_rank"])):
        t = R[k]
        if int(t["regla"]) < int(t["ub"]): F.append(dict(evaluacion=ev, n=r["n"], family=k[0], instance=k[1], sample_rank=r["sample_rank"], lb=t["lb"], ub=t["ub"], regla=t["regla"]))
w = csv.DictWriter(open(A / "lista.csv", "w", newline="", encoding="utf-8"), F[0].keys()); w.writeheader(); w.writerows(F)
print(len(F), "pares; la regla llega a la LB en", sum(f["regla"] == f["lb"] for f in F))
