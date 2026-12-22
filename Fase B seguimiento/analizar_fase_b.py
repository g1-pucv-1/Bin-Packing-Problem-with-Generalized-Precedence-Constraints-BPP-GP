"""Análisis prefijado de la fase B (PROTOCOLO.md, sección Análisis y lecturas).

Reutiliza las funciones de Fase 2/analizar_fase2.py (prueba del signo bilateral, Holm,
ΔRMST(75) con bootstrap de 10.000 remuestreos por instancia base, semilla 20261217).
Analiza lo que exista: b1, b2 y b3 son independientes.

Uso: python -I analizar_fase_b.py [--b1 resultados_b1.csv] [--b2-dir .] [--b3 resultados_b3.csv]
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from comun import AQUI, BPP, FASE2
import argparse, csv
from collections import Counter, defaultdict

from analizar_fase2 import comparar, holm, leer, ok, tiempo

NOM = {"baseline": "original", "extra_init": "inicialización ampliada", "random": "reparación aleatoria",
       "guided": "reparación de un paso", "global": "CP-SAT modelo completo",
       "aleatoria_iterativa": "iterativa aleatoria"}


def b1(ruta, out):
    filas = list(csv.DictReader(open(ruta, encoding="utf-8")))
    out += ["## B1. CP-SAT sobre el modelo completo con más presupuesto", ""]
    out.append(f"Pares: {len(filas)}. Incumbente igual al de la fase 2 (LB y UB): "
               f"{sum(r['mismo_incumbente'] == 'True' for r in filas)} de {len(filas)}.")
    out += ["", "| Grupo | Pares | Llegan a la LB a 0,75 / 5 / 20 s |", "|---|---:|---|"]
    grupos = (("Método ganaba, 0–3 (principal)", lambda r: r["gana_fase2"] == "metodo" and r["family"] == "separation-03"),
              ("Método ganaba, 0–1", lambda r: r["gana_fase2"] == "metodo" and r["family"] == "separation-01"),
              ("Global ganaba", lambda r: r["gana_fase2"] == "global"))
    principal = None
    for nombre, f in grupos:
        g = [r for r in filas if f(r)]
        c = [sum(r[f"lb_{t}s"] == "True" for r in g) for t in ("0.75", "5.0", "20.0")]
        out.append(f"| {nombre} | {len(g)} | {c[0]} / {c[1]} / {c[2]} |")
        if principal is None:
            principal = (len(g), c[2])
    n, k = principal
    if n:
        frac = k / n
        if frac <= 1 / 3:
            lect = "el modelo completo no alcanza al método ni con 20 s en la mayoría de los pares: el vecindario guiado no es solo una cuestión de presupuesto"
        elif frac >= 2 / 3:
            lect = "con más presupuesto el modelo completo alcanza al método: la ventaja del guiado es de eficiencia (llegar en ≤ 0,75 s)"
        else:
            lect = "mixta: con más presupuesto el modelo completo recupera parte de los pares"
        out += ["", f"**Lectura prefijada (principal, {k} de {n} = {frac:.0%} a 20 s):** {lect}.", ""]
    est = Counter(r["estado"] for r in filas)
    out += [f"Estados de CP-SAT: {dict(est)}.", ""]


def b2(dirb2, out):
    evs = (("Brecha 1", "brecha1", BPP / "Cribado brecha 1/resultados_evaluacion_brecha1.csv",
            ["baseline", "extra_init", "random", "global"]),
           ("Brecha 2–3", "brecha23", BPP / "Brecha 2-3/resultados_evaluacion_brecha23.csv",
            ["baseline", "guided", "aleatoria_iterativa", "global"]))
    out += ["## B2. Semillas de CP-SAT (método = iterativa guiada)", ""]
    for nombre, clave, previo, ctrls in evs:
        dp, df2 = leer(previo), leer(FASE2 / f"resultados_fase2_{clave}.csv")
        semillas = {1: {k: v["iterativa"] for k, v in df2.items()}}
        for s in (2, 3):
            r = dirb2 / f"resultados_b2_s{s}_{clave}.csv"
            if r.is_file():
                semillas[s] = {k: v["iterativa"] for k, v in leer(r).items()}
        out += [f"### {nombre}", "", "| Semilla | Certificados | " + " | ".join(f"frente a {NOM[c]}" for c in ctrls) + " |",
                "|---|---:|" + "---|" * len(ctrls)]
        robusta = True
        for s, met in sorted(semillas.items()):
            d = defaultdict(dict)
            for k, v in dp.items():
                for c in ctrls:
                    if c in v:
                        d[k][c] = v[c]
            for k, v in df2.items():
                for c in ("global", "aleatoria_iterativa"):
                    if c in v and c in ctrls:
                        d[k][c] = v[c]
            for k, r in met.items():
                d[k]["metodo"] = r
            ks = sorted(k for k in d if "metodo" in d[k] and all(c in d[k] for c in ctrls))
            res = [comparar(ks, "metodo", c, d) for c in ctrls]
            ph = holm([r["p"] for r in res])
            if s != 1 and (len(ks) < len(dp) or any(p >= 0.05 for p in ph)):
                robusta = False
            celdas = [f"{r['gana']}–{r['pierde']} (p Holm {p:.2g}; ΔRMST {r['d']:+.1f} s)" for r, p in zip(res, ph)]
            out.append(f"| {s}{' (fase 2)' if s == 1 else ''} | {sum(ok(d[k]['metodo']) for k in ks)} de {len(ks)} | " + " | ".join(celdas) + " |")
        comunes = set.intersection(*(set(m) for m in semillas.values()))
        cambian = [k for k in comunes if len({ok(m[k]) for m in semillas.values()}) > 1]
        out += ["", f"Pares que cambian de certificado entre semillas: {len(cambian)} de {len(comunes)}."]
        if len(semillas) == 3:
            out.append(f"**Lectura prefijada:** {'robusta: con cada semilla nueva el método supera a cada control con p Holm < 0,05' if robusta else 'NO robusta: con alguna semilla nueva el método no supera a algún control con p Holm < 0,05'}.")
        out.append("")


def b3(ruta, out):
    d = leer(ruta)
    ks = sorted(k for k, v in d.items() if all(a in v for a in ("baseline", "iterativa", "aleatoria_iterativa")))
    out += ["## B3. Réplica fuera de la muestra (250 ítems, familia 0–3)", "",
            f"Pares con brecha 1–3 en el cribado y los tres brazos: {len(ks)}.",
            "Certificados a 75 s: " + ", ".join(f"{NOM.get(a, 'método')} {sum(ok(d[k][a]) for k in ks)}"
                                               for a in ("iterativa", "baseline", "aleatoria_iterativa")) + ".", "",
            "| Control | Solo método | Solo control | p | p Holm | ΔRMST [IC 95 %] |", "|---|---:|---:|---:|---:|---|"]
    res = [comparar(ks, "iterativa", c, d) for c in ("baseline", "aleatoria_iterativa")]
    ph = holm([r["p"] for r in res])
    for c, r, p in zip(("baseline", "aleatoria_iterativa"), res, ph):
        out.append(f"| {NOM[c]} | {r['gana']} | {r['pierde']} | {r['p']:.2g} | {p:.2g} | {r['d']:+.2f} s [{r['lo']:+.2f}; {r['hi']:+.2f}] |")
    if any(r["gana"] + r["pierde"] < 6 for r in res):
        lect = "potencia insuficiente (menos de 6 casos decisivos en alguna comparación): se informa como descriptivo"
    elif all(p < 0.05 for p in ph) and all(r["gana"] > r["pierde"] for r in res):
        lect = "se replica: el método supera al original y a la iterativa aleatoria con p Holm < 0,05"
    else:
        lect = "no se replica en alguna comparación: se informa tal cual"
    out += ["", f"**Lectura prefijada:** {lect}.", ""]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--b1", type=Path, default=AQUI / "resultados_b1.csv")
    ap.add_argument("--b2-dir", type=Path, default=AQUI)
    ap.add_argument("--b3", type=Path, default=AQUI / "resultados_b3.csv")
    ap.add_argument("--salida", type=Path, default=AQUI / "informe_fase_b.md")
    a = ap.parse_args()
    out = ["# Fase B: resultados", "", "Generado por `analizar_fase_b.py` con el análisis prefijado de `PROTOCOLO.md`.", ""]
    if a.b1.is_file():
        b1(a.b1, out)
    if any(a.b2_dir.glob("resultados_b2_s*_*.csv")):
        b2(a.b2_dir, out)
    if a.b3.is_file():
        b3(a.b3, out)
    a.salida.write_text("\n".join(out), encoding="utf-8")
    print("\n".join(out))


if __name__ == "__main__":
    main()
