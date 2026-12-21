"""Selección de pares para el diagnóstico de brecha ≥ 4 (PROTOCOLO.md).

Del cribado de 3.150 pares toma los que tienen brecha ≥ 4 en el punto de
reparación. Excluye los usados en el primer diseño (Medicion/diseno) y las listas
de diseño y evaluación de Brecha 4-6. Sortea 7 por estrato
(familia × banda de brecha: 4–9, 10–29, ≥30) con random.Random(20261221).

Uso: python -I seleccionar.py   (escribe lista.csv)
"""
import csv
import random
from pathlib import Path

AQUI = Path(__file__).resolve().parent
BPP = AQUI.parent
POR_ESTRATO = 7
SEMILLA = 20261221


def banda(g):
    return "4-9" if g < 10 else "10-29" if g < 30 else "30+"


usados = set()
for f in (BPP / "Medicion/diseno/lista_diseno.csv", BPP / "Brecha 4-6/lista_diseno_brecha46.csv",
          BPP / "Brecha 4-6/lista_evaluacion_brecha46.csv"):
    for r in csv.DictReader(open(f, encoding="utf-8")):
        usados.add((r["instance"], r["family"]))

estratos = {}
for r in csv.DictReader(open(BPP / "Cribado brecha 1/cribado_completo.csv", encoding="utf-8")):
    g = int(r["gap_init"])
    if g >= 4 and (r["instance"], r["family"]) not in usados:
        estratos.setdefault((r["family"], banda(g)), []).append(r)

rng = random.Random(SEMILLA)
filas = []
for clave in sorted(estratos):
    grupo = sorted(estratos[clave], key=lambda r: (int(r["n"]), int(r["instance"].rsplit("_", 1)[1])))
    for r in rng.sample(grupo, POR_ESTRATO):
        filas.append(dict(n=r["n"], family=r["family"], instance=r["instance"], banda=clave[1],
                          lb_init=r["lb_init"], ub_init=r["ub_init"], gap_init=r["gap_init"]))

with open(AQUI / "lista.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(filas[0]))
    w.writeheader()
    w.writerows(filas)
print(len(filas), "pares")
