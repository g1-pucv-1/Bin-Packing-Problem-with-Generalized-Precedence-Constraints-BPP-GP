"""Análisis complementario del diagnóstico de brecha ≥ 4 (posterior, no prefijado).

1. Pares certificados: dónde está el óptimo dentro de la brecha inicial.
2. Pares abiertos: cuánto se movió cada cota, estado de término y efecto de CP-SAT.
3. Relación con la estructura (cota de capacidad, Familia 0-1/estructura_pares.csv).

Uso: python -I analisis_complementario.py > informe_complementario.md
"""
import csv
import statistics
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
AQUI = Path(__file__).resolve().parent
FAM = {"separation-01": "0–1", "separation-03": "0–3"}
est = {(r["instance"], r["family"]): r
       for r in csv.DictReader(open(AQUI.parent / "Familia 0-1/estructura_pares.csv", encoding="utf-8"))}
F = list(csv.DictReader(open(AQUI / "resultados.csv", encoding="utf-8")))
for f in F:
    for k in ("lb_init", "ub_init", "gap_init", "lb1", "ub1", "ub2"):
        f[k] = int(f[k])
    f["cert"] = f["ub2"] == f["lb1"]
    e = est[(f["instance"], f["family"])]
    f["lb_cap"] = int(e["lb_cap"])
    f["holgura"] = float(e["holgura_lb"])


def med(v):
    return statistics.median(v) if v else float("nan")


def fmt(x, d=2):
    return f"{x:.{d}f}".replace(".", ",")


print("# Diagnóstico de brecha ≥ 4: análisis complementario (posterior)\n")
print("## 1. Pares certificados: posición del óptimo en la brecha inicial\n")
print("Posición = (óptimo − LB0) / (UB0 − LB0): 0 si el óptimo es la LB inicial, 1 si es la UB inicial.\n")
print("| Familia | Banda | Instancia | LB0..UB0 | Óptimo | Posición | Óptimo − cota de capacidad | Tiempo (s) | Quién certifica |")
print("|---|---|---|---|---:|---:|---:|---:|---|")
for f in sorted([f for f in F if f["cert"]], key=lambda f: (f["family"], f["banda"], f["instance"])):
    quien = "CP-SAT (etapa 2)" if f["ub2"] < f["ub1"] else "PrecPack"
    print(f"| {FAM[f['family']]} | {f['banda']} | {f['instance']} | {f['lb_init']}..{f['ub_init']} | {f['ub2']} | "
          f"{fmt((f['ub2'] - f['lb_init']) / f['gap_init'])} | {f['ub2'] - f['lb_cap']} | {float(f['s1']):.0f} | {quien} |")
for fam in FAM:
    C = [f for f in F if f["cert"] and f["family"] == fam]
    print(f"\n- {FAM[fam]}: {len(C)} certificados; posición mediana del óptimo {fmt(med([(f['ub2'] - f['lb_init']) / f['gap_init'] for f in C]))}; "
          f"óptimo = LB0 en {sum(f['ub2'] == f['lb_init'] for f in C)}; óptimo = cota de capacidad en {sum(f['ub2'] == f['lb_cap'] for f in C)}.")

print("\n## 2. Pares abiertos\n")
print("| Familia | Banda | Pares | Estado (MEM/TIEMPO) | Término mediano (s) | ΔLB mediana | ΔUB mediana | Brecha final mediana | Brecha final / inicial | CP-SAT mejora |")
print("|---|---|---:|---|---:|---:|---:|---:|---:|---:|")
for fam in FAM:
    for b in ("4-9", "10-29", "30+"):
        A = [f for f in F if not f["cert"] and f["family"] == fam and f["banda"] == b]
        if not A:
            continue
        mem = sum(f["status"] == "MEMORY_LIMIT" for f in A)
        print(f"| {FAM[fam]} | {b} | {len(A)} | {mem}/{len(A) - mem} | {med([float(f['s1']) for f in A]):.0f} | "
              f"{med([f['lb1'] - f['lb_init'] for f in A]):.0f} | {med([f['ub_init'] - f['ub2'] for f in A]):.0f} | "
              f"{med([f['ub2'] - f['lb1'] for f in A]):.0f} | {fmt(med([(f['ub2'] - f['lb1']) / f['gap_init'] for f in A]))} | "
              f"{sum(f['ub2'] < f['ub1'] for f in A)} |")
A = [f for f in F if not f["cert"]]
print(f"\nCP-SAT global (8 workers, 60 s) mejora la UB de PrecPack en {sum(f['ub2'] < f['ub1'] for f in A)} de {len(A)} pares abiertos: "
      + ", ".join(f"{f['instance']} {FAM[f['family']]} {f['ub1']}→{f['ub2']}" for f in A if f["ub2"] < f["ub1"]) + ".")

print("\n## 3. Cota inicial y cota de capacidad\n")
print("| Familia | Banda | Pares | LB0 = capacidad | LB1 − capacidad, mediana | Holgura en LB0, mediana |")
print("|---|---|---:|---:|---:|---:|")
for fam in FAM:
    for b in ("4-9", "10-29", "30+"):
        G = [f for f in F if f["family"] == fam and f["banda"] == b]
        print(f"| {FAM[fam]} | {b} | {len(G)} | {sum(f['lb_init'] == f['lb_cap'] for f in G)} | "
              f"{med([f['lb1'] - f['lb_cap'] for f in G]):.0f} | {fmt(med([f['holgura'] for f in G]))} |")

# ---------- 4. régimen de ítems grandes en toda la población del cribado ----------
import collections  # noqa: E402

OTTO = Path("C:/Users/ignac/Documents/Codex/2026-12-11/ne/work/PrecPack/data/instances/otto")
pesos = {}


def leer(n, inst):
    if (n, inst) not in pesos:
        sec, C, ws = None, None, []
        for linea in open(OTTO / f"n_{int(n):04d}" / f"{inst}.txt", encoding="utf-8"):
            s = linea.strip()
            if not s or s.startswith("#"):
                continue
            if s.startswith("<"):
                sec = s
            elif sec == "<cycle time>":
                C = int(s)
            elif sec == "<task times>":
                ws.append(int(s.split()[1]))
        pesos[(n, inst)] = (C, ws)
    return pesos[(n, inst)]


def banda_pob(g):
    return "0" if g == 0 else "1–3" if g <= 3 else "4–9" if g < 10 else "≥10"


G = collections.defaultdict(list)
for e in est.values():
    C, ws = leer(e["n"], e["instance"])
    grandes = sum(x > C / 2 for x in ws)
    G[(e["family"], banda_pob(int(e["gap_init"])))].append(
        (grandes / len(ws), int(e["lb_init"]) - grandes, int(e["lb_init"]) / int(e["n"])))
print("\n## 4. Régimen de ítems grandes (cribado completo, 3.150 pares)\n")
print("| Familia | Brecha en el punto de reparación | Pares | Ítems > C/2, mediana | Ítems por posición en LB0, mediana | LB0 − nº de ítems > C/2, mediana |")
print("|---|---|---:|---:|---:|---:|")
for fam in FAM:
    for b in ("0", "1–3", "4–9", "≥10"):
        v = G[(fam, b)]
        print(f"| {FAM[fam]} | {b} | {len(v)} | {fmt(med([x[0] for x in v]))} | {fmt(med([1 / x[2] for x in v]), 1)} | {med([x[1] for x in v]):.0f} |")
