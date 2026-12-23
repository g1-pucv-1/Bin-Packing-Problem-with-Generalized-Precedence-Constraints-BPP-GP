"""Banco de ajuste para la busqueda: banco/*.json con n, C, w, arcs, u (precios del LP), lb y ref.
  P_*  plantadas con estructura real y optimo conocido (ver plantadas2.py): 16 de 500, 8 de 750 y 8 de 1.000 items
  R_*  los 25 pares reales de ajuste (haz_25_8s.csv), ref = mejor UB conocida"""
import sys, csv, json, os; from concurrent.futures import ProcessPoolExecutor; from pathlib import Path
sys.path[:0] = [".", "../sondas", "../../Prueba Piloto"]
from comun import leer_instancia, leer_grafo
from cota_emp import Cota
from cota_lp import LP
from piloto_otto import read_solution
import numpy as np
def lp(w, C, arcs):
    l = LP(Cota(w, C, arcs)); v = l.resolver(20); u = np.zeros(len(w)); u[np.concatenate([l.G, l.P])] = l.u; return v, u
def guardar(nom, n, C, w, arcs, u, lb, ref): json.dump(dict(n=n, C=C, w=[int(x) for x in w], arcs=arcs, u=[round(float(x), 9) for x in u], lb=int(lb), ref=int(ref)), open(f"banco/{nom}.json", "w"))
def plantada(a):
    n, fam, inst = a; C, w = leer_instancia(n, inst); arcs = leer_grafo(fam, n, inst); f, = Path(f"../../Items grandes integrados/corridas/{fam}/{inst}/ventanas/solutions").rglob("*.sol"); pos = read_solution(f, n); H = max(pos)
    P = [[] for _ in range(H + 1)]; [P[k].append(i) for i, k in enumerate(pos)]
    s = [k for k in range(1, H + 1) if sum(3 * w[i] > C for i in P[k]) == 1 and 3 * max(w[i] for i in P[k]) <= 2 * C + 3]; s += [k for k in range(1, H + 1) if k not in s and sum(w[i] for i in P[k]) < C]
    while True:
        v, u = lp(w, C, arcs)
        if v >= H or not s: break
        m = max(4, 2 * (H - v))
        for k in s[:m]: i = max(P[k], key=lambda x: w[x]); w[i] += C - sum(w[x] for x in P[k])
        s = s[m:]
    if v == H: guardar(f"P_{inst[11:]}_{fam[-2:]}", n, C, w, arcs, u, H, H)
    return inst, fam, H, v
def real(r):
    n = int(r["n"]); fam = r["fam"]; C, w = leer_instancia(n, r["inst"]); arcs = leer_grafo("separation-" + fam, n, r["inst"]); v, u = lp(w, C, arcs); lb = max(v, int(r["lb_emp"]), int(r["lb600"]))
    guardar(f"R_{r['inst'][11:]}_{fam}", n, C, w, arcs, u, lb, min(int(r["haz"]), int(r["ub600"]))); return r["inst"], fam, v, lb
if __name__ == "__main__":
    os.makedirs("banco", exist_ok=True); A = [r for r in csv.DictReader(open("../../Items grandes integrados/resultados.csv")) if r["arm"] == "ventanas"]; T = []
    for n, k in (("500", 16), ("750", 8), ("1000", 8)):
        for fam in ("separation-01", "separation-03"): T += [(int(n), fam, r["instance"]) for r in A if r["n"] == n and r["family"] == fam][:k // 2]
    with ProcessPoolExecutor(8) as e:
        F = [e.submit(real, r) for r in csv.DictReader(open("haz_25_8s.csv"))]; [print(*x) for x in e.map(plantada, T) if x[2] != x[3]]; [f.result() for f in F]
    print(len(os.listdir("banco")), "instancias")
