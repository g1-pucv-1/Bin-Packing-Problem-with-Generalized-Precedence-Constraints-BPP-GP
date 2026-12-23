"""Tramos de L posiciones de las mejores soluciones: optimo exacto (PrecPack) frente a la cota de emparejamiento y la LP. Uso: tramos.py L seg por_par n..."""
import sys, csv, json, glob, os, subprocess, tempfile, random; from concurrent.futures import ProcessPoolExecutor; from pathlib import Path
sys.path[:0] = [".", "../sondas", "../../Prueba Piloto"]
from comun import leer_instancia, leer_grafo
from cota_emp import Cota
from cota_lp import LP
from cota_masa import Masa
from piloto_otto import read_solution
import numpy as np
EXE = "C:/Users/ignac/Documents/Codex/2026-12-11/ne/work/buildlb/precpack.exe"; R0 = "../../Items grandes integrados/corridas"
def uno(a):
    n, fam, inst, L, seg, k = a; C, w = leer_instancia(n, inst); arcs = leer_grafo(fam, n, inst); f, = Path(f"{R0}/{fam}/{inst}/ventanas/solutions").rglob("*.sol"); pos = read_solution(f, n); H = max(pos)
    r = random.Random(f"{inst}{fam}{k}"); s = r.randint(1, H - L + 1); v = [i for i in range(n) if s <= pos[i] < s + L]; m = {x: y for y, x in enumerate(v)}
    ws = [w[i] for i in v]; A = [(m[i], m[j], t) for i, j, t in arcs if i in m and j in m]; c = Cota(ws, C, A); e = c.M(np.arange(len(v))); l = Masa(c).resolver(5); cam = 1 + int(max(c.D.max(), 0))
    with tempfile.TemporaryDirectory() as d:
        g = "\n".join(f"{i+1} {j+1} {t}" for i, j, t in A)
        Path(d, "s.txt").write_text(f"<number of tasks>\n{len(v)}\n\n<cycle time>\n{C}\n\n<order strength>\n0,5\n\n<task times>\n" + "\n".join(f"{i+1} {x}" for i, x in enumerate(ws)) + "\n\n<precedence relations>\n" + "\n".join(f"{i+1},{j+1}" for i, j, t in A) + "\n\n<end>\n")
        Path(d, "s.graph").write_text(f"{len(A)}\n{g}\n")
        p = subprocess.run([EXE, "--problem", "bpp-gp", "--instance", d + "/s.txt", "--graph", d + "/s.graph", "--output-dir", d + "/o", "--time-limit", str(seg), "--memory-limit-mb", "1500"], capture_output=True, text=True)
        if p.returncode: return inst, fam, "ERROR " + p.stderr[-200:]
        q, = csv.DictReader(open(d + "/o/BPP-GP_Results.csv"))
    return n, inst[11:], fam[-2:], s, len(v), cam, e, l, int(q["lower_bound"]), int(q["upper_bound"]), L, q["status"]
if __name__ == "__main__":
    L, seg, k = int(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3]); P = [r for r in csv.DictReader(open("../../Items grandes integrados/resultados.csv")) if r['arm'] == 'ventanas' and r['n'] in sys.argv[4:]]
    with ProcessPoolExecutor(8) as ex: R = list(ex.map(uno, [(int(r['n']), r['family'], r['instance'], L, seg, x) for r in P for x in range(k)]))
    assert all(len(r) < 12 or r[7] <= r[9] for r in R), 'COTA INVALIDA'
    B = [r for r in R if len(r) < 12]; print("errores", len(B), B[:1]); R = [r for r in R if len(r) == 12]; O = [r for r in R if r[-1] == "OPTIMAL"]
    print("LP (o camino) - L:", sorted(__import__("collections").Counter(max(r[7], r[5]) - L for r in R).items()))
    from collections import Counter
    print(f"L={L}: {len(R)} tramos, {len(O)} con optimo | optimo - max(masa, camino):", sorted(Counter(r[9] - max(r[7], r[5]) for r in O).items()), "| optimo - emp:", sorted(Counter(r[9] - max(r[6], r[5]) for r in O).items()), "| tramo acortable (optimo < L):", sum(r[9] < L for r in O), "| abiertos LB-LP:", [(r[8] - max(r[7], r[5]), r[9] - r[8]) for r in R if r[-1] != "OPTIMAL"])
