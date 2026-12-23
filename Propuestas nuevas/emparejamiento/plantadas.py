"""Instancias con optimo conocido: conserva pesos y arcos casi iguales y permuta los pesos para que exista una solucion en K posiciones.
Uso: plantadas.py dir_soluciones seg semilla"""
import sys, json, glob, os, random, subprocess
from concurrent.futures import ThreadPoolExecutor
sys.path[:0] = [".", "../sondas"]
from comun import leer_instancia, leer_grafo
def uno(f):
    b = os.path.basename(f)[:-5]; x, fam = b.rsplit('_', 1); n = int(x.split('=')[1].split('_')[0]); rng = random.Random(b)
    C, w = leer_instancia(n, x); arcs = leer_grafo('separation-' + fam, n, x); pos = json.load(open(f))
    G = sorted(v for v in w if 3 * v > C); P = [v for v in w if 3 * v <= C]; B = []; l, r = 0, len(G) - 1
    while l <= r:
        if l < r and G[l] + G[r] <= C: B.append([G[l], G[r]]); l += 1
        else: B.append([G[r]])
        r -= 1
    m0 = len(B)
    for v in sorted(P, reverse=True):
        c = [k for k in B if sum(k) + v <= C]
        (min(c, key=lambda k: C - sum(k)) if c else (B.append([]) or B[-1])).append(v)
    K = len(B); lb = max(m0, -(-sum(w) // C)); rng.shuffle(B)
    for k in B: rng.shuffle(k)
    it = sorted(range(n), key=lambda i: (pos[i], rng.random())); W = [0] * n; Q = [0] * n; a = 0
    for k, s in enumerate(B):
        for v in s: W[it[a]] = v; Q[it[a]] = k + 1; a += 1
    A = [(i, j, t) for i, j, t in arcs if Q[j] - Q[i] >= t]
    e = f"{n} {C} {len(A)}\n{' '.join(map(str, W))}\n" + "\n".join("%d %d %d" % z for z in A) + f"\n{K} {sys.argv[2]} {sys.argv[3]} 4 0.5 100 8 1\n"
    o = subprocess.run(["./ventanas.exe"], input=e, capture_output=True, text=True).stdout.split("\n"); H = int(o[0].split()[0])
    return b[11:], n, K, lb, H, len(arcs) - len(A), len(arcs)
with ThreadPoolExecutor(8) as e: R = list(e.map(uno, sorted(glob.glob(sys.argv[1] + "/*.json"))))
for r in R: print(r[0], "K", r[2], "lb", r[3], "H", r[4], "exceso", r[4] - r[2], "arcos quitados", f"{r[5]}/{r[6]}")
d = sorted(r[4] - r[2] for r in R); print("exceso mediano", d[len(d)//2], d)
