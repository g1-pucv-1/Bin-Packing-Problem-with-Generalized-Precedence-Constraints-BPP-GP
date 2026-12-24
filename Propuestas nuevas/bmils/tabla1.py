"""Contraste con la tabla 1 de Kramer et al. (2017): primera y ultima instancia de cada clase (42 por variante). Uso: tabla1.py n seg variantes procesos
LB: maximo entre L2, emparejamiento y masa dual/LP (10 s). Alla la LB combina CPLEX, sus cotas y las de la literatura."""
import sys, csv
from concurrent.futures import ProcessPoolExecutor
from comun_bm import *
import numpy as np
from cota_emp import Cota
from cota_l2_fn import L2
from cota_masa import Masa
def uno(a):
    n, k, v, seg = a; C, w, arcs = leer(n, k, v); K = Cota(w, C, arcs); lb = max(L2(w, C), K.M(np.arange(n)), int(Masa(K).resolver(10))); r = correr(C, w, arcs, lb, seg)
    return dict(n=n, k=k, var=v, lb=lb, H=r["H"], H0=r["H0"], t=r["t"], t_mejor=r["t_mejor"], it=r["it"], hist=" ".join(f"{x:.2f}:{h}" for x, h in r["hist"]))
if __name__ == "__main__":
    n, seg, V, P = int(sys.argv[1]), float(sys.argv[2]), sys.argv[3].split(","), int(sys.argv[4])
    T = [(n, 25 * c + d, v, seg) for v in V for c in range(21) for d in (1, 25)]
    with ProcessPoolExecutor(P) as e: R = list(e.map(uno, T))
    w = csv.DictWriter(open(f"tabla1_{n}_{'_'.join(V)}.csv", "w", newline=""), R[0].keys()); w.writeheader(); w.writerows(R)
    for v in V:
        Q = [r for r in R if r["var"] == v]
        for t in sorted({seg / 8, seg / 4, seg / 2, seg}):
            U = [min(int(z.split(":")[1]) for i, z in enumerate(r["hist"].split()) if i == 0 or float(z.split(":")[0]) <= t) for r in Q]
            print(n, v, f"{t:g} s: optimos {sum(u == r['lb'] for u, r in zip(U, Q))}/42 brecha {sum(100 * (u - r['lb']) / u for u, r in zip(U, Q)) / 42:.2f} %", flush=True)
