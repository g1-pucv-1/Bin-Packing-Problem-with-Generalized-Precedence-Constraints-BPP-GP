"""Tabla principal por familia y por control (acción 3 de la revisión), con los resultados ya existentes.

Para cada evaluación y familia: certificados por brazo y, frente a cada control, casos
decisivos, valor p de la prueba del signo (bilateral; Holm dentro de cada evaluación y
familia) y ΔRMST(75) con intervalo bootstrap del 95 % (10.000 remuestreos de pares,
semilla 20261217; cada instancia base aporta un solo par por familia).
"""
import csv, math, random, sys
from collections import defaultdict
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
BPP = Path(__file__).resolve().parent.parent
L = 75.0
EV = (("Brecha 1", BPP / "Cribado brecha 1/resultados_evaluacion_brecha1.csv", "guided",
       [("baseline", "original"), ("extra_init", "inicialización ampliada"), ("random", "reparación aleatoria")]),
      ("Brecha 2–3", BPP / "Brecha 2-3/resultados_evaluacion_brecha23.csv", "iterativa",
       [("baseline", "original"), ("guided", "reparación de un paso")]))

def p2(k, n):
    if n == 0: return 1.0
    m = min(k, n - k); return min(1.0, 2 * sum(math.comb(n, i) for i in range(m + 1)) / 2 ** n)

def holm(ps):
    o = sorted(range(len(ps)), key=lambda i: ps[i]); out = [0] * len(ps); acc = 0
    for r, i in enumerate(o):
        acc = max(acc, min(1, (len(ps) - r) * ps[i])); out[i] = acc
    return out

t = lambda r: min(float(r["solver_s"]), L) if r["status"] == "OPTIMAL" and float(r["solver_s"]) <= L else L
filas = []
for nombre, ruta, met, ctrls in EV:
    d = defaultdict(dict)
    for r in csv.DictReader(open(ruta, encoding="utf-8")):
        d[(r["instance"], r["family"])][r["arm"]] = r
    for fam, etiqueta in (("separation-01", "0–1"), ("separation-03", "0–3"), (None, "total")):
        ks = sorted(k for k in d if fam is None or k[1] == fam)
        if len(ks) < 5:
            print(f"{nombre} {etiqueta}: {len(ks)} par(es), sin análisis"); continue
        cert = {a: sum(d[k][a]["status"] == "OPTIMAL" for k in ks) for a in [met] + [c for c, _ in ctrls]}
        res = []
        for c, cn in ctrls:
            w = sum(d[k][met]["status"] == "OPTIMAL" and d[k][c]["status"] != "OPTIMAL" for k in ks)
            l = sum(d[k][c]["status"] == "OPTIMAL" and d[k][met]["status"] != "OPTIMAL" for k in ks)
            dif = [t(d[k][met]) - t(d[k][c]) for k in ks]
            rng = random.Random(20261217); n = len(dif)
            bs = sorted(sum(dif[rng.randrange(n)] for _ in range(n)) / n for _ in range(10000))
            res.append(dict(c=cn, w=w, l=l, p=p2(w, w + l), d=sum(dif) / n, lo=bs[249], hi=bs[9749]))
        for r, ph in zip(res, holm([r["p"] for r in res])): r["ph"] = ph
        print(f"\n{nombre} · familia {etiqueta} · {len(ks)} pares · certificados: " + ", ".join(f"{a} {v}" for a, v in cert.items()))
        for r in res:
            print(f"   vs {r['c']}: {r['w']}–{r['l']}, p = {r['p']:.2g} (Holm {r['ph']:.2g}), ΔRMST = {r['d']:+.1f} s [{r['lo']:+.1f}; {r['hi']:+.1f}]")
            filas.append(dict(evaluacion=nombre, familia=etiqueta, pares=len(ks), metodo_cert=cert[met],
                              control=r["c"], control_cert=cert[[c for c, cn in ctrls if cn == r["c"]][0]],
                              gana=r["w"], pierde=r["l"], p=f"{r['p']:.3g}", p_holm=f"{r['ph']:.3g}",
                              drmst=f"{r['d']:.2f}", ic_inf=f"{r['lo']:.2f}", ic_sup=f"{r['hi']:.2f}"))
with open(Path(__file__).with_suffix(".csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(filas[0])); w.writeheader(); w.writerows(filas)
