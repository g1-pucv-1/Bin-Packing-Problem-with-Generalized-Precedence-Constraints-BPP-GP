"""Analisis prefijado (PROTOCOLO.md). Uso: python -I analizar.py resultados.csv [salida.md]"""
import sys
from pathlib import Path
A = Path(__file__).resolve().parent; B = A.parent; sys.path.insert(0, str(B / "Respuesta revision/Fase 2"))
from analizar_fase2 import leer, ok, comparar
import statistics as st
d = leer(sys.argv[1]); BR = ("baseline", "global", "haz"); K = sorted(k for k in d if all(b in d[k] for b in BR)); o = ["# Evaluación integrada: resultados", "", f"Pares completos: {len(K)}.", ""]; R = {}
for fam, nom in (("separation-03", "0–3 (principal)"), ("separation-01", "0–1 (secundaria)"), (None, "Total (secundario)")):
    ks = [k for k in K if fam in (None, k[1])]
    if not ks: continue
    gap = lambda b: st.median(int(d[k][b]["upper"]) - int(d[k][b]["lower"]) for k in ks)
    o += [f"## {nom}: {len(ks)} pares", "", "Certificados: " + ", ".join(f"{n} {sum(ok(d[k][b]) for k in ks)}" for b, n in zip(BR, ("original", "CP-SAT global", "haz"))) + ". Brecha final mediana: " + ", ".join(f"{gap(b):g}" for b in BR) + f". La regla no aplicó en {sum('NO_APLICA' in d[k]['global']['statuses'] for k in ks)}.", "",
          "| Comparación | A favor | En contra | p | ΔRMST [IC 95 %] |", "|---|---:|---:|---:|---|"]
    for a, b, n in (("global", "baseline", "Global − original"), ("global", "haz", "Global − haz"), ("haz", "baseline", "Haz − original")):
        r = comparar(ks, a, b, d); R[fam, n] = r; o.append(f"| {n} | {r['gana']} | {r['pierde']} | {r['p']:.2g} | {r['d']:+.2f} s [{r['lo']:+.2f}; {r['hi']:+.2f}] |")
    o.append("")
r = R.get(("separation-03", "Global − original")); h = R.get(("separation-03", "Global − haz"))
if r:
    si = lambda r: r["p"] < .05 and r["gana"] > r["pierde"]
    L = "SE CONFIRMA: el global supera al original en 0–3" if si(r) else "POTENCIA INSUFICIENTE (menos de 6 casos decisivos)" if r["gana"] + r["pierde"] < 6 else "NO SE CONFIRMA"
    if si(r): L += "; " + ("CP-SAT supera además al haz" if si(h) else "no se demuestra ventaja de CP-SAT sobre el haz")
    o.append(f"**Lectura prefijada:** {L}.")
s = "\n".join(o); print(s); (Path(sys.argv[2]).write_text(s + "\n", encoding="utf-8") if len(sys.argv) > 2 else None)
