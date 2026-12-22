"""P1, cotas: cota por ventanas con funciones duales factibles (DFF), usada de forma destructiva.

Para un horizonte K, cada item i tiene ventana [cabeza_i, K - cola_i] (por los desfases).
Para todo intervalo [a, b], los items cuya ventana cae dentro de [a, b] deben caber en
b - a + 1 posiciones: sum_i f(w_i / C) <= b - a + 1 para toda DFF f. Si falla, K es infactible.
Familias: f_0^lambda (la que da L2: 1 si x > 1 - lam, x si lam <= x <= 1 - lam, 0 si x < lam)
y Fekete-Schepers u^(k), k = 1..10. Sumas por intervalo con prefijos 2D en numpy.
Ademas: cota global por emparejamiento con conflictos (cota_match) cuando n <= 500.
Salida: cota_ventanas.csv con lb_gancho, L2, ventanas, (match) y UB del gancho para los pares de M."""
import sys, csv, math, time
from fractions import Fraction
import numpy as np
from comun import pares, leer_instancia, leer_grafo
from cota_l2_fn import L2

def cabezas_colas(n, arcs):
    suc = [[] for _ in range(n)]; deg = [0] * n
    for i, j, t in arcs: suc[i].append((j, t)); deg[j] += 1
    order = []; q = [i for i in range(n) if deg[i] == 0]
    while q:
        i = q.pop(); order.append(i)
        for j, _ in suc[i]:
            deg[j] -= 1
            if deg[j] == 0: q.append(j)
    head = [1] * n
    for i in order:
        for j, t in suc[i]: head[j] = max(head[j], head[i] + t)
    tail = [0] * n
    for i in reversed(order):
        for j, t in suc[i]: tail[i] = max(tail[i], tail[j] + t)
    return np.array(head), np.array(tail)

def dffs(w, C):
    """Matriz (familias x items) de valores DFF, en enteros escalados por D para evitar errores."""
    w = np.array(w, dtype=np.int64); fams = []
    D = 0  # usamos Fraction -> escala comun por familia: devolvemos (valores_int, escala)
    smalls = sorted(set(int(x) for x in w if 2 * x <= C))
    lams = [0] + smalls[::max(1, len(smalls) // 30)] + [C // 2]
    for lam in sorted(set(lams)):   # f_0^lam, escala C
        v = np.where(w > C - lam, C, np.where(w >= lam, w, 0))
        fams.append((v, C))
    for k in range(1, 11):          # Fekete-Schepers u^(k), escala C*k
        num = (k + 1) * w
        v = np.where(num % C == 0, w * k, (num // C) * C)
        fams.append((v, C * k))
    return fams

def viola(lo, hi, K, fams):
    """True si algun intervalo [a,b] recibe mas carga DFF que b-a+1 posiciones."""
    if (hi < lo).any(): return True
    for v, s in fams:
        G = np.zeros((K + 2, K + 2), dtype=np.int64)
        np.add.at(G, (lo, hi), v)
        G = np.flip(np.cumsum(np.flip(G, 0), 0), 0)   # suma sobre lo >= a
        G = np.cumsum(G, 1)                           # suma sobre hi <= b
        a = np.arange(K + 2)[:, None]; b = np.arange(K + 2)[None, :]
        cap = np.where(b >= a, (b - a + 1) * s, 0)
        if (G[1:K + 1, 1:K + 1] > cap[1:K + 1, 1:K + 1]).any(): return True
    return False

def cota_ventanas(w, C, head, tail, K0, Kmax):
    fams = dffs(w, C); K = K0
    while K < Kmax and viola(head, K - tail, K, fams):
        K += 1
    return K

if __name__ == "__main__":
    lim = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else 10**9
    P = [r for r in pares() if (int(r["n"]) / int(r["lb_init"]) < 2.5) != ("--validar" in sys.argv)]
    if "--validar" in sys.argv: P = [r for r in P if r["gap_init"] == "0"]
    out = open("cota_ventanas_validar.csv" if "--validar" in sys.argv else "cota_ventanas.csv", "w", newline=""); wr = None
    for k, r in enumerate(P[:lim]):
        n = int(r['n']); C, w = leer_instancia(n, r['instance']); arcs = leer_grafo(r['family'], n, r['instance'])
        t0 = time.perf_counter()
        head, tail = cabezas_colas(n, arcs)
        lb0, ub0 = int(r['lb_init']), int(r['ub_init']); l2 = L2(w, C)
        kv = cota_ventanas(w, C, head, tail, max(lb0, l2), ub0 + (10 if "--validar" in sys.argv else 0))
        fila = dict(n=n, fam=r['family'][-2:], inst=r['instance'], lb_gancho=lb0, l2=l2, ventanas=kv, ub_gancho=ub0,
                    seg=round(time.perf_counter() - t0, 2))
        if wr is None: wr = csv.DictWriter(out, fieldnames=list(fila)); wr.writeheader()
        wr.writerow(fila); out.flush()
        if k % 50 == 0: print(k, fila, flush=True)
