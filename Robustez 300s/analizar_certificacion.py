"""Tiempo hasta el primer certificado de optimalidad, con censura a 75 s.

Lee un CSV con una fila por (instance, family, arm), con el formato de
evaluar_75.py, y escribe un informe en Markdown y la curva de certificación.

Definiciones:
  * Evento: la corrida termina con status OPTIMAL y lower == upper dentro del límite L.
    PrecPack se detiene al certificar, así que su tiempo (solver_s) es el tiempo
    hasta el certificado. Incluye la reparación, porque PrecPack la espera con su reloj.
  * Censura: toda corrida sin certificado dentro de L se registra como "> L".
    Una corrida OPTIMAL con solver_s > L también se censura y se marca.
  * Métrica principal: tiempo medio restringido RMST(L) = media de min(T, L).
    Con censura única en L, es el área sobre la curva de certificación.
  * Comparación pareada por (instance, family) frente al brazo de referencia.
    Intervalo bootstrap remuestreando instancias base, con sus dos familias juntas.

Uso:
  python analizar_certificacion.py RESULTADOS.csv [--ref baseline] [--salida informe.md]
"""

from collections import defaultdict
from math import comb, exp, log
from pathlib import Path
import argparse
import csv
import random
import sys

sys.stdout.reconfigure(encoding="utf-8")

ORDEN_BRAZOS = ("baseline", "extra_init", "random", "guided", "iterativa")
NOMBRES = {"baseline": "Original", "extra_init": "Inicialización ampliada",
           "random": "Reparación aleatoria", "guided": "Reparación guiada",
           "iterativa": "Reparación iterativa"}
CORTES = (5, 30, 75)
TOLERANCIA_LIMITE = 0.5  # s por sobre L antes de marcar la corrida


def leer(ruta, limite):
    corridas, avisos = {}, []
    with open(ruta, newline="", encoding="utf-8") as archivo:
        for fila in csv.DictReader(archivo):
            familia = fila.get("family", "separation-03")
            clave = (fila["instance"], familia)
            t = float(fila["solver_s"])
            lower, upper = int(fila["lower"]), int(fila["upper"])
            optimo = fila["status"] == "OPTIMAL"
            if optimo and lower != upper:
                raise SystemExit(f"{clave} {fila['arm']}: OPTIMAL con lower != upper")
            if t > limite + TOLERANCIA_LIMITE:
                avisos.append(f"{fila['instance']} {familia} {fila['arm']}: "
                              f"{t:.2f} s supera el límite de {limite:g} s")
            evento = optimo and t <= limite
            corridas[(clave, fila["arm"])] = {
                "n": int(fila["n"]), "family": familia, "base": fila["instance"],
                "evento": evento, "t": min(t, limite), "lower": lower, "upper": upper,
                "repair_s": float(fila.get("repair_s") or 0),
                "repair_ok": bool(fila.get("repair_ub")),
            }
    return corridas, avisos


def media_geom_desplazada(valores, desplazamiento=1.0):
    return exp(sum(log(v + desplazamiento) for v in valores) / len(valores)) - desplazamiento


def prueba_signo(ganadas, perdidas):
    """Valor p bilateral exacto de la prueba del signo."""
    m = ganadas + perdidas
    if m == 0:
        return 1.0
    k = min(ganadas, perdidas)
    return min(1.0, 2 * sum(comb(m, i) for i in range(k + 1)) / 2 ** m)


def bootstrap_por_base(diferencias, repeticiones=10000, semilla=20261214):
    """IC 95 % de la diferencia media remuestreando bases (con sus familias)."""
    por_base = defaultdict(list)
    for base, d in diferencias:
        por_base[base].append(d)
    bases = list(por_base)
    rng = random.Random(semilla)
    medias = []
    for _ in range(repeticiones):
        muestra = [d for b in rng.choices(bases, k=len(bases)) for d in por_base[b]]
        medias.append(sum(muestra) / len(muestra))
    medias.sort()
    return medias[int(0.025 * repeticiones)], medias[int(0.975 * repeticiones) - 1]


def tabla_brazos(corridas, brazos, casos, limite):
    filas = ["| Brazo | " + " | ".join(f"Certificadas a {c} s" for c in CORTES)
             + f" | RMST({limite:g} s) | Media geom. despl. (1 s) |",
             "|---|" + "---:|" * (len(CORTES) + 2)]
    for brazo in brazos:
        r = [corridas[(c, brazo)] for c in casos]
        cortes = [sum(x["evento"] and x["t"] <= c for x in r) for c in CORTES]
        rmst = sum(x["t"] for x in r) / len(r)
        sgm = media_geom_desplazada([x["t"] for x in r])
        filas.append(f"| {NOMBRES.get(brazo, brazo)} | "
                     + " | ".join(f"{k}/{len(r)}" for k in cortes)
                     + f" | {rmst:.2f} s | {sgm:.2f} s |")
    return filas


def comparar(corridas, casos, brazo, ref):
    """Clasifica cada caso y devuelve el resumen pareado."""
    solo_brazo, solo_ref, ninguno = [], [], 0
    ambos = []
    diferencias = []
    for c in casos:
        a, b = corridas[(c, brazo)], corridas[(c, ref)]
        diferencias.append((a["base"], a["t"] - b["t"]))
        if a["evento"] and b["evento"]:
            ambos.append(a["t"] - b["t"])
        elif a["evento"]:
            solo_brazo.append(c[0])
        elif b["evento"]:
            solo_ref.append(c[0])
        else:
            ninguno += 1
    media = sum(d for _, d in diferencias) / len(diferencias)
    ic = bootstrap_por_base(diferencias)
    return solo_brazo, solo_ref, ambos, ninguno, media, ic


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("resultados", type=Path)
    parser.add_argument("--ref", default="baseline")
    parser.add_argument("--limite", type=float, default=75.0)
    parser.add_argument("--salida", type=Path)
    parser.add_argument("--curva", type=Path, help="CSV con la fracción certificada por segundo")
    args = parser.parse_args()

    corridas, avisos = leer(args.resultados, args.limite)
    replicas = {k[0]: v for k, v in corridas.items() if k[1] == "baseline_rep"}
    corridas = {k: v for k, v in corridas.items() if k[1] != "baseline_rep"}
    brazos =[b for b in ORDEN_BRAZOS if any(k[1] == b for k in corridas)]
    brazos += sorted({k[1] for k in corridas} - set(brazos))
    casos = sorted({k[0] for k in corridas})
    incompletos = [c for c in casos if any((c, b) not in corridas for b in brazos)]
    if incompletos:
        raise SystemExit(f"Casos sin todos los brazos: {incompletos[:5]}")

    out = [f"# Tiempo hasta certificado · {args.resultados.name}", "",
           f"{len(casos)} casos × {len(brazos)} brazos, límite {args.limite:g} s. "
           "Las corridas sin certificado cuentan como censuradas en el límite.", "",
           "## Por brazo", ""]
    out += tabla_brazos(corridas, brazos, casos, args.limite)

    grupos = sorted({(corridas[(c, args.ref)]["n"], corridas[(c, args.ref)]["family"])
                     for c in casos})
    if len(grupos) > 1:
        for n, familia in grupos:
            sub = [c for c in casos if corridas[(c, args.ref)]["n"] == n and c[1] == familia]
            out += ["", f"### {n} ítems · {familia} ({len(sub)} casos)", ""]
            out += tabla_brazos(corridas, brazos, sub, args.limite)

    out += ["", f"## Comparación pareada frente a {NOMBRES.get(args.ref, args.ref)}", "",
            "| Brazo | Solo el brazo certifica | Solo la referencia certifica | Prueba del signo (p) "
            "| Ambos certifican: Δ mediana | Ninguno | Δ RMST medio [IC 95 % por base] |",
            "|---|---:|---:|---:|---:|---:|---|"]
    detalle = []
    for brazo in brazos:
        if brazo == args.ref:
            continue
        sb, sr, ambos, ninguno, media, (lo, hi) = comparar(corridas, casos, brazo, args.ref)
        ambos.sort()
        mediana = f"{ambos[len(ambos) // 2]:+.2f} s" if ambos else "—"
        out.append(f"| {NOMBRES.get(brazo, brazo)} | {len(sb)} | {len(sr)} | "
                   f"{prueba_signo(len(sb), len(sr)):.3f} | {mediana} | {ninguno} | "
                   f"{media:+.2f} s [{lo:+.2f}; {hi:+.2f}] |")
        if sb or sr:
            detalle.append(f"- {NOMBRES.get(brazo, brazo)}: certifica solo el brazo en "
                           f"{', '.join(sb) or 'ninguno'}; solo la referencia en "
                           f"{', '.join(sr) or 'ninguno'}.")
    out += ["", "Δ negativo significa que el brazo certifica antes que la referencia."]
    out += [""] + detalle if detalle else []

    out += ["", "## Costo de la reparación", "",
            "| Brazo | Intentos con tiempo > 0 | Reparaciones aceptadas | Tiempo medio de reparación |",
            "|---|---:|---:|---:|"]
    for brazo in brazos:
        r = [corridas[(c, brazo)] for c in casos]
        usados = [x["repair_s"] for x in r if x["repair_s"] > 0]
        if usados:
            out.append(f"| {NOMBRES.get(brazo, brazo)} | {len(usados)} | "
                       f"{sum(x['repair_ok'] for x in r)} | {sum(usados) / len(usados):.3f} s |")

    if replicas:
        dif = []
        discordantes = 0
        for c, rep in replicas.items():
            orig = corridas[(c, "baseline")]
            discordantes += orig["evento"] != rep["evento"]
            if orig["evento"] and rep["evento"]:
                dif.append(abs(orig["t"] - rep["t"]))
        dif.sort()
        out += ["", "## Ruido: original repetido", "",
                f"{len(replicas)} casos con dos corridas del original. "
                f"Certificado distinto entre repeticiones: {discordantes}."]
        if dif:
            out.append(f"Con ambos certificados ({len(dif)} casos), |Δ| mediana "
                       f"{dif[len(dif) // 2]:.2f} s y máxima {dif[-1]:.2f} s.")

    if avisos:
        out +=["", "## Avisos", ""] + [f"- {a}" for a in avisos]

    texto = "\n".join(out) + "\n"
    if args.salida:
        args.salida.write_text(texto, encoding="utf-8")
    print(texto)

    if args.curva:
        with args.curva.open("w", newline="", encoding="utf-8") as archivo:
            escritor = csv.writer(archivo)
            escritor.writerow(["t_s"] + brazos)
            for t in range(int(args.limite) + 1):
                escritor.writerow([t] + [
                    round(sum(corridas[(c, b)]["evento"] and corridas[(c, b)]["t"] <= t
                              for c in casos) / len(casos), 4) for b in brazos])


if __name__ == "__main__":
    main()
