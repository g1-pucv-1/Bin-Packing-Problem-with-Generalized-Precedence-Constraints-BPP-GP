"""Optimo conocido con estructura real: se toma una solucion real de H posiciones y se agranda el item grande que va solo (hasta llenar su
posicion) mientras la cota LP sea < H. Conserva parejas, conflictos y arcos. La busqueda parte de cero. Uso: plantadas2.py seg semilla n..."""
import sys, csv, random, subprocess; from concurrent.futures import ProcessPoolExecutor; from pathlib import Path
sys.path[:0] = [".", "../sondas", "../../Prueba Piloto"]
from comun import leer_instancia, leer_grafo
from cota_emp import Cota
from cota_lp import LP
from piloto_otto import read_solution
import numpy as np
def uno(a):
    n, fam, inst, ub, lb0 = a; C, w = leer_instancia(n, inst); arcs = leer_grafo(fam, n, inst); f, = Path(f"../../Items grandes integrados/corridas/{fam}/{inst}/ventanas/solutions").rglob("*.sol"); pos = read_solution(f, n); H = max(pos)
    P = [[] for _ in range(H + 1)]; [P[k].append(i) for i, k in enumerate(pos)]
    sueltos = [k for k in range(1, H + 1) if sum(3 * w[i] > C for i in P[k]) == 1 and 3 * max(w[i] for i in P[k]) <= 2 * C + 3]; sueltos += [k for k in range(1, H + 1) if k not in sueltos and sum(w[i] for i in P[k]) < C]
    random.Random(inst).shuffle(sueltos[:0]); cam = 0; v = 0
    while sueltos:
        v = LP(Cota(w, C, arcs)).resolver(10)
        if v >= H: break
        for k in sueltos[:max(4, 2 * (H - v))]: i = max(P[k], key=lambda x: w[x]); w[i] += C - sum(w[x] for x in P[k]); cam += 1
        sueltos = sueltos[max(4, 2 * (H - v)):]
    v = LP(Cota(w, C, arcs)).resolver(10)
    e = f"{n} {C} {len(arcs)}\n{' '.join(map(str, w))}\n" + "\n".join("%d %d %d" % z for z in arcs) + f"\n{H} {sys.argv[1]} {sys.argv[2]} 4 0.5 100 8 1\n"
    h = int(subprocess.run(["./ventanas.exe"], input=e, capture_output=True, text=True).stdout.split()[0]); return inst[11:], fam[-2:], "real", lb0, ub, "| plantada: LP", v, "opt", H, "busqueda", h, "exceso", h - H, "cambiados", cam
if __name__ == "__main__":
    A = [r for r in csv.DictReader(open("../../Items grandes integrados/resultados.csv")) if r['arm'] == 'ventanas' and r['n'] in sys.argv[3:]]
    with ProcessPoolExecutor(8) as e: R = list(e.map(uno, [(int(r['n']), r['family'], r['instance'], int(r['upper']), int(r['lower'])) for r in A]))
    for x in R: print(*x)
    d = [x[-3] for x in R if x[6] == x[8]]; print("con optimo certificado", len(d), "exceso", sorted(d), "| brecha real de los mismos", sorted(x[4] - x[3] for x in R if x[6] == x[8]))
