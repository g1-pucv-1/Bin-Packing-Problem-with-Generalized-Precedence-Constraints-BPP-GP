"""Lectura prefijada (PROTOCOLO.md). Uso: python -I analizar.py resultados.csv"""
import sys, csv, statistics as st
from math import comb
sys.stdout.reconfigure(encoding="utf-8"); T = list(csv.DictReader(open(sys.argv[1], encoding="utf-8"))); R = [r for r in T if r["estado"] == "OK"]
for r in R:
    for k in ("lb", "ub", "R_ub", "G_ub", "GR_ub"): r[k] = int(r[k])
def bloque(nom, R):
    if not R: return
    f = lambda k: sum(r[k] == r["lb"] for r in R); a = sum(r["GR_ub"] == r["lb"] < r["R_ub"] for r in R); b = sum(r["R_ub"] == r["lb"] < r["GR_ub"] for r in R)
    p = min(1, 2 * sum(comb(a + b, i) for i in range(min(a, b) + 1)) / 2 ** (a + b)) if a + b else 1
    print(f"{nom}: {len(R)} pares | llegan a la LB: R {f('R_ub')}, G {f('G_ub')}, GR {f('GR_ub')} | solo GR {a}, solo R {b}, p={p:.3g}")
    print("   brecha mediana: inicial", st.median(r["ub"] - r["lb"] for r in R), *[f"{k} {st.median(r[k + '_ub'] - r['lb'] for r in R)}" for k in ("R", "G", "GR")],
          "| GR<R", sum(r["GR_ub"] < r["R_ub"] for r in R), "GR>R", sum(r["GR_ub"] > r["R_ub"] for r in R), "| reparacion mejora a G", sum(r["GR_ub"] < r["G_ub"] for r in R)); return a, b
a, b = bloque("Total", R); [bloque(k, [r for r in R if r["banda"] == k]) for k in ("4-9", "10+")]
print("excluidos (sin punto de reparacion):", len(T) - len(R)); print("LECTURA:", "SEGUIR" if a - b >= 8 else "PARAR" if a - b <= 3 else "DUDOSO")
