"""Analisis prefijado (PROTOCOLO.md). Uso: python -I analizar.py lista.csv resultados.csv [salida.md]"""
import csv, sys
from pathlib import Path
A = Path(__file__).resolve().parent; B = A.parent; sys.path.insert(0, str(B / "Respuesta revision/Fase 2"))
from analizar_fase2 import leer, ok, comparar, holm
L = list(csv.DictReader(open(sys.argv[1], encoding="utf-8"))); D = leer(sys.argv[2])
previa = {r["instance"]: int(r["ub"]) - int(r["lb"]) for r in csv.DictReader(open(B / "Mecanismo CP-SAT/poblacion.csv", encoding="utf-8")) if r["family"] == "separation-03"}
o = ["# Réplica con desfases nuevos: resultados", ""]; P = []
for ev, nom in (("brecha1", "Brecha 1"), ("brecha23", "Brecha 2–3")):
    T = [r for r in L if r["evaluacion"] == ev]; K = [(r["instance"], r["family"]) for r in T if len(D.get((r["instance"], r["family"]), {})) == 2]; n = {(r["instance"], r["family"]): r["n"] for r in T}
    dis = [k for k in K if all(D[k][b]["status"] == "OPTIMAL" for b in D[k]) and len({D[k][b]["upper"] for b in D[k]}) > 1]
    o += [f"## {nom}", "", f"{len(T)} pares; {len(T) - len(K)} con falla. Óptimos discordantes entre brazos: {len(dis)}.", "", "| Grupo | Pares | Con regla | Con regla y reparación | Solo con reparación | Solo sin ella | p | ΔRMST [IC 95 %] |", "|---|---:|---:|---:|---:|---:|---:|---|"]
    for g, ks in [("**Total**", K), ("Bases sin brecha 1–3 original", [k for k in K if not 1 <= previa[k[0]] <= 3]), ("Bases con brecha 1–3 original", [k for k in K if 1 <= previa[k[0]] <= 3])] + [(f"{m} ítems", [k for k in K if n[k] == m]) for m in ("500", "750", "1000")]:
        if not ks: continue
        r = comparar(ks, "regla_rep", "regla", D); o.append(f"| {g} | {len(ks)} | {sum(ok(D[k]['regla']) for k in ks)} | {sum(ok(D[k]['regla_rep']) for k in ks)} | {r['gana']} | {r['pierde']} | {r['p']:.2g} | {r['d']:+.2f} s [{r['lo']:+.2f}; {r['hi']:+.2f}] |")
        if g == "**Total**": P.append((r, len(T) - len(K)))
    o.append("")
h = holm([r["p"] for r, _ in P]); si = [p < .05 and r["gana"] > r["pierde"] for p, (r, _) in zip(h, P)]; no = [p < .05 and r["gana"] < r["pierde"] for p, (r, _) in zip(h, P)]; dec = [r["gana"] + r["pierde"] for r, _ in P]
o += ["p Holm: " + ", ".join(f"{n} {p:.2g} ({d} casos decisivos)" for n, p, d in zip(("brecha 1", "brecha 2–3"), h, dec)) + ".", "", "**Lectura prefijada:** " + ("SE CONFIRMA en las dos" if all(si) else "EN CONTRA en alguna" if any(no) else f"SE CONFIRMA SOLO en brecha {'1' if si[0] else '2–3'}" if any(si) else "NO SE CONFIRMA") + "." + ("" if min(dec) >= 7 else " Hay una comparación con menos de 7 casos decisivos: potencia insuficiente en ella.")]
s = "\n".join(o); print(s); (Path(sys.argv[3]).write_text(s + "\n", encoding="utf-8") if len(sys.argv) > 3 else None)
