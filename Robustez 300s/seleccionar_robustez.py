"""Pares para la prueba de robustez a 300 s.

Población: los pares de las dos evaluaciones confirmatorias en que el PrecPack
original NO certificó a 75 s (en los demás, los dos brazos ya certificaron, y
como la inicialización dura min(3, 0,1·T) = 3 s con ambos límites, sus primeros
75 s no cambian).

  * Evaluación con brecha 1 (Cribado brecha 1): método = guided.
  * Evaluación con brecha 2-3 (Brecha 2-3): método = iterativa.

Cada par se marca "decisivo" (el método certificó a 75 s y el original no) o
"ninguno" (ninguno certificó). No hay sorteo: entran todos.
"""
from pathlib import Path
import csv, hashlib, sys
from collections import defaultdict, Counter

sys.stdout.reconfigure(encoding="utf-8")
AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent
FUENTES = (("brecha1", RAIZ / "Cribado brecha 1/resultados_evaluacion_brecha1.csv", "guided"),
           ("brecha23", RAIZ / "Brecha 2-3/resultados_evaluacion_brecha23.csv", "iterativa"))
filas = []
for conjunto, ruta, metodo in FUENTES:
    p = defaultdict(dict)
    for r in csv.DictReader(open(ruta, encoding="utf-8")):
        p[(r["instance"], r["family"])][r["arm"]] = r
    for (inst, fam), d in sorted(p.items()):
        if d["baseline"]["status"] == "OPTIMAL":
            continue
        filas.append(dict(conjunto=conjunto, n=d["baseline"]["n"], family=fam, instance=inst,
                          metodo=metodo,
                          clase75="decisivo" if d[metodo]["status"] == "OPTIMAL" else "ninguno",
                          metodo_s75=d[metodo]["solver_s"]))
with open(AQUI / "lista_robustez.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(filas[0])); w.writeheader(); w.writerows(filas)
print(Counter((r["conjunto"], r["clase75"]) for r in filas), len(filas))
print("SHA-256", hashlib.sha256((AQUI / "lista_robustez.csv").read_bytes()).hexdigest())
