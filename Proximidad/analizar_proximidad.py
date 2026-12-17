"""Análisis prefijado de la prueba de proximidad (PROTOCOLO.md, sección Análisis)."""
import csv, sys
from collections import defaultdict
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
AQUI = Path(__file__).resolve().parent
RECLASIFICADOS = {("instance_n=750_18", "separation-03"), ("instance_n=750_286", "separation-01")}

filas = [r for f in ("resultados_C.csv", "resultados_V.csv") for r in csv.DictReader(open(AQUI / f, encoding="utf-8"))]
por = defaultdict(dict)
for r in filas:
    if r["conjunto"] == "brecha1" and (r["instance"], r["family"]) in RECLASIFICADOS:
        r["clase"] = "A"
    por[(r["sub"], r["conjunto"], r["instance"], r["family"])][r["variante"]] = r
assert len(por) == 74 and all(len(v) == 3 for v in por.values()), (len(por), [k for k, v in por.items() if len(v) != 3])
ok = lambda r: r["llega_lb"] == "True"
grupos = (("brecha 1, clase A", lambda r: r["conjunto"] == "brecha1" and r["clase"] == "A"),
          ("brecha 1, clase C", lambda r: r["conjunto"] == "brecha1" and r["clase"] == "C"),
          ("brecha 2-3", lambda r: r["conjunto"] == "brecha23"))
print("| Grupo | Pares | " + " | ".join(f"{v} (0,75 / 5 / 20 s)" for v in ("C", "V1", "V2")) + " |")
for nombre, f in grupos:
    ks = [k for k, v in por.items() if f(v["C"])]
    celdas = []
    for v in ("C", "V1", "V2"):
        c = [sum(por[k][v][f"lb_{t}s"] == "True" for k in ks) for t in ("0.75", "5.0", "20.0")]
        celdas.append(" / ".join(map(str, c)))
    print(f"| {nombre} | {len(ks)} | " + " | ".join(celdas) + " |")
for v in ("V1", "V2"):
    nuevos = [k for k, d in por.items() if ok(d[v]) and not ok(d["C"])]
    perdidos = [k for k, d in por.items() if ok(d["C"]) and not ok(d[v])]
    print(f"\n{v}: rescates nuevos frente a C = {len(nuevos)}; C rescata y {v} no = {len(perdidos)}")
    for k in nuevos:
        print("   nuevo:", k, "t =", por[k][v]["t_lb"])
    baja = [k for k, d in por.items() if d[v]["conjunto"] == "brecha23" and int(d[v]["mejor_ub"]) < int(d[v]["ub"])]
    print(f"   brecha 2-3: baja la UB en {len(baja)} pares")
cb = [k for k, d in por.items() if d["C"]["conjunto"] == "brecha23" and int(d["C"]["mejor_ub"]) < int(d["C"]["ub"])]
print(f"\nC en brecha 2-3: baja la UB en {len(cb)} pares")
mejor_v = max(sum(ok(d[v]) and not ok(d["C"]) for d in por.values()) for v in ("V1", "V2"))
print("\nDECISIÓN (regla prefijada):", "SEGUIR (≥ 3 rescates nuevos)" if mejor_v >= 3 else f"DESCARTAR ({mejor_v} rescates nuevos < 3)")
