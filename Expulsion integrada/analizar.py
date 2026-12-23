"""Analisis prefijado (PROTOCOLO.md). Uso: python -I analizar.py lista.csv resultados.csv [salida.md]"""
import csv, sys, random
from pathlib import Path
A = Path(__file__).resolve().parent; sys.path.insert(0, str(A.parent / "Respuesta revision/Fase 2"))
from analizar_fase2 import leer, holm, p2, ok, comparar
L = list(csv.DictReader(open(sys.argv[1], encoding="utf-8"))); D = leer(sys.argv[2]); BR = ("original", "haz", "expulsion"); NOM = dict(original="PrecPack", haz="Cotas + haz", expulsion="Cotas + expulsión"); M = "expulsion"
K = [(r["instance"], r["family"]) for r in L]; T = [k for k in K if len(D.get(k, {})) == 3]; n = {(r["instance"], r["family"]): r["n"] for r in L}
lo = lambda k, b: int(D[k][b]["lower"]); up = lambda k, b: int(D[k][b]["upper"]); g = lambda k, b: up(k, b) - lo(k, b)
def med(v): v = sorted(v); m = len(v); return (v[(m - 1) // 2] + v[m // 2]) / 2
for k in T: assert max(lo(k, b) for b in BR) <= min(up(k, b) for b in BR), ("cotas incompatibles", k)
def comp(f, c):
    d = [f(k, M) - f(k, c) for k in T]; a, b = sum(x < 0 for x in d), sum(x > 0 for x in d); r = random.Random(20261224)
    m = sorted(sum(r.choices(d, k=len(d))) / len(d) for _ in range(10000)); return a, len(d) - a - b, b, p2(a, a + b), sum(d) / len(d), m[250], m[9749]
o = ["# Expulsión integrada en PrecPack: resultados", "", f"{len(K)} pares; {len(K) - len(T)} sin los tres brazos (excluidos del análisis).", "", "| Grupo | Pares | " + " | ".join(f"{NOM[b]}: cerrados / brecha mediana" for b in BR) + " |", "|---|---:|" + "---:|" * 3]
G = [("**Total**", T)] + [(f"Familia {f}", [k for k in T if k[1] == s]) for f, s in (("0–1", "separation-01"), ("0–3", "separation-03"))] + [(f"{m} ítems", [k for k in T if n[k] == m]) for m in ("500", "750", "1000")]
for nom, ks in G:
    if ks: o.append(f"| {nom} | {len(ks)} | " + " | ".join(f"{sum(ok(D[k][b]) for k in ks)} / {med([g(k, b) for k in ks]):g}" for b in BR) + " |")
P = []; o += ["", "## Comparaciones confirmatorias (Holm sobre las cuatro)", "", "| Medida | Control | A favor / en contra | p | p Holm | Diferencia [IC 95 %] |", "|---|---|---:|---:|---:|---|"]
for c in ("original", "haz"):
    r = comparar(T, M, c, D); P.append(("Certificados a 75 s", c, r["gana"], r["pierde"], r["p"], f"ΔRMST {r['d']:+.2f} s [{r['lo']:+.2f}; {r['hi']:+.2f}]"))
    a, i, b, p, m, x, y = comp(g, c); P.append(("Brecha final", c, a, b, p, f"media {m:+.2f} [{x:+.2f}; {y:+.2f}]"))
h = holm([x[4] for x in P]); si = {(x[0][:3], x[1]): q < .05 and x[2] > x[3] for x, q in zip(P, h)}
o += [f"| {x[0]} | {NOM[x[1]]} | {x[2]} / {x[3]} | {x[4]:.2g} | {q:.2g} | {x[5]} |" for x, q in zip(P, h)]
def lect(m): a, b = si[m, "original"], si[m, "haz"]; return "SUPERA A LOS DOS CONTROLES" if a and b else "SUPERA A PRECPACK, NO AL HAZ" if a else "SOLO SUPERA AL HAZ" if b else "NO SUPERA A NINGUNO"
o += ["", f"**Lectura prefijada, certificados:** {lect('Cer')}.", "", f"**Lectura prefijada, brecha:** {lect('Bre')}.", "", "## Descriptivo", "", "| Medida | Control | Menor / igual / mayor | Diferencia media [IC 95 %] |", "|---|---|---|---|"]
for nom, f in (("UB", up), ("LB (mayor es mejor)", lo)):
    for c in ("original", "haz"): a, i, b, p, m, x, y = comp(f, c); o.append(f"| {nom} | {NOM[c]} | {a} / {i} / {b} | {m:+.2f} [{x:+.2f}; {y:+.2f}] |")
o += ["", f"Pico de memoria: {max(int(D[k][b]['peak_bytes']) for k in T for b in BR) / 2**30:.1f} GiB."]
s = "\n".join(o); print(s); (Path(sys.argv[3]).write_text(s + "\n", encoding="utf-8") if len(sys.argv) > 3 else None)
