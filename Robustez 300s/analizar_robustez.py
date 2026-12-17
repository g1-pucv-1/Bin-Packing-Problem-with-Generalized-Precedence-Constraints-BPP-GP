"""Análisis prefijado de la prueba de robustez a 300 s (PROTOCOLO.md, sección Análisis)."""
from pathlib import Path
import csv, sys, math, statistics as st
from collections import defaultdict, Counter
sys.stdout.reconfigure(encoding="utf-8")
AQUI = Path(__file__).resolve().parent; RAIZ = AQUI.parent
L = 300.0
FUENTES = {"brecha1": (RAIZ / "Cribado brecha 1/resultados_evaluacion_brecha1.csv", "guided"),
           "brecha23": (RAIZ / "Brecha 2-3/resultados_evaluacion_brecha23.csv", "iterativa")}
def t(r):  # tiempo hasta certificado o None
    return float(r["solver_s"]) if r["status"] == "OPTIMAL" and float(r["solver_s"]) <= L else None
lista = {(r["instance"], r["family"]): r for r in csv.DictReader(open(AQUI / "lista_robustez.csv", encoding="utf-8"))}
res = defaultdict(dict)
for r in csv.DictReader(open(AQUI / "resultados_robustez.csv", encoding="utf-8")):
    res[(r["instance"], r["family"])][r["arm"]] = r
assert set(res) == set(lista) and all(len(v) == 2 for v in res.values())
def binom2(k, n):  # prueba del signo bilateral
    if n == 0: return 1.0
    m = min(k, n - k); return min(1.0, 2 * sum(math.comb(n, i) for i in range(m + 1)) / 2 ** n)
print("Corridas sin memoria por brazo:", Counter(a for v in res.values() for a, r in v.items() if r["status"] == "MEMORY_LIMIT"))
print("Estados:", Counter((a if a == "baseline" else "metodo", r["status"]) for v in res.values() for a, r in v.items()))
for conj, (ruta, met) in FUENTES.items():
    print(f"\n===== {conj} (método {met}) =====")
    sub = {k: v for k, v in res.items() if lista[k]["conjunto"] == conj}
    for clase in ("decisivo", "ninguno"):
        ks = [k for k in sub if lista[k]["clase75"] == clase]
        tb = [t(sub[k]["baseline"]) for k in ks]; tm = [t(sub[k][met]) for k in ks]
        cb = [x for x in tb if x is not None]; cm = [x for x in tm if x is not None]
        print(f"{clase}: {len(ks)} pares | original certifica {len(cb)}"
              + (f" (mediana {st.median(cb):.1f} s, rango {min(cb):.1f}-{max(cb):.1f})" if cb else "")
              + f" | método certifica {len(cm)}" + (f" (mediana {st.median(cm):.1f} s)" if cm else ""))
        mem = Counter(a for k in ks for a, r in sub[k].items() if r["status"] == "MEMORY_LIMIT")
        print("   sin memoria:", dict(mem))
        if clase == "decisivo":
            perd = [k for k in ks if t(sub[k][met]) is None]
            if perd: print("   ¡método no certificó a 300 s!:", perd)
            for k, x in zip(ks, tb):
                if x is not None: print(f"   original alcanza {k[0]} {k[1]} en {x:.1f} s (método {t(sub[k][met]):.1f} s)")
        else:
            for k, a, b in zip(ks, tb, tm):
                if a is not None or b is not None:
                    print(f"   {k[0]} {k[1]}: original {a}, método {b}")
    # población completa: 107-subconjunto con 300 s + resto con 75 s
    ev = defaultdict(dict)
    for r in csv.DictReader(open(ruta, encoding="utf-8")):
        ev[(r["instance"], r["family"])][r["arm"]] = r
    for alcance, keys in (("solo los pares de la prueba", list(sub)), ("población completa", list(ev))):
        tb, tm = [], []
        for k in keys:
            if k in sub: b, m = t(sub[k]["baseline"]), t(sub[k][met])
            else:
                b, m = t(ev[k]["baseline"]), t(ev[k][met])
                assert b is not None, k
                if m is None: print("   aviso: método sin certificado a 75 s y original sí:", k)
            tb.append(b); tm.append(m)
        mg = sum(1 for b, m in zip(tb, tm) if m is not None and b is None)
        bg = sum(1 for b, m in zip(tb, tm) if b is not None and m is None)
        rb = sum(min(b if b is not None else L, L) for b in tb) / len(tb)
        rm = sum(min(m if m is not None else L, L) for m in tm) / len(tm)
        print(f"{alcance} ({len(keys)} pares): certifica original {sum(b is not None for b in tb)}, método {sum(m is not None for m in tm)}; "
              f"decisivos {mg}-{bg}, p signo {binom2(mg, mg + bg):.2g}; RMST(300) original {rb:.2f} s, método {rm:.2f} s, Δ {rm - rb:+.2f} s")
