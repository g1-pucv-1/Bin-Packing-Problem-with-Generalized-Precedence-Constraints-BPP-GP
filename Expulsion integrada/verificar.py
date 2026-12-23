"""Verificacion independiente de los certificados OPTIMAL: no usa cota_emp.py ni los valores guardados por el punto externo.
Testigo de la cota: y_i en {0, 1/2, 1} sobre los items G con peso > C/3, con y_i + y_j >= 1 en toda pareja compatible. Cada posicion lleva
a lo mas dos items de G, asi que hacen falta al menos |G| - sum(y) posiciones. El testigo se comprueba con enteros (2y) sobre todas las parejas.
La clausura se calcula aqui de otra forma (caminos mas largos por origen, en Python puro) y la solucion se lee del .sol de PrecPack."""
import csv, sys, math
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
A = Path(__file__).resolve().parent; sys.path[:0] = [str(A.parent / "Propuestas nuevas/sondas"), str(A.parent / "Prueba Piloto"), "C:/Users/ignac/Documents/Codex/2026-12-11/ne/work/pydeps"]
from comun import leer_instancia, leer_grafo
from piloto_otto import read_solution


def uno(r):
    n, x, fam = int(r["n"]), r["instance"], r["family"]; C, w = leer_instancia(n, x); arcs = leer_grafo(fam, n, x); up = int(r["upper"])
    f, = (A / "corridas" / fam / x / r["arm"] / "solutions").rglob("*.sol"); b = read_solution(f, n); carga = {}
    for i, p in enumerate(b): carga[p] = carga.get(p, 0) + w[i]
    fact = len(b) == n and min(b) >= 1 and max(b) == up and max(carga.values()) <= C and all(b[j] - b[i] >= t for i, j, t in arcs)
    suc = [[] for _ in range(n)]; gr = [0] * n
    for i, j, t in arcs: suc[i].append((j, t)); gr[j] += 1
    o = [i for i in range(n) if not gr[i]]
    for i in o:
        for j, _ in suc[i]:
            gr[j] -= 1
            if not gr[j]: o.append(j)
    G = [i for i in range(n) if 3 * w[i] > C]; en = set(G); dist = {}
    for s in range(n):
        d = {s: 0}
        for i in o:
            if i in d:
                for j, t in suc[i]: d[j] = max(d.get(j, -1), d[i] + t)
        dist[s] = d
    def comp(i, j):
        if w[i] + w[j] > C: return False
        for a, c in ((i, j), (j, i)):
            if c in dist[a]:
                if dist[a][c] >= 1: return False
                if w[a] + w[c] + sum(w[k] for k in dist[a] if k not in (a, c) and c in dist[k]) > C: return False
        return True
    ady = {i: [] for i in G}
    for a, i in enumerate(G):
        for j in G[a + 1:]:
            if comp(i, j): ady[i].append(j); ady[j].append(i)
    # emparejamiento bipartito (caminos de aumento) y cubierta de Konig
    mR, mL = {}, {}
    for s in sorted(G, key=lambda i: len(ady[i])):
        pad, cola, fin = {}, [s], None
        for i in cola:
            for j in ady[i]:
                if j in pad: continue
                pad[j] = i
                if j not in mR: fin = j; break
                cola.append(mR[j])
            if fin is not None: break
        while fin is not None: i = pad[fin]; sig = mL.get(i); mR[fin] = i; mL[i] = fin; fin = sig
    Z = [i for i in G if i not in mL]; ZL, ZR = set(Z), set()
    for i in Z:
        for j in ady[i]:
            if j not in ZR:
                ZR.add(j)
                if j in mR and mR[j] not in ZL: ZL.add(mR[j]); Z.append(mR[j])
    y2 = {i: (i not in ZL) + (i in ZR) for i in G}
    assert all(y2[i] + y2[j] >= 2 for i in G for j in ady[i])      # testigo valido
    emp = len(G) - sum(y2.values()) // 2; return x[11:], fam[-2:], r["arm"], up, fact, max(emp, math.ceil(sum(w) / C)), int(r["cota"])


if __name__ == "__main__":
    T = [r for r in csv.DictReader(open(A / "resultados.csv", encoding="utf-8")) if r["status"] == "OPTIMAL"]
    with ProcessPoolExecutor(6) as e: R = list(e.map(uno, T))
    for r in R: print(*r[:4], "solucion factible" if r[4] else "SOLUCION INVALIDA", "| cota comprobada", r[5], "CERTIFICADO" if r[4] and r[5] == r[3] else "NO COMPROBADO", "| cota del punto", r[6])
    print(sum(r[4] and r[5] == r[3] for r in R), "de", len(R), "certificados comprobados")
