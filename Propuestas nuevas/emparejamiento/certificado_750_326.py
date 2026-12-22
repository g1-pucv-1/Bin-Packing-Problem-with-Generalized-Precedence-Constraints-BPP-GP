"""Reproduce el cierre de 750_326 0-1 (semilla 2) y lo valida con Instance.validate de piloto_otto."""
import sys, subprocess, json
from pathlib import Path
sys.path[:0] = [".", "../sondas", "../../Prueba Piloto", "C:/Users/ignac/Documents/Codex/2026-12-11/ne/work/pydeps"]
from comun import DATOS, leer_instancia, leer_grafo
from cota_l2_fn import L2
from cota_emp import Cota
from piloto_otto import Instance
import numpy as np
n, x, fam = 750, "instance_n=750_326", "separation-01"
C, w = leer_instancia(n, x); arcs = leer_grafo(fam, n, x); lb = Cota(w, C, arcs).M(np.arange(n))
o = subprocess.run(["./haz.exe"], input=f"{n} {C} {len(arcs)}\n{' '.join(map(str, w))}\n" + "\n".join("%d %d %d" % a for a in arcs) + f"\n{lb} 45 2 32\n", capture_output=True, text=True).stdout.split("\n")
pos = list(map(int, o[1].split()))
I = Instance.read(Path(f"{DATOS}/instances/otto/n_0750/{x}.txt"), Path(f"{DATOS}/bpp-gp-graphs/{fam}/n_0750/{x}.graph"))
I.validate(pos, lb); json.dump(pos, open("soluciones/certificado_750_326_01.json", "w"))
print("cota emparejamiento", lb, "L2", L2(w, C), "solucion", max(pos), "haz:", o[0], "| VALIDA")
