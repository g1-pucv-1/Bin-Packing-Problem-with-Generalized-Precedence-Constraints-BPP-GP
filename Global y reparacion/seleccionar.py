"""Sorteo de 40 pares 0-3 de items chicos (n/LB >= 2,5) con brecha >= 4, sin usar (PROTOCOLO.md).
20 con brecha 4-9 y 20 con brecha >= 10. Uso: python -I seleccionar.py"""
import csv, random
from pathlib import Path
A = Path(__file__).resolve().parent; B = A.parent
leer = lambda f: list(csv.DictReader(open(f, encoding="utf-8-sig")))
usados = set()
for f in ("Medicion/diseno/lista_diseno.csv", "Brecha 4-6/lista_diseno_brecha46.csv", "Brecha 4-6/lista_evaluacion_brecha46.csv",
          "Diagnostico brecha 4+/lista.csv", "Evaluacion reservada/instancias_reservadas.csv"):
    usados |= {r["instance"] for r in leer(B / f)}      # por instancia base, en cualquiera de las dos familias
grupos = {"4-9": [], "10+": []}; total = 0
for r in leer(B / "Familia 0-1/estructura_pares.csv"):
    g = int(r["gap_init"])
    if r["family"] == "separation-03" and g >= 4 and int(r["n"]) / int(r["lb_init"]) >= 2.5:
        total += 1
        if r["instance"] not in usados: grupos["4-9" if g < 10 else "10+"].append(r)
rng = random.Random(20261222); filas = []
for b in ("4-9", "10+"):
    G = sorted(grupos[b], key=lambda r: (int(r["n"]), int(r["instance"].rsplit("_", 1)[1])))
    filas += [dict(n=r["n"], family=r["family"], instance=r["instance"], banda=b, lb_init=r["lb_init"], ub_init=r["ub_init"], gap_init=r["gap_init"]) for r in rng.sample(G, 20)]
with open(A / "lista.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, filas[0].keys()); w.writeheader(); w.writerows(filas)
print("poblacion", total, "sin usar", {k: len(v) for k, v in grupos.items()}, "sorteados", len(filas))
