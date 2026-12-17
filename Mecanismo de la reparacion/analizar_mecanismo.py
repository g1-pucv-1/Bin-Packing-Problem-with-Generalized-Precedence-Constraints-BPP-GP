"""Mecanismo de la reparación: análisis de datos existentes, sin corridas nuevas.

Lee los resultados por corrida de la evaluación y del diseño con brecha 1, y la
clasificación del diagnóstico de los pares sin certificar. Imprime tablas en
Markdown.
"""
import collections
import csv
import json
import statistics
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
RAIZ = Path(__file__).resolve().parent.parent
CRIBADO = RAIZ / "Cribado brecha 1"
CONJUNTOS = {"evaluacion": CRIBADO / "resultados_evaluacion_brecha1.csv",
             "diseno": CRIBADO / "resultados_diseno_brecha1.csv"}
BRAZOS = ["baseline", "extra_init", "random", "guided"]
NOMBRE = {"baseline": "Original", "extra_init": "Inic. ampliada",
          "random": "Aleatoria", "guided": "Guiada"}
LIMITE = 75.0


def pares(ruta):
    filas = list(csv.DictReader(open(ruta, encoding="utf-8")))
    p = collections.defaultdict(dict)
    for f in filas:
        p[(f["instance"], f["family"])][f["arm"]] = f
    # solo pares con brecha 1 al correr el punto de reparación
    return {k: d for k, d in p.items()
            if d["guided"]["hook_lb"] and
            int(d["guided"]["hook_ub"]) == int(d["guided"]["hook_lb"]) + 1}


def t(f):
    return float(f["solver_s"]) if f["status"] == "OPTIMAL" else LIMITE


def med(v):
    return statistics.median(v) if v else float("nan")


def q(v, p):
    v = sorted(v)
    return v[min(len(v) - 1, int(p * len(v)))] if v else float("nan")


def fmt(x, d=2):
    return f"{x:.{d}f}".replace(".", ",")


diag = {}
ruta_diag = RAIZ / "Diagnostico sin certificar" / "diagnostico.csv"
for f in csv.DictReader(open(ruta_diag, encoding="utf-8")):
    diag[(f["conjunto"], f["instance"], f["family"])] = f["clase"]

for nombre, ruta in CONJUNTOS.items():
    P = pares(ruta)
    print(f"\n## Conjunto: {nombre} ({len(P)} pares con brecha 1 en el punto de reparación)\n")

    # 1. Vías de certificación
    print("### 1. Cómo certifica cada brazo\n")
    print("| Brazo | Solución en la LB, sin reparación | Solución en la LB, por reparación"
          " | Sube la LB hasta la UB | Sin certificar |")
    print("|---|---:|---:|---:|---:|")
    for a in BRAZOS:
        c = collections.Counter()
        for d in P.values():
            f, g = d[a], d["guided"]
            if f["status"] != "OPTIMAL":
                c["abierto"] += 1
            elif f["upper"] == g["hook_lb"]:
                c["rep" if f["repair_ub"] else "lb"] += 1
            elif f["upper"] == g["hook_ub"]:
                c["ub"] += 1
            else:
                c["otro"] += 1
        assert not c["otro"]
        print(f"| {NOMBRE[a]} | {c['lb']} | {c['rep']} | {c['ub']} | {c['abierto']} |")

    # 2. Aceptadas frente a no aceptadas
    print("\n### 2. Qué pasa cuando la reparación se acepta y cuando no\n")
    print("| Brazo | Aceptadas | Certifican | Tiempo mediano (máx.) | Original en esos pares:"
          " certifica / mediana | No aceptadas: mismo estado que el original | Δ tiempo mediano"
          " (p90) frente al original, ambos certifican |")
    print("|---|---:|---:|---|---|---:|---|")
    for a in ["random", "guided"]:
        acc = [d for d in P.values() if d[a]["repair_ub"]]
        na = [d for d in P.values() if not d[a]["repair_ub"]]
        ta = [t(d[a]) for d in acc]
        tb = [t(d["baseline"]) for d in acc]
        mismo = sum(d[a]["status"] == d["baseline"]["status"] for d in na)
        dt = [t(d[a]) - t(d["baseline"]) for d in na
              if d[a]["status"] == "OPTIMAL" and d["baseline"]["status"] == "OPTIMAL"]
        print(f"| {NOMBRE[a]} | {len(acc)} | {sum(d[a]['status'] == 'OPTIMAL' for d in acc)}"
              f" | {fmt(med(ta))} s ({fmt(max(ta))} s)"
              f" | {sum(d['baseline']['status'] == 'OPTIMAL' for d in acc)} / {fmt(med(tb))} s"
              f" | {mismo}/{len(na)} | {fmt(med(dt))} s ({fmt(q(dt, .9))} s) |")

    # 3. Guiada frente a aleatoria
    ga = {k for k, d in P.items() if d["guided"]["repair_ub"]}
    ra = {k for k, d in P.items() if d["random"]["repair_ub"]}
    gw = [k for k, d in P.items()
          if d["guided"]["status"] == "OPTIMAL" and d["random"]["status"] != "OPTIMAL"]
    rw = [k for k, d in P.items()
          if d["random"]["status"] == "OPTIMAL" and d["guided"]["status"] != "OPTIMAL"]
    print("\n### 3. Guiada frente a aleatoria\n")
    print(f"- Aceptadas por ambas: {len(ga & ra)}; solo por la guiada: {len(ga - ra)};"
          f" solo por la aleatoria: {len(ra - ga)}.")
    print(f"- La guiada certifica y la aleatoria no: {len(gw)} pares; en"
          f" {sum(k in ga - ra for k in gw)} de ellos solo la guiada aceptó una reparación."
          f" Al revés: {len(rw)}.")
    print("\n| Estrato | Pares | Aceptadas guiada | Aceptadas aleatoria | Guiada gana a aleatoria |")
    print("|---|---:|---:|---:|---:|")
    estr = collections.defaultdict(lambda: [0, 0, 0, 0])
    for k, d in P.items():
        e = (int(d["guided"]["n"]), k[1])
        estr[e][0] += 1
        estr[e][1] += k in ga
        estr[e][2] += k in ra
        estr[e][3] += k in gw
    for e in sorted(estr):
        v = estr[e]
        print(f"| {e[0]} · {e[1]} | {v[0]} | {v[1]} | {v[2]} | {v[3]} |")

    # 4. Resultado de los intentos
    print("\n### 4. Resultado de los intentos de vecindario\n")
    print("| Brazo | Intentos | WINDOW_INFEASIBLE | CAPACITY_INFEASIBLE | INFEASIBLE (CP-SAT)"
          " | UNKNOWN | BUILD_LIMIT | Solución | Intentos hasta aceptar, mediana |")
    print("|---|---:|---:|---:|---:|---:|---:|---:|---:|")
    for a in ["random", "guided"]:
        c = collections.Counter()
        for d in P.values():
            c.update(json.loads(d[a]["statuses"]))
        tot = sum(c.values())
        pct = lambda s: f"{100 * c[s] / tot:.0f} %"
        sol = c["OPTIMAL"] + c["FEASIBLE"]
        ia = med([int(d[a]["attempts"]) for d in P.values() if d[a]["repair_ub"]])
        print(f"| {NOMBRE[a]} | {tot} | {pct('WINDOW_INFEASIBLE')} | {pct('CAPACITY_INFEASIBLE')}"
              f" | {pct('INFEASIBLE')} | {pct('UNKNOWN')} | {pct('BUILD_LIMIT')} | {sol}"
              f" | {fmt(ia, 0)} |")

    # 5. Fallos de la guiada
    print("\n### 5. Reparaciones guiadas no aceptadas\n")
    print("| Grupo | Pares | Agotan el presupuesto de 0,75 s | Agotan los 36 intentos"
          " | Intentos, mediana | INFEASIBLE | WINDOW_INFEASIBLE | UNKNOWN o BUILD_LIMIT |")
    print("|---|---:|---:|---:|---:|---:|---:|---:|")
    grupos = collections.defaultdict(list)
    for k, d in P.items():
        g = d["guided"]
        if g["repair_ub"]:
            continue
        if g["status"] == "OPTIMAL":
            grupos["Certifica igual (BBR)"].append(g)
        else:
            clase = diag.get((nombre, k[0], k[1]), "?")
            grupos[f"Sin certificar, clase {clase}"].append(g)
    for nombre_g in sorted(grupos):
        fs = grupos[nombre_g]
        c = collections.Counter()
        for f in fs:
            c.update(json.loads(f["statuses"]))
        tot = sum(c.values()) or 1
        print(f"| {nombre_g} | {len(fs)} | {sum(float(f['repair_s']) >= 0.74 for f in fs)}"
              f" | {sum(int(f['attempts']) >= 36 for f in fs)}"
              f" | {fmt(med([int(f['attempts']) for f in fs]), 0)}"
              f" | {100 * c['INFEASIBLE'] / tot:.0f} % | {100 * c['WINDOW_INFEASIBLE'] / tot:.0f} %"
              f" | {100 * (c['UNKNOWN'] + c['BUILD_LIMIT']) / tot:.0f} % |")
