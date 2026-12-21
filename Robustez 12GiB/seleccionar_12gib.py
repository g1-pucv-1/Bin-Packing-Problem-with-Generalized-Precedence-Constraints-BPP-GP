"""Lista las corridas de la prueba a 300 s que agotaron la memoria (4 GiB).

Son las únicas que se repiten con 12 GiB: las demás terminaron (OPTIMAL o
TIME_LIMIT) sin tocar el tope, y PrecPack con un hilo es determinista, así que
con más memoria darían el mismo resultado salvo ruido de tiempo.
Escribe lista_12gib.csv (una fila por corrida, no por par).
"""
from pathlib import Path
import csv, sys
sys.stdout.reconfigure(encoding="utf-8")
AQUI = Path(__file__).resolve().parent
ROB = AQUI.parent / "Robustez 300s"
lista = {(r["instance"], r["family"]): r for r in csv.DictReader(open(ROB / "lista_robustez.csv", encoding="utf-8"))}
filas = []
for r in csv.DictReader(open(ROB / "resultados_robustez.csv", encoding="utf-8")):
    if r["status"] != "MEMORY_LIMIT":
        continue
    l = lista[(r["instance"], r["family"])]
    filas.append({"conjunto": l["conjunto"], "n": r["n"], "family": r["family"], "instance": r["instance"],
                  "arm": r["arm"], "sample_rank": r["sample_rank"], "clase75": l["clase75"],
                  "solver_s_4gib": r["solver_s"]})
filas.sort(key=lambda f: (f["conjunto"], f["family"], int(f["n"]), f["instance"], f["arm"]))
with open(AQUI / "lista_12gib.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(filas[0])); w.writeheader(); w.writerows(filas)
from collections import Counter
print(len(filas), "corridas:", dict(Counter(f["arm"] for f in filas)), dict(Counter(f["clase75"] for f in filas)))
