"""Análisis del diagnóstico de brecha ≥ 4 (lectura prefijada en PROTOCOLO.md).

Para cada par, con brecha inicial g0 = UB0 − LB0 (punto de reparación):
  cierre por la LB  = (LB1 − LB0) / g0
  cierre por la UB  = (UB0 − UB2) / g0     (UB2 = mejor de PrecPack y CP-SAT)
  abierto           = (UB2 − LB1) / g0
Imprime medianas por familia y banda, y la lectura prefijada.

Uso: python -I analizar.py > informe.md
"""
import csv
import statistics
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
AQUI = Path(__file__).resolve().parent
FAM = {"separation-01": "0–1", "separation-03": "0–3"}
BANDAS = ("4-9", "10-29", "30+")

filas = list(csv.DictReader(open(AQUI / "resultados.csv", encoding="utf-8")))
for f in filas:
    lb0, ub0, g0 = int(f["lb_init"]), int(f["ub_init"]), int(f["gap_init"])
    lb1, ub1, ub2 = int(f["lb1"]), int(f["ub1"]), int(f["ub2"])
    f.update(c_lb=(lb1 - lb0) / g0, c_ub=(ub0 - ub2) / g0, abierto=(ub2 - lb1) / g0,
             d_lb=lb1 - lb0, d_ub=ub0 - ub2, g_fin=ub2 - lb1, cert=ub2 == lb1,
             cpsat_mejora=ub2 < ub1, opt_lb0=ub2 == lb0)


def med(v):
    return statistics.median(v) if v else float("nan")


def fmt(x):
    return f"{x:.2f}".replace(".", ",")


print("# Diagnóstico de brecha ≥ 4\n")
print(f"{len(filas)} pares. Estados de la etapa 1:",
      {s: sum(f["status"] == s for f in filas) for s in sorted({f["status"] for f in filas})}, "\n")
print("| Familia | Banda | Pares | Brecha inicial, mediana | ΔLB mediana | ΔUB mediana | Brecha final, mediana | "
      "Cierre por LB | Cierre por UB | Abierto | Certifican | Óptimo = LB0 | CP-SAT mejora la UB |")
print("|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
grupos = [(fam, b) for fam in FAM for b in BANDAS] + [(fam, None) for fam in FAM] + [(None, None)]
for fam, b in grupos:
    F = [f for f in filas if (fam is None or f["family"] == fam) and (b is None or f["banda"] == b)]
    if not F:
        continue
    print(f"| {FAM.get(fam, 'todas')} | {b or 'todas'} | {len(F)} | {med([int(f['gap_init']) for f in F]):.0f} | "
          f"{med([f['d_lb'] for f in F]):.1f} | {med([f['d_ub'] for f in F]):.1f} | {med([f['g_fin'] for f in F]):.1f} | "
          f"{fmt(med([f['c_lb'] for f in F]))} | {fmt(med([f['c_ub'] for f in F]))} | {fmt(med([f['abierto'] for f in F]))} | "
          f"{sum(f['cert'] for f in F)} | {sum(f['opt_lb0'] for f in F)} | {sum(f['cpsat_mejora'] for f in F)} |")

print("\n## Lectura prefijada (por familia)\n")
for fam in FAM:
    F = [f for f in filas if f["family"] == fam]
    clb, cub = med([f["c_lb"] for f in F]), med([f["c_ub"] for f in F])
    dominante_ub = sum(f["d_ub"] > f["d_lb"] for f in F)
    if clb >= 0.25:
        lectura = "LA COTA INFERIOR ES DÉBIL: la LB cierra al menos un cuarto de la brecha (línea B2, o ambas)"
    elif clb <= 0.10 and dominante_ub >= 2 * len(F) / 3:
        lectura = "FALTA LA SOLUCIÓN: la LB casi no se mueve y la UB domina en al menos 2/3 de los pares (línea B1)"
    else:
        lectura = "MIXTO: ninguna de las dos reglas se cumple"
    print(f"- {FAM[fam]}: cierre mediano por LB {fmt(clb)}, por UB {fmt(cub)}; "
          f"la UB cierra más que la LB en {dominante_ub}/{len(F)} pares → **{lectura}**.")
