"""Analisis prefijado (PROTOCOLO.md). Uso: python -I analizar.py lista.csv resultados.csv [salida.md]"""
import csv, sys, random
from pathlib import Path
A = Path(__file__).resolve().parent; sys.path.insert(0, str(A.parent / "Respuesta revision/Fase 2"))
from analizar_fase2 import leer, holm, p2
L = list(csv.DictReader(open(sys.argv[1], encoding="utf-8"))); D = leer(sys.argv[2]); BR = ("original", "haz", "ventanas"); NOM = dict(original="PrecPack", haz="Cota + haz", ventanas="Cota + ventanas")
K = [(r["instance"], r["family"]) for r in L]; T = [k for k in K if len(D.get(k, {})) == 3]; n = {(r["instance"], r["family"]): r["n"] for r in L}
lo = lambda k, b: int(D[k][b]["lower"]); up = lambda k, b: int(D[k][b]["upper"]); g = lambda k, b: up(k, b) - lo(k, b)
def med(v): v = sorted(v); m = len(v); return (v[(m - 1) // 2] + v[m // 2]) / 2
for k in T: assert max(lo(k, b) for b in BR) <= min(up(k, b) for b in BR), ("cotas incompatibles", k)
def comp(ks, f, c):
    d = [f(k, "ventanas") - f(k, c) for k in ks]; a, b = sum(x < 0 for x in d), sum(x > 0 for x in d); r = random.Random(20261223)
    m = sorted(sum(r.choices(d, k=len(d))) / len(d) for _ in range(10000)); return a, len(d) - a - b, b, p2(a, a + b), sum(d) / len(d), m[250], m[9749]
o = ["# Ítems grandes con PrecPack integrado: resultados", "", f"{len(K)} pares; {len(K) - len(T)} sin los tres brazos (excluidos del análisis).", "", "## Brecha final y cierres", "", "| Grupo | Pares | " + " | ".join(f"{NOM[b]}: brecha mediana (cerrados)" for b in BR) + " |", "|---|---:|" + "---:|" * 3]
G = [("**Total**", T)] + [(f"Familia {f}", [k for k in T if k[1] == s]) for f, s in (("0–1", "separation-01"), ("0–3", "separation-03"))] + [(f"{m} ítems", [k for k in T if n[k] == m]) for m in ("500", "750", "1000")]
for nom, ks in G:
    if ks: o.append(f"| {nom} | {len(ks)} | " + " | ".join(f"{med([g(k, b) for k in ks]):g} ({sum(D[k][b]['status'] == 'OPTIMAL' for k in ks)})" for b in BR) + " |")
o += ["", "## Ventanas frente a cada control", "", "| Medida | Control | Menor / igual / mayor | p | Diferencia media [IC 95 %] |", "|---|---|---|---:|---|"]; P = []
for nom, f in (("**Brecha final (principal)**", g), ("UB", up), ("LB (mayor es mejor)", lo)):
    for c in ("original", "haz"):
        a, i, b, p, m, x, y = comp(T, f, c); o.append(f"| {nom} | {NOM[c]} | {a} / {i} / {b} | {p:.2g} | {m:+.2f} [{x:+.2f}; {y:+.2f}] |")
        if f is g: P.append((p, a > b))
h = holm([p for p, _ in P]); si = [p < .05 and s for p, s in zip(h, (s for _, s in P))]
o += ["", f"p Holm de la medida principal: {h[0]:.2g} frente a PrecPack y {h[1]:.2g} frente al haz.", "", "**Lectura prefijada:** " + ("SUPERA A LOS DOS CONTROLES" if all(si) else "SUPERA A PRECPACK, NO AL HAZ" if si[0] else "SOLO SUPERA AL HAZ" if si[1] else "NO SUPERA A NINGUNO") + ".", "",
      f"Cerrados solo con ventanas y no por PrecPack: {sum(D[k]['ventanas']['status'] == 'OPTIMAL' != D[k]['original']['status'] for k in T)}; al revés: {sum(D[k]['original']['status'] == 'OPTIMAL' != D[k]['ventanas']['status'] for k in T)}. Pico de memoria: {max(int(D[k][b]['peak_bytes']) for k in T for b in BR) / 2**30:.1f} GiB."]
s = "\n".join(o); print(s); (Path(sys.argv[3]).write_text(s + "\n", encoding="utf-8") if len(sys.argv) > 3 else None)
