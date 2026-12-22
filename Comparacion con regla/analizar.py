"""Analisis prefijado (PROTOCOLO.md). Uso: python -I analizar.py resultados.csv [salida.md]"""
import sys
from pathlib import Path
A = Path(__file__).resolve().parent; B = A.parent; F2 = B / "Respuesta revision/Fase 2"; sys.path.insert(0, str(F2))
from analizar_fase2 import leer, ok, comparar, holm
nuevo = leer(sys.argv[1]); o = ["# Reparación frente a PrecPack con la regla: resultados", ""]; P = []; todo = {}
for ev, nom, previo in (("brecha1", "Brecha 1", B / "Cribado brecha 1/resultados_evaluacion_brecha1.csv"), ("brecha23", "Brecha 2–3", B / "Brecha 2-3/resultados_evaluacion_brecha23.csv")):
    f2, pr = leer(F2 / f"resultados_fase2_{ev}.csv"), leer(previo); d = {}
    for k in f2:
        v = nuevo.get(k, {}); usa = "regla" in v and "regla_rep" in v
        d[k] = dict(control=v["regla"] if usa else pr[k]["baseline"], metodo=v["regla_rep"] if usa else f2[k]["iterativa"], original=pr[k]["baseline"], previo=f2[k]["iterativa"], nuevo=usa)
    todo.update({(k[0], k[1]): v for k, v in d.items()}); K = sorted(d)
    o += [f"## {nom}: {len(K)} pares ({sum(d[k]['nuevo'] for k in K)} corridos de nuevo)", "", "Certificados: " + ", ".join(f"{n} {sum(ok(d[k][b]) for k in K)}" for b, n in (("original", "original"), ("control", "original + regla"), ("previo", "reparación"), ("metodo", "regla + reparación"))) + ".", "",
          "| Grupo | Pares | Solo con reparación | Solo sin ella | p | ΔRMST [IC 95 %] |", "|---|---:|---:|---:|---:|---|"]
    for fam, g in ((None, "Total"), ("separation-03", "0–3"), ("separation-01", "0–1")):
        ks = [k for k in K if fam in (None, k[1])]
        if len(ks) < 5: continue
        r = comparar(ks, "metodo", "control", d); o.append(f"| {g} | {len(ks)} | {r['gana']} | {r['pierde']} | {r['p']:.2g} | {r['d']:+.2f} s [{r['lo']:+.2f}; {r['hi']:+.2f}] |")
        if fam is None: P.append(r)
    o.append("")
h = holm([r["p"] for r in P]); si = [p < .05 and r["gana"] > r["pierde"] for p, r in zip(h, P)]
o.append(f"p Holm: brecha 1 {h[0]:.2g}, brecha 2–3 {h[1]:.2g}.\n\n**Lectura prefijada:** " + ("SE SOSTIENE en las dos evaluaciones" if all(si) else f"SE SOSTIENE SOLO en brecha {'1' if si[0] else '2–3'}" if any(si) else "NO SE SOSTIENE") + ".")
s = "\n".join(o); print(s); (Path(sys.argv[2]).write_text(s + "\n", encoding="utf-8") if len(sys.argv) > 2 else None)
