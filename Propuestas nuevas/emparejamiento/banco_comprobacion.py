"""Agrega a banco/ los 22 pares de comprobacion (C_*), con la cota por masa dual. No se usaron para ajustar las expulsiones."""
import csv; from concurrent.futures import ProcessPoolExecutor
from banco import *
from cota_masa import Masa
def uno(r):
    n = int(r["n"]); C, w = leer_instancia(n, r["inst"]); arcs = leer_grafo("separation-" + r["fam"], n, r["inst"]); m = Masa(Cota(w, C, arcs)); v = m.resolver(15); lb = max(v, int(r["lb_emp"]), int(r["pp_lb75"]))
    guardar(f"C_{r['inst'][11:]}_{r['fam']}", n, C, w, arcs, m.U[1], lb, int(r["pp_ub75"])); return r["inst"][11:], r["fam"], "emp", r["lb_emp"], "masa", v, "PrecPack", r["pp_lb75"]
if __name__ == "__main__":
    with ProcessPoolExecutor(8) as e: R = list(e.map(uno, csv.DictReader(open("haz_diseno_8s.csv"))))
    print("masa sube sobre emp:", [x for x in R if int(x[5]) > int(x[3])])
