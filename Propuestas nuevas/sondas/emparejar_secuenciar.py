"""P1, lado primal: heuristica de emparejar y secuenciar para el regimen M.

Construye la solucion posicion por posicion (una 'maquina' con tareas unitarias):
- listo(k): items sin ubicar con todos sus predecesores ubicados y pos(pred) + t <= k.
  Un item listo en k es compatible con todo lo que ya esta en k (un camino con desfase
  positivo desde un item de k lo dejaria con cabeza > k), asi que no hace falta el cierre.
- En cada posicion se elige un item principal por prioridad y luego compañeros que quepan
  (el mejor ajuste en peso, desempatado por prioridad), recalculando 'listo' tras cada uno
  (los sucesores con desfase 0 pueden entrar en la misma posicion).
- Varias reglas de prioridad y perturbaciones aleatorias hasta agotar el presupuesto; se
  queda la mejor. Opcionalmente, despues la reparacion iterativa guiada actual (Brecha 2-3).

Uso: python emparejar_secuenciar.py <segundos_construccion> <segundos_reparacion>
Compara con la UB del punto de reparacion y con PrecPack a 75 s en los pares de M de
Medicion/diseno. Un hilo.
"""
import sys, time, random, json, csv
from pathlib import Path
from comun import pares, leer_instancia, leer_grafo
from cota_l2_fn import L2

RAIZ = Path(__file__).resolve().parents[2]


def preparar(n, arcs):
    suc = [[] for _ in range(n)]; pre = [[] for _ in range(n)]; deg = [0] * n
    for i, j, t in arcs:
        suc[i].append((j, t)); pre[j].append((i, t)); deg[j] += 1
    order = []; q = [i for i in range(n) if deg[i] == 0]
    while q:
        i = q.pop(); order.append(i)
        for j, _ in suc[i]:
            deg[j] -= 1
            if deg[j] == 0: q.append(j)
    tail = [0] * n
    for i in reversed(order):
        for j, t in suc[i]: tail[i] = max(tail[i], tail[j] + t)
    nsuc = [0] * n   # descendientes (aprox.: sucesores directos + 2o nivel)
    for i in range(n):
        nsuc[i] = len(suc[i]) + sum(len(suc[j]) for j, _ in suc[i])
    return suc, pre, tail, nsuc


def construir(n, w, C, suc, pre, clave_p, clave_c):
    pos = [0] * n
    falta = [len(pre[i]) for i in range(n)]
    temprano = [1] * n
    listos = set(i for i in range(n) if falta[i] == 0)
    ubicados = 0; k = 0
    while ubicados < n:
        k += 1
        disp = [i for i in listos if temprano[i] <= k]
        if not disp:
            continue
        resto = C; dentro = []
        cand = disp
        while cand:
            elegido = max(cand, key=clave_p) if not dentro else max(cand, key=clave_c)
            pos[elegido] = k; resto -= w[elegido]; dentro.append(elegido); ubicados += 1
            listos.discard(elegido)
            for j, t in suc[elegido]:
                temprano[j] = max(temprano[j], k + t)
                falta[j] -= 1
                if falta[j] == 0: listos.add(j)
            cand = [i for i in listos if temprano[i] <= k and w[i] <= resto]
    return pos, k


def reglas(w, C, tail, nsuc, rng, ruido):
    T = max(tail) + 1
    def r(x): return rng.random() * ruido if ruido else 0.0
    base = [
        (lambda i: (tail[i], w[i]), lambda i: (w[i], tail[i])),
        (lambda i: (w[i], tail[i]), lambda i: (w[i], tail[i])),
        (lambda i: tail[i] / T + w[i] / C, lambda i: w[i] / C + 0.5 * tail[i] / T),
        (lambda i: tail[i] / T + nsuc[i] / 20 + w[i] / C, lambda i: w[i] / C + 0.3 * tail[i] / T),
        (lambda i: (tail[i], nsuc[i], w[i]), lambda i: (w[i], tail[i])),
    ]
    if not ruido:
        return base
    out = []
    for p, c in base[2:4]:
        u = {}
        def pr(i, p=p, u=u):
            if i not in u: u[i] = rng.random() * ruido
            return p(i) + u[i]
        out.append((pr, lambda i, c=c: c(i)))
    return out


def resolver(n, w, C, arcs, presupuesto, semilla=1):
    suc, pre, tail, nsuc = preparar(n, arcs)
    rng = random.Random(semilla); t0 = time.perf_counter()
    mejor = None; corridas = 0
    for p, c in reglas(w, C, tail, nsuc, rng, 0):
        pos, H = construir(n, w, C, suc, pre, p, c); corridas += 1
        if mejor is None or H < mejor[1]: mejor = (pos, H)
    while time.perf_counter() - t0 < presupuesto:
        for p, c in reglas(w, C, tail, nsuc, rng, 0.3):
            pos, H = construir(n, w, C, suc, pre, p, c); corridas += 1
            if H < mejor[1]: mejor = (pos, H)
            if time.perf_counter() - t0 >= presupuesto: break
    return mejor[0], mejor[1], corridas, time.perf_counter() - t0


def validar(pos, w, C, arcs):
    H = max(pos); carga = [0] * (H + 1)
    for i, k in enumerate(pos): carga[k] += w[i]
    assert max(carga) <= C, "capacidad"
    assert all(pos[j] - pos[i] >= t for i, j, t in arcs), "desfase"


if __name__ == "__main__":
    seg_c = float(sys.argv[1]); seg_r = float(sys.argv[2]) if len(sys.argv) > 2 else 0.0
    if seg_r:
        sys.path.insert(0, "C:/Users/ignac/Documents/Codex/2026-12-11/ne/work/pydeps")
        sys.path.insert(0, str(RAIZ / "Prueba Piloto")); sys.path.insert(0, str(RAIZ / "Brecha 2-3"))
        from piloto_otto import Instance
        from reparacion_iterativa import run_iterative
    est = {(r['family'], r['instance']): r for r in pares()}
    res = list(csv.DictReader(open(RAIZ / "Medicion/diseno/resultados_diseno.csv", encoding="utf-8")))
    casos = [r for r in res if r['arm'] == 'baseline' and int(est[(r['family'], r['instance'])]['gap_init']) >= 4
             and int(r['n']) / int(est[(r['family'], r['instance'])]['lb_init']) < 2.5]
    for r in casos:
        e = est[(r['family'], r['instance'])]; n = int(r['n'])
        C, w = leer_instancia(n, r['instance']); arcs = leer_grafo(r['family'], n, r['instance'])
        pos, H, corr, dt = resolver(n, w, C, arcs, seg_c)
        validar(pos, w, C, arcs)
        fila = dict(inst=r['instance'], fam=r['family'][-2:], n=n, lb=max(int(e['lb_init']), L2(w, C)),
                    ub_gancho=int(e['ub_init']), pp_ub75=int(r['upper']), pp_lb75=int(r['lower']),
                    emp=H, corridas=corr, seg=round(dt, 2))
        if seg_r:
            d = RAIZ.parent / "x"  # no se usa
            ruta = f"C:/Users/ignac/Documents/Codex/2026-12-11/ne/work/PrecPack/data"
            inst = Instance.read(Path(f"{ruta}/instances/otto/n_{n:04d}/{r['instance']}.txt"),
                                 Path(f"{ruta}/bpp-gp-graphs/{r['family']}/n_{n:04d}/{r['instance']}.graph"))
            rep, counts, dt2, pasos = run_iterative(inst, list(pos), fila['lb'], seg_r)
            validar(rep, w, C, arcs)
            fila.update(emp_rep=max(rep), seg_rep=round(dt2, 2))
        print(json.dumps(fila), flush=True)
