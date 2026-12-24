"""Analisis prefijado (PROTOCOLO.md). Uso: python -I analizar.py lista.csv resultados_exp38.csv resultados_bmils.csv [salida.md]"""
import csv, sys, random
from pathlib import Path
A = Path(__file__).resolve().parent; sys.path.insert(0, str(A.parent / "Respuesta revision/Fase 2"))
from analizar_fase2 import leer, holm, p2, ok, comparar
L = list(csv.DictReader(open(sys.argv[1], encoding="utf-8"))); D = leer(sys.argv[2]); E = leer(sys.argv[3])
for k, v in E.items(): D.setdefault(k, {}).update(v)
BR = ("original", "haz", "bmils", "expulsion"); NOM = dict(original="PrecPack", haz="Cotas + haz", bmils="Cotas + BM-ILS", expulsion="Cotas + expulsión")
K = [(r["instance"], r["family"]) for r in L]; T = [k for k in K if len(D.get(k, {})) == 4]; n = {(r["instance"], r["family"]): r["n"] for r in L}
lo = lambda k, b: int(D[k][b]["lower"]); up = lambda k, b: int(D[k][b]["upper"]); g = lambda k, b: up(k, b) - lo(k, b)
def med(v): v = sorted(v); m = len(v); return (v[(m - 1) // 2] + v[m // 2]) / 2
for k in T: assert max(lo(k, b) for b in BR) <= min(up(k, b) for b in BR), ("cotas incompatibles", k)
def comp(f, a, c):
    d = [f(k, a) - f(k, c) for k in T]; x, y = sum(z < 0 for z in d), sum(z > 0 for z in d); r = random.Random(20261224); m = sorted(sum(r.choices(d, k=len(d))) / len(d) for _ in range(10000)); return x, len(d) - x - y, y, p2(x, x + y), sum(d) / len(d), m[250], m[9749]
o = ["# BM-ILS como control de la expulsión: resultados", "", f"{len(K)} pares; {len(K) - len(T)} sin los cuatro brazos (excluidos).", "", "| Grupo | Pares | " + " | ".join(f"{NOM[b]}: cerrados / brecha mediana" for b in BR) + " |", "|---|---:|" + "---:|" * 4]
G = [("**Total**", T)] + [(f"Familia {f}", [k for k in T if k[1] == s]) for f, s in (("0–1", "separation-01"), ("0–3", "separation-03"))] + [(f"{m} ítems", [k for k in T if n[k] == m]) for m in ("500", "750", "1000")]
for nom, ks in G:
    if ks: o.append(f"| {nom} | {len(ks)} | " + " | ".join(f"{sum(ok(D[k][b]) for k in ks)} / {med([g(k, b) for k in ks]):g}" for b in BR) + " |")
r = comparar(T, "expulsion", "bmils", D); a, i, b, p, m, x, y = comp(g, "expulsion", "bmils"); h = holm([r["p"], p])
o += ["", "## Confirmatorio: expulsión frente a BM-ILS (Holm sobre las dos)", "", "| Medida | A favor / en contra | p | p Holm | Diferencia [IC 95 %] |", "|---|---:|---:|---:|---|",
      f"| Certificados a 75 s | {r['gana']} / {r['pierde']} | {r['p']:.2g} | {h[0]:.2g} | ΔRMST {r['d']:+.2f} s [{r['lo']:+.2f}; {r['hi']:+.2f}] |", f"| Brecha final | {a} / {b} ({i} iguales) | {p:.2g} | {h[1]:.2g} | media {m:+.2f} [{x:+.2f}; {y:+.2f}] |", ""]
def lect(f, c, q): return "NO CONCLUYENTE" if q >= .05 else "GANA LA EXPULSIÓN" if f > c else "GANA BM-ILS"
o += [f"**Lectura prefijada, certificados:** {lect(r['gana'], r['pierde'], h[0])}.", "", f"**Lectura prefijada, brecha:** {lect(a, b, h[1])}.", "", "## Descriptivo", "", "| BM-ILS frente a | UB menor / igual / mayor | Brecha menor / igual / mayor |", "|---|---|---|"]
for c in ("original", "haz"): u, q = comp(up, "bmils", c), comp(g, "bmils", c); o.append(f"| {NOM[c]} | {u[0]} / {u[1]} / {u[2]} | {q[0]} / {q[1]} / {q[2]} |")
s = "\n".join(o); print(s); (Path(sys.argv[4]).write_text(s + "\n", encoding="utf-8") if len(sys.argv) > 4 else None)
