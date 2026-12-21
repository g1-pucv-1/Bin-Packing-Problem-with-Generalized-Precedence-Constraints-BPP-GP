"""A4: por qué la familia 0–1 no responde a la reparación.

Análisis posterior con datos existentes, sin corridas nuevas. Lee:
- el cribado de los 3.150 pares (cota y solución en el punto de reparación);
- la evaluación con brecha 1 (151 pares) y el diseño (92 pares);
- el diagnóstico de los pares sin certificar;
- las instancias Otto y los grafos BPP-GP, para medir la estructura de cada par.

Para cada par calcula dos cotas simples:
- cota de capacidad: ceil(suma de pesos / C);
- cota de camino: 1 + el camino más largo del grafo con pesos t_ij.
y la holgura en la LB: (LB·C − suma de pesos) / C, en posiciones.

Escribe estructura_pares.csv y imprime las tablas en Markdown.
"""
import collections
import csv
import json
import math
import statistics
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent
DATOS = Path("C:/Users/ignac/Documents/Codex/2026-12-11/ne/work/PrecPack/data")
CRIBADO = RAIZ / "Cribado brecha 1"
LIMITE = 75.0
FAM = {"separation-01": "0–1", "separation-03": "0–3"}


def leer_instancia(n, inst):
    ruta = DATOS / "instances" / "otto" / f"n_{int(n):04d}" / f"{inst}.txt"
    sec, C, w = None, None, {}
    for linea in open(ruta, encoding="utf-8"):
        s = linea.strip()
        if not s or s.startswith("#"):
            continue
        if s.startswith("<"):
            sec = s
            continue
        if sec == "<cycle time>":
            C = int(s)
        elif sec == "<task times>":
            i, p = s.split()
            w[int(i)] = int(p)
    return C, w


def leer_grafo(fam, n, inst):
    ruta = DATOS / "bpp-gp-graphs" / fam / f"n_{int(n):04d}" / f"{inst}.graph"
    lineas = [l.split() for l in open(ruta) if l.strip()]
    return [(int(a), int(b), int(t)) for a, b, t in lineas[1:]]


def camino_mas_largo(nodos, arcos):
    suc = collections.defaultdict(list)
    grado = collections.Counter()
    for a, b, t in arcos:
        suc[a].append((b, t))
        grado[b] += 1
    dist = {v: 0 for v in nodos}
    cola = [v for v in nodos if grado[v] == 0]
    while cola:
        v = cola.pop()
        for b, t in suc[v]:
            dist[b] = max(dist[b], dist[v] + t)
            grado[b] -= 1
            if grado[b] == 0:
                cola.append(b)
    return max(dist.values())


def clase_brecha(g):
    return "0" if g == 0 else "1" if g == 1 else "2–3" if g <= 3 else "≥4"


def med(v):
    return statistics.median(v) if v else float("nan")


def fmt(x, d=2):
    return "—" if x != x else f"{x:.{d}f}".replace(".", ",")


def pct(a, b):
    return f"{a}/{b} ({100 * a / b:.0f} %)" if b else "—"


# ---------- estructura de los 3.150 pares ----------
estructura = {}
cache = {}
for f in csv.DictReader(open(CRIBADO / "cribado_completo.csv", encoding="utf-8")):
    n, fam, inst = f["n"], f["family"], f["instance"]
    if (n, inst) not in cache:
        cache[(n, inst)] = leer_instancia(n, inst)
    C, w = cache[(n, inst)]
    arcos = leer_grafo(fam, n, inst)
    suma = sum(w.values())
    lb_cap = math.ceil(suma / C)
    lb_cam = 1 + camino_mas_largo(list(w), arcos)
    lb, ub = int(f["lb_init"]), int(f["ub_init"])
    estructura[(inst, fam)] = dict(
        n=int(n), family=fam, instance=inst, C=C, suma=suma, arcos=len(arcos),
        arcos_t0=sum(t == 0 for *_, t in arcos), lb_cap=lb_cap, lb_camino=lb_cam,
        lb_init=lb, ub_init=ub, gap_init=ub - lb,
        holgura_lb=(lb * C - suma) / C, lb_sobre_cap=lb - lb_cap,
        lb_sobre_camino=lb - lb_cam, status_cribado=f["final_status"])

with open(AQUI / "estructura_pares.csv", "w", newline="", encoding="utf-8") as fh:
    campos = list(next(iter(estructura.values())))
    wr = csv.DictWriter(fh, fieldnames=campos)
    wr.writeheader()
    wr.writerows(estructura.values())

print("# A4: por qué la familia 0–1 no responde a la reparación\n")
print("Análisis posterior con datos existentes; no son hipótesis fijadas de antemano.\n")

# ---------- 1. brecha inicial por familia ----------
print("## 1. Brecha en el punto de reparación (cribado de 3.150 pares)\n")
print("| Familia | Pares | Brecha 0 | Brecha 1 | Brecha 2–3 | Brecha ≥4 | Brecha mediana si ≥4 (p10–p90) |")
print("|---|---:|---:|---:|---:|---:|---|")
for fam in FAM:
    E = [e for e in estructura.values() if e["family"] == fam]
    c = collections.Counter(clase_brecha(e["gap_init"]) for e in E)
    g4 = sorted(e["gap_init"] for e in E if e["gap_init"] >= 4)
    p = lambda q: g4[int(q * (len(g4) - 1))]
    print(f"| {FAM[fam]} | {len(E)} | {c['0']} | {c['1']} | {c['2–3']} | {c['≥4']} | {med(g4):.0f} ({p(.1)}–{p(.9)}) |")

# ---------- 2. qué cota es activa ----------
print("\n## 2. Qué determina la cota inferior en el punto de reparación\n")
print("LB igual a la cota de capacidad, igual a la de camino, o por encima de ambas (la eleva PrecPack).\n")
print("| Familia | Brecha | Pares | LB = capacidad | LB = camino | LB > ambas | Holgura en la LB, mediana (posiciones) |")
print("|---|---|---:|---:|---:|---:|---:|")
for fam in FAM:
    for cb in ["0", "1", "2–3", "≥4"]:
        E = [e for e in estructura.values() if e["family"] == fam and clase_brecha(e["gap_init"]) == cb]
        if not E:
            continue
        cap = sum(e["lb_sobre_cap"] == 0 for e in E)
        cam = sum(e["lb_sobre_camino"] == 0 for e in E)
        ninguna = sum(e["lb_sobre_cap"] > 0 and e["lb_sobre_camino"] > 0 for e in E)
        print(f"| {FAM[fam]} | {cb} | {len(E)} | {pct(cap, len(E))} | {pct(cam, len(E))} | {pct(ninguna, len(E))} | {fmt(med([e['holgura_lb'] for e in E]))} |")

# ---------- 3. evaluación y diseño con brecha 1 ----------
diag = {}
for f in csv.DictReader(open(RAIZ / "Diagnostico sin certificar" / "diagnostico.csv", encoding="utf-8")):
    diag[(f["conjunto"], f["instance"], f["family"])] = f["clase"]


def pares(ruta):
    p = collections.defaultdict(dict)
    for f in csv.DictReader(open(ruta, encoding="utf-8")):
        p[(f["instance"], f["family"])][f["arm"]] = f
    return p


filas_par = []
for conjunto, ruta in [("evaluacion", CRIBADO / "resultados_evaluacion_brecha1.csv"),
                       ("diseno", CRIBADO / "resultados_diseno_brecha1.csv")]:
    for (inst, fam), d in pares(ruta).items():
        g, b, e = d["guided"], d["baseline"], estructura[(inst, fam)]
        st = json.loads(g["statuses"]) if g["statuses"] else {}
        filas_par.append(dict(
            conjunto=conjunto, family=fam, n=e["n"], instance=inst,
            brecha_hook=(int(g["hook_ub"]) - int(g["hook_lb"])) if g["hook_lb"] else None,
            original_cert=b["status"] == "OPTIMAL", guiada_cert=g["status"] == "OPTIMAL",
            original_lb_sube=b["status"] == "OPTIMAL" and int(b["upper"]) < int(g["hook_ub"] or 0) and False,
            aceptada=bool(g["repair_ub"]), intentos=int(g["attempts"] or 0),
            agota_presupuesto=float(g["repair_s"] or 0) >= 0.74, statuses=st,
            holgura=e["holgura_lb"], lb_cap=e["lb_sobre_cap"] == 0,
            lb_camino=e["lb_sobre_camino"] == 0,
            clase_diag=diag.get((conjunto, inst, fam), ""),
            lower_final=int(b["lower"]), upper_final=int(b["upper"]),
            hook_lb=int(g["hook_lb"]) if g["hook_lb"] else None))

print("\n## 3. La reparación guiada con brecha 1, por familia\n")
for conjunto in ["evaluacion", "diseno"]:
    print(f"### Conjunto: {conjunto}\n")
    print("| Familia | Pares | Original certifica | Guiada certifica | Reparación aceptada | Agota 0,75 s | Intentos, mediana | INFEASIBLE | WINDOW_INF. | CAPACITY_INF. | UNKNOWN o BUILD |")
    print("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for fam in FAM:
        F = [f for f in filas_par if f["conjunto"] == conjunto and f["family"] == fam and f["brecha_hook"] == 1]
        tot = collections.Counter()
        for f in F:
            tot.update(f["statuses"])
        s = sum(tot.values()) or 1
        pc = lambda k: f"{100 * tot[k] / s:.0f} %"
        print(f"| {FAM[fam]} | {len(F)} | {pct(sum(f['original_cert'] for f in F), len(F))} | {pct(sum(f['guiada_cert'] for f in F), len(F))} | "
              f"{pct(sum(f['aceptada'] for f in F), len(F))} | {pct(sum(f['agota_presupuesto'] and not f['aceptada'] for f in F), len(F))} | "
              f"{med([f['intentos'] for f in F]):.0f} | {pc('INFEASIBLE')} | {pc('WINDOW_INFEASIBLE')} | {pc('CAPACITY_INFEASIBLE')} | "
              f"{100 * (tot['UNKNOWN'] + tot['BUILD_LIMIT']) / s:.0f} % |")
    print()

# ---------- 4. holgura y cota activa frente a la aceptación ----------
print("## 4. ¿Explica la estructura la diferencia? (evaluación + diseño, brecha 1)\n")
F1 = [f for f in filas_par if f["brecha_hook"] == 1]
print("| Familia | Cota activa | Pares | Reparación aceptada | Guiada certifica | Original certifica | Holgura mediana |")
print("|---|---|---:|---:|---:|---:|---:|")
for fam in FAM:
    for nombre, cond in [("capacidad", lambda f: f["lb_cap"]),
                         ("camino (no capacidad)", lambda f: f["lb_camino"] and not f["lb_cap"]),
                         ("ninguna de las dos", lambda f: not f["lb_cap"] and not f["lb_camino"])]:
        F = [f for f in F1 if f["family"] == fam and cond(f)]
        if not F:
            continue
        print(f"| {FAM[fam]} | {nombre} | {len(F)} | {pct(sum(f['aceptada'] for f in F), len(F))} | "
              f"{pct(sum(f['guiada_cert'] for f in F), len(F))} | {pct(sum(f['original_cert'] for f in F), len(F))} | {fmt(med([f['holgura'] for f in F]))} |")

print("\nAceptación según la holgura en la LB (terciles de todos los pares con brecha 1):\n")
hs = sorted(f["holgura"] for f in F1)
cortes = [hs[len(hs) // 3], hs[2 * len(hs) // 3]]
print(f"Cortes: {fmt(cortes[0])} y {fmt(cortes[1])} posiciones.\n")
print("| Familia | Holgura baja | Holgura media | Holgura alta |")
print("|---|---:|---:|---:|")
for fam in FAM:
    celdas = []
    for lo, hi in [(-1, cortes[0]), (cortes[0], cortes[1]), (cortes[1], 1e9)]:
        F = [f for f in F1 if f["family"] == fam and lo < f["holgura"] <= hi]
        celdas.append(pct(sum(f["aceptada"] for f in F), len(F)))
    print(f"| {FAM[fam]} | " + " | ".join(celdas) + " |")

# ---------- 5. pares sin certificar: clases del diagnóstico ----------
print("\n## 5. Pares que la guiada no certificó (diagnóstico)\n")
print("A: existe solución en la LB; B: la LB no es óptima; C: sin decidir.\n")
print("| Familia | Sin certificar | A | B | C | Sin diagnóstico |")
print("|---|---:|---:|---:|---:|---:|")
for fam in FAM:
    F = [f for f in F1 if f["family"] == fam and not f["guiada_cert"]]
    c = collections.Counter(f["clase_diag"] or "—" for f in F)
    print(f"| {FAM[fam]} | {len(F)} | {c['A']} | {c['B']} | {c['C']} | {c['—']} |")

# ---------- 6. cómo certifica el original ----------
print("\n## 6. Cómo certifica el original los pares con brecha 1\n")
print("Encontrando una solución en la LB del punto de reparación, o subiendo la LB.\n")
print("| Familia | Pares | Certifica en la LB del punto de reparación | Certifica con LB mayor | Sin certificar |")
print("|---|---:|---:|---:|---:|")
for fam in FAM:
    F = [f for f in F1 if f["family"] == fam]
    en_lb = sum(f["original_cert"] and f["upper_final"] == f["hook_lb"] for f in F)
    sube = sum(f["original_cert"] and f["upper_final"] > f["hook_lb"] for f in F)
    print(f"| {FAM[fam]} | {len(F)} | {pct(en_lb, len(F))} | {pct(sube, len(F))} | {pct(len(F) - en_lb - sube, len(F))} |")
