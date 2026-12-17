"""Prueba fuera de PrecPack: reparación guiada que recorre todas las posiciones.

Casos: los 52 pares con brecha 1 que la guiada no certificó a 75 s (31 de
evaluación y 21 de diseño), con la asignación final de la guiada como
incumbente (UB = LB + 1).

Variantes (mismo vecindario guiado y mismo subproblema de piloto_otto.py):
  actual  run_arm original: 12 posiciones, rondas de 24, 48 y 80 ítems, 0,75 s
          (control: debería fallar, como falló dentro de PrecPack).
  todas   todas las posiciones en el orden de candidate_deletions, rondas de
          24, 48 y 80 ítems, hasta --presupuesto s (por defecto 10).

Registra si encuentra una solución con UB - 1 posiciones (validada), el tiempo,
el intento, la ronda y el lugar de la posición eliminada en el orden.

Uso: python -I probar_todas_posiciones.py [--presupuesto 10] [--procesos 4]
"""
import argparse, csv, json, sys, time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

AQUI = Path(__file__).resolve().parent
BPP = AQUI.parent
TRABAJO = Path("C:/Users/ignac/Documents/Codex/2026-12-11/ne/work")
for ruta in (BPP / "Medicion", BPP / "Prueba Piloto", TRABAJO / "pydeps"):
    if str(ruta) not in sys.path:
        sys.path.insert(0, str(ruta))
sys.stdout.reconfigure(encoding="utf-8")
from evaluar_75 import paths  # noqa: E402
from piloto_otto import (Instance, read_solution, run_arm, candidate_deletions,  # noqa: E402
                         neighborhood, repair)

CRIBADO = BPP / "Cribado brecha 1"
FUENTES = (("evaluacion", CRIBADO / "resultados_evaluacion_brecha1.csv"),
           ("diseno", CRIBADO / "resultados_diseno_brecha1.csv"))
CLASES = BPP / "Diagnostico sin certificar" / "diagnostico.csv"


def casos():
    clase = {(r["conjunto"], r["instance"], r["family"]): r["clase"]
             for r in csv.DictReader(open(CLASES, encoding="utf-8"))}
    out = []
    for conj, f in FUENTES:
        for r in csv.DictReader(open(f, encoding="utf-8")):
            if r["arm"] == "guided" and r["status"] != "OPTIMAL":
                out.append(dict(conjunto=conj, n=int(r["n"]), family=r["family"],
                                instance=r["instance"], lb=int(r["lower"]), ub=int(r["upper"]),
                                clase=clase[(conj, r["instance"], r["family"])],
                                assignment=str(CRIBADO / r["assignment"].replace("\\", "/"))))
    return out


def todas(inst, bins, presupuesto):
    inicio = time.perf_counter()
    fin = inicio + presupuesto
    ranked, occupants, crossing = candidate_deletions(inst, bins)
    cuenta = Counter()
    intento = 0
    for ronda, objetivo in enumerate((24, 48, 80)):
        for lugar, quitar in enumerate(ranked, 1):
            if time.perf_counter() >= fin:
                return None, cuenta, intento, None
            intento += 1
            tam = max(objetivo, len(occupants[quitar]))
            movibles = neighborhood(bins, quitar, occupants, crossing, tam, None)
            estado, sol = repair(inst, bins, quitar, movibles, fin)
            cuenta[estado] += 1
            if sol is not None:
                return sol, cuenta, intento, dict(ronda=objetivo, lugar=lugar,
                                                  s=time.perf_counter() - inicio,
                                                  posiciones=len(ranked))
    return None, cuenta, intento, dict(agoto="lista", s=time.perf_counter() - inicio)


def correr(c, presupuesto):
    items, graph = paths(TRABAJO / "PrecPack", c["n"], c["family"], c["instance"])
    inst = Instance.read(items, graph)
    bins = read_solution(Path(c["assignment"]), c["n"])
    inst.validate(bins, c["ub"])
    assert max(bins) == c["ub"] == c["lb"] + 1
    fila = {k: c[k] for k in ("conjunto", "n", "family", "instance", "lb", "ub", "clase")}
    sol, cuenta, s, quitada = run_arm(inst, bins, 0.75, None)
    fila.update(actual_ok=quitada is not None and max(sol) == c["ub"] - 1,
                actual_intentos=sum(cuenta.values()))
    sol, cuenta, intentos, info = todas(inst, bins, presupuesto)
    ok = sol is not None
    if ok:
        inst.validate(sol, c["ub"] - 1)
    info = info or {}
    fila.update(todas_ok=ok, todas_intentos=intentos, todas_s=round(info.get("s", presupuesto), 3),
                todas_ronda=info.get("ronda", ""), todas_lugar=info.get("lugar", ""),
                posiciones=len(candidate_deletions(inst, bins)[0]),
                todas_agoto_lista=info.get("agoto") == "lista",
                todas_estados=json.dumps(dict(cuenta)))
    if ok:
        (AQUI / "soluciones").mkdir(exist_ok=True)
        (AQUI / "soluciones" / f"{c['conjunto']}_{c['family']}_{c['instance']}.json").write_text(json.dumps(sol))
    print(fila, flush=True)
    return fila


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--presupuesto", type=float, default=10)
    ap.add_argument("--procesos", type=int, default=4)
    ap.add_argument("--solo", type=int)
    ap.add_argument("--salida", type=Path, default=AQUI / "todas_posiciones.csv")
    a = ap.parse_args()
    lista = casos()
    if a.solo:
        lista = lista[:a.solo]
    print(f"{len(lista)} casos", flush=True)
    with ProcessPoolExecutor(a.procesos) as ex:
        filas = list(ex.map(correr, lista, [a.presupuesto] * len(lista)))
    filas.sort(key=lambda r: (r["conjunto"], r["n"], r["family"], r["instance"]))
    with open(a.salida, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(filas[0]))
        w.writeheader(); w.writerows(filas)
    print("actual:", sum(f["actual_ok"] for f in filas), "todas:", sum(f["todas_ok"] for f in filas),
          "de", len(filas), flush=True)


if __name__ == "__main__":
    main()
