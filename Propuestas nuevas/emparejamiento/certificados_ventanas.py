"""Reproduce y valida los cierres con ventanas: cota de emparejamiento recalculada y solucion revisada con Instance.validate."""
import sys, subprocess, json
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
sys.path[:0] = [".", "../sondas", "../../Prueba Piloto", "C:/Users/ignac/Documents/Codex/2026-12-11/ne/work/pydeps"]
from comun import DATOS, leer_instancia, leer_grafo
from cota_l2_fn import L2
from cota_emp import Cota
from piloto_otto import Instance
import numpy as np
def uno(a):
    n, x, fam, sem = a; x = "instance_n=" + x; g = "separation-" + fam
    C, w = leer_instancia(n, x); arcs = leer_grafo(g, n, x); lb = Cota(w, C, arcs).M(np.arange(n))
    o = subprocess.run(["./ventanas.exe"], input=f"{n} {C} {len(arcs)}\n{' '.join(map(str, w))}\n" + "\n".join("%d %d %d" % a for a in arcs) + f"\n{lb} 40 {sem} 4 0.5 100 8 1\n", capture_output=True, text=True).stdout.split("\n")
    pos = list(map(int, o[1].split())); H = max(pos)
    I = Instance.read(Path(f"{DATOS}/instances/otto/n_{n:04d}/{x}.txt"), Path(f"{DATOS}/bpp-gp-graphs/{g}/n_{n:04d}/{x}.graph")); I.validate(pos, H)
    if H == lb: json.dump(pos, open(f"soluciones/certificado_{x[11:]}_{fam}.json", "w"))
    return x[11:], fam, "sem", sem, "cota", lb, "L2", L2(w, C), "solucion", H, "seg", o[0].split()[1], "CERRADO" if H == lb else "abierto"
T = [(750, i, f, s) for i, f in (("750_178", "03"), ("750_196", "01"), ("750_326", "01")) for s in (1, 2)]
with ThreadPoolExecutor(6) as e:
    for r in e.map(uno, T): print(*r)
