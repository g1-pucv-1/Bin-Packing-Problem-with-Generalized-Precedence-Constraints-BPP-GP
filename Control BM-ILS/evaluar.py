"""Brazo bmils: igual que los brazos haz y expulsion del experimento 38 (mismas cotas, mismos topes, mismo punto de PrecPack), con BM-ILS como busqueda.
Uso: python evaluar.py --lista "../Expulsion integrada/lista.csv" --work corridas --results resultados.csv --cores 0 2 4 6 [--limite 75]"""
import sys, time, subprocess
from pathlib import Path
A = Path(__file__).resolve().parent; sys.path.insert(0, str(A.parent / "Items grandes integrados"))
import ejecutar as ej
from cota_masa import Masa
import numpy as np
BUSQUEDA, MASA = 30.0, 10.0; EXE = A.parent / "Propuestas nuevas/bmils/bmils.exe"


def punto(arm, n, C, w, arcs, bins, lb, resto):
    t0 = time.perf_counter(); seg = lambda: time.perf_counter() - t0; K = ej.Cota(w, C, arcs); cota = max(lb, ej.L2(w, C), K.M(np.arange(n))); tc = seg(); ub = hz = max(bins); sol = bins
    if cota < ub:
        s = max(0.0, min(BUSQUEDA, resto - 1) - tc)
        ent = f"{n} {C} {len(arcs)}\n{' '.join(map(str, w))}\n" + "\n".join("%d %d %d" % a for a in arcs) + f"\n{cota} {s:.3f} 1\n{ub} {' '.join(map(str, bins))}\n"
        o = subprocess.run([str(EXE)], input=ent, capture_output=True, text=True, check=True).stdout.split("\n")
        sol = list(map(int, o[1].split())); hz = int(o[0].split()[3]); r = min(MASA, resto - 1 - seg())
        if max(sol) > cota and r > 1: t1 = time.perf_counter(); cota = max(cota, Masa(K).resolver(r)); tc += time.perf_counter() - t1
    return cota, sol, tc, seg(), hz


ej.punto = punto; ej.BRAZOS = ("bmils",)
if __name__ == "__main__": ej.main()
