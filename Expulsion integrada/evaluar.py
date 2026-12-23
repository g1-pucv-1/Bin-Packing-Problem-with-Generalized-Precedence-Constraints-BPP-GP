"""PrecPack con cota y busqueda por expulsion en items grandes (PROTOCOLO.md). Usa ../Items grandes integrados/ejecutar.py con otro punto externo.
Brazos:  original   PrecPack sin punto externo
         haz        cotas + haz, hasta 30 s
         expulsion  cotas + 0,5 s de haz + expulsion, hasta 30 s
En los dos ultimos: cota de emparejamiento, busqueda (se detiene si llega a la cota) y, si queda abierto, cota por masa dual (hasta 10 s).
Todo corre dentro del reloj de PrecPack. Uso: python evaluar.py --lista lista.csv --work corridas --results resultados.csv --cores 0 2 4 6 [--limite 75]"""
import sys, time, subprocess
from pathlib import Path
A = Path(__file__).resolve().parent; sys.path.insert(0, str(A.parent / "Items grandes integrados"))
import ejecutar as ej
from cota_masa import Masa
import numpy as np
BUSQUEDA, MASA = 30.0, 10.0


def punto(arm, n, C, w, arcs, bins, lb, resto):
    t0 = time.perf_counter(); seg = lambda: time.perf_counter() - t0; K = ej.Cota(w, C, arcs); cota = max(lb, ej.L2(w, C), K.M(np.arange(n))); tc = seg(); ub = hz = max(bins); sol = bins
    if cota < ub:
        s = max(0.0, min(BUSQUEDA, resto - 1) - tc)
        ent = f"{n} {C} {len(arcs)}\n{' '.join(map(str, w))}\n" + "\n".join("%d %d %d" % a for a in arcs) + f"\n{cota} {s:.3f} 1 4 "
        ent += f"{s:.3f} 100 8 1\n" if arm == "haz" else f"0.5 100 8 1\n0.5 10 0 0\n{' '.join(['0'] * n)}\n"
        o = subprocess.run([str(ej.E / ("ventanas.exe" if arm == "haz" else "expulsion.exe"))], input=ent + f"{ub} {' '.join(map(str, bins))}\n", capture_output=True, text=True, check=True).stdout.split("\n")
        sol = list(map(int, o[1].split())); hz = int(o[0].split()[4]); r = min(MASA, resto - 1 - seg())
        if max(sol) > cota and r > 1: t1 = time.perf_counter(); cota = max(cota, Masa(K).resolver(r)); tc += time.perf_counter() - t1
    return cota, sol, tc, seg(), hz


ej.punto = punto; ej.BRAZOS = ("original", "haz", "expulsion")
if __name__ == "__main__": ej.main()
