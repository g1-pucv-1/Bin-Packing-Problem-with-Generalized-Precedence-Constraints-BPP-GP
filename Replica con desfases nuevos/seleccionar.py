"""Todos los pares con brecha 1-3 en el cribado, sin sorteo. El rango (orden de los brazos) sale de barajar con random.Random(20261224).
Uso: python -I seleccionar.py cribado.csv lista.csv"""
import csv, random, sys
R = list(csv.DictReader(open(sys.argv[1], encoding="utf-8"))); F = sorted((r for r in R if r["gap_init"] and 1 <= int(r["gap_init"]) <= 3), key=lambda r: (int(r["n"]), int(r["instance"].rsplit("_", 1)[1]))); random.Random(20261224).shuffle(F)
S = [dict(evaluacion="brecha1" if r["gap_init"] == "1" else "brecha23", n=r["n"], family=r["family"], instance=r["instance"], sample_rank=i, lb=r["lb_init"], ub=r["ub_init"]) for i, r in enumerate(F)]
w = csv.DictWriter(open(sys.argv[2], "w", newline="", encoding="utf-8"), S[0].keys()); w.writeheader(); w.writerows(S); print(len(R), "cribados;", sum(s["evaluacion"] == "brecha1" for s in S), "con brecha 1 y", sum(s["evaluacion"] == "brecha23" for s in S), "con brecha 2-3")
