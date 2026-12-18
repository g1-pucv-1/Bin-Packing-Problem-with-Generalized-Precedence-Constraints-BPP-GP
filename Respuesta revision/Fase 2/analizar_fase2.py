"""Análisis prefijado de la fase 2 (PROTOCOLO.md, sección Análisis).

Combina las corridas nuevas (resultados_fase2_*.csv) con los brazos reutilizados de las
evaluaciones. El método es el de esta sesión (guided en brecha 1, iterativa en brecha 2-3).

Para cada evaluación y para cada familia (0-1, 0-3, total): método frente a cada control
por separado. Casos decisivos, prueba del signo bilateral con Holm sobre los 4 controles
de la evaluación, y ΔRMST(75) = método − control con intervalo bootstrap del 95 %
(10.000 remuestreos de instancias base, con todos sus pares; semilla 20261217).
Además: regla de un solo método (pregunta 3), reproducibilidad y estados del brazo global.

Uso: python -I analizar_fase2.py [--b1 resultados_fase2_brecha1.csv] [--b23 ...]
"""
import argparse, csv, json, math, random, sys
from collections import Counter, defaultdict
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
AQUI = Path(__file__).resolve().parent
BPP = AQUI.parent.parent
L = 75.0
NOMBRES = {"baseline": "original", "extra_init": "inicialización ampliada", "random": "reparación aleatoria",
           "guided": "reparación de un paso", "global": "CP-SAT modelo completo",
           "aleatoria_iterativa": "iterativa aleatoria", "iterativa": "iterativa"}


def p2(k, n):
    if n == 0:
        return 1.0
    m = min(k, n - k)
    return min(1.0, 2 * sum(math.comb(n, i) for i in range(m + 1)) / 2 ** n)


def holm(ps):
    orden = sorted(range(len(ps)), key=lambda i: ps[i]); out = [0.0] * len(ps); acc = 0.0
    for r, i in enumerate(orden):
        acc = max(acc, min(1.0, (len(ps) - r) * ps[i])); out[i] = acc
    return out


def tiempo(r):
    s = float(r["solver_s"])
    return s if r["status"] == "OPTIMAL" and s <= L else L


def ok(r):
    return r["status"] == "OPTIMAL" and float(r["solver_s"]) <= L


def leer(ruta):
    d = defaultdict(dict)
    for r in csv.DictReader(open(ruta, encoding="utf-8")):
        d[(r["instance"], r["family"])][r["arm"]] = r
    return d


def comparar(pares, a, b, d):
    gana = sum(ok(d[k][a]) and not ok(d[k][b]) for k in pares)
    pierde = sum(ok(d[k][b]) and not ok(d[k][a]) for k in pares)
    dif = defaultdict(list)
    for k in pares:
        dif[k[0]].append(tiempo(d[k][a]) - tiempo(d[k][b]))
    bases = sorted(dif); n = len(pares)
    media = sum(sum(v) for v in dif.values()) / n
    rng = random.Random(20261217); bs = []
    for _ in range(10000):
        muestra = [bases[rng.randrange(len(bases))] for _ in bases]
        tot = sum(sum(dif[b_]) for b_ in muestra); cnt = sum(len(dif[b_]) for b_ in muestra)
        bs.append(tot / cnt)
    bs.sort()
    return dict(gana=gana, pierde=pierde, p=p2(gana, gana + pierde), d=media, lo=bs[249], hi=bs[9749])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--b1", type=Path, default=AQUI / "resultados_fase2_brecha1.csv")
    ap.add_argument("--b23", type=Path, default=AQUI / "resultados_fase2_brecha23.csv")
    ap.add_argument("--salida", type=Path, default=AQUI / "informe_fase2.md")
    a = ap.parse_args()
    evs = (("Brecha 1", a.b1, BPP / "Cribado brecha 1/resultados_evaluacion_brecha1.csv", "guided",
            ["baseline", "extra_init", "random", "global"]),
           ("Brecha 2–3", a.b23, BPP / "Brecha 2-3/resultados_evaluacion_brecha23.csv", "iterativa",
            ["baseline", "guided", "aleatoria_iterativa", "global"]))
    out = ["# Fase 2: resultados", "", "Generado por `analizar_fase2.py`. Método = corrida de esta sesión.", ""]
    filas_csv = []
    for nombre, nuevo, previo, met, ctrls in evs:
        dn, dp = leer(nuevo), leer(previo)
        d = defaultdict(dict)
        for k, v in dp.items():
            for arm in ctrls:
                if arm in v and arm not in ("global", "aleatoria_iterativa"):
                    d[k][arm] = v[arm]
            d[k]["metodo_previo"] = v[met]
        for k, v in dn.items():
            for arm, r in v.items():
                d[k][arm if arm != met else "metodo"] = r
        claves = sorted(k for k in d if "metodo" in d[k] and all(c in d[k] for c in ctrls))
        faltan = len(dp) - len(claves)
        out += [f"## {nombre} ({len(claves)} pares" + (f"; faltan {faltan}" if faltan else "") + ")", ""]
        cert = {c: sum(ok(d[k][c]) for k in claves) for c in ["metodo"] + ctrls}
        out.append("Certificados a 75 s: " + ", ".join(f"{NOMBRES.get(c, 'método')} {v}" for c, v in cert.items()) + ".")
        out.append("")
        for fam, etq in ((None, "total"), ("separation-03", "0–3"), ("separation-01", "0–1")):
            ks = [k for k in claves if fam is None or k[1] == fam]
            if len(ks) < 5:
                out += [f"Familia {etq}: {len(ks)} par(es), sin análisis.", ""]; continue
            res = [comparar(ks, "metodo", c, d) for c in ctrls]
            for r, ph in zip(res, holm([r["p"] for r in res])):
                r["ph"] = ph
            out += [f"**Familia {etq} ({len(ks)} pares)**", "",
                    "| Control | Solo método | Solo control | p | p Holm | ΔRMST [IC 95 %] |", "|---|---:|---:|---:|---:|---|"]
            for c, r in zip(ctrls, res):
                out.append(f"| {NOMBRES[c]} | {r['gana']} | {r['pierde']} | {r['p']:.2g} | {r['ph']:.2g} | "
                           f"{r['d']:+.2f} s [{r['lo']:+.2f}; {r['hi']:+.2f}] |")
                filas_csv.append(dict(evaluacion=nombre, familia=etq, pares=len(ks), control=c, **{k_: (f"{v:.4g}" if isinstance(v, float) else v) for k_, v in r.items()}))
            out.append("")
        # pregunta 3 (solo brecha 1): iterativa frente a la guiada de esta sesión
        if nombre == "Brecha 1":
            r = comparar(claves, "iterativa", "metodo", d)
            cumple = r["pierde"] == 0 and r["hi"] <= 1.0
            out += ["**Un solo método (iterativa − guiada de esta sesión)**", "",
                    f"- Iterativa certifica {sum(ok(d[k]['iterativa']) for k in claves)}; guiada {cert['metodo']}.",
                    f"- Decisivos: {r['gana']} a favor de la iterativa, {r['pierde']} en contra (p = {r['p']:.2g}).",
                    f"- ΔRMST = {r['d']:+.2f} s [{r['lo']:+.2f}; {r['hi']:+.2f}].",
                    f"- **Regla (a) 0 pérdidas y (b) límite superior ≤ 1 s: {'SE CUMPLE → un solo método' if cumple else 'NO se cumple → se mantienen los dos'}.**", ""]
        # reproducibilidad
        cambia = [k for k in claves if ok(d[k]["metodo"]) != ok(d[k]["metodo_previo"])]
        dt = sorted(tiempo(d[k]["metodo"]) - tiempo(d[k]["metodo_previo"]) for k in claves
                    if ok(d[k]["metodo"]) and ok(d[k]["metodo_previo"]))
        out += ["**Reproducibilidad del método**", "",
                f"- Pares que cambian de certificado entre esta sesión y la evaluación: {len(cambia)}"
                + (f" ({', '.join(k[0] + ' ' + k[1] for k in cambia)})" if cambia else "") + ".",
                f"- Diferencia de tiempo en los certificados por ambas: mediana {dt[len(dt)//2]:+.2f} s, rango {dt[0]:+.2f} a {dt[-1]:+.2f} s." if dt else "- Sin pares certificados por ambas.", ""]
        # estados del brazo global
        est = Counter()
        for k in claves:
            est.update(json.loads(d[k]["global"]["statuses"]))
        acept = sum(int(d[k]["global"]["pasos"]) > 0 for k in claves)
        out += ["**Brazo global (CP-SAT, modelo completo)**", "",
                f"- Reparaciones aceptadas: {acept} de {len(claves)}. Estados de CP-SAT: {dict(est)}.", ""]
    a.salida.write_text("\n".join(out), encoding="utf-8")
    if filas_csv:
        with open(a.salida.with_suffix(".csv"), "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(filas_csv[0])); w.writeheader(); w.writerows(filas_csv)
    print("\n".join(out))


if __name__ == "__main__":
    main()
