"""POSTERIOR, exploratorio: la regla de cola (directa e inversa) en el punto de reparacion, 75 s, en los 37 pares 0-3 del
experimento 29 y los 12 de 0-1 que el original no certifico. Se compara con los brazos ya corridos de ese experimento."""
import sys; from pathlib import Path
A = Path(__file__).resolve().parent; sys.path[:0] = [str(A), str(A.parent / "Global integrado")]
import ejecutar as E, ejecutar_fase2 as f2, time
from collections import Counter
from lista import topo, construir
def regla(arm, I, bins, lb, budget, rango):
    t0 = time.perf_counter(); w, C = list(I.weights), I.capacity; n = len(w); suc = [[] for _ in w]; pre = [[] for _ in w]
    for i, j, t in I.arcs: suc[i].append((j, t)); pre[j].append((i, t))
    o = topo(n, suc, pre); cola = [0] * n; cab = [0] * n
    for i in reversed(o): cola[i] = max([cola[j] + t for j, t in suc[i]], default=0)
    for i in o: cab[i] = max([cab[j] + t for j, t in pre[i]], default=0)
    p, a = construir(w, C, suc, pre, [(-cola[i], -w[i]) for i in range(n)]); q, b = construir(w, C, pre, suc, [(-cab[i], -w[i]) for i in range(n)])
    s = p if a <= b else [b + 1 - x for x in q]
    if max(s) >= max(bins): s = list(bins)
    return s, Counter(REGLA=1), time.perf_counter() - t0, int(max(s) < max(bins))
f2.reparar = regla; E.BRAZOS = ("regla",); E.caso.__globals__["reparar"] = regla
def caso(*a):
    f2.reparar = regla; E.BRAZOS = ("regla",); return CASO(*a)
CASO = E.caso; E.caso = caso; caso.__module__ = "integrada"
if __name__ == "__main__":
    import integrada; E.caso = integrada.caso; E.main()
