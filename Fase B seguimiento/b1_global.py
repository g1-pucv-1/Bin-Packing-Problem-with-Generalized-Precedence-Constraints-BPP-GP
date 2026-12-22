"""B1: CP-SAT sobre el modelo completo con más presupuesto (PROTOCOLO.md).

Para cada par de lista_b1.csv:
  1. captura el incumbente de PrecPack en el punto de reparación (mismo procedimiento
     que Familia 0-1/capturar_incumbentes.py: 75 s, 24 GiB, se detiene en la línea REPAIR);
  2. corre reparar_global (Fase 2/reparacion_fase2.py) sin cambios: horizonte = LB,
     pista = incumbente, 1 worker, random_seed 1, con un presupuesto de 20 s.
El modelo es de factibilidad: CP-SAT se detiene en la primera solución, que tiene LB
posiciones y por tanto certifica. Los cortes a 0,75, 5 y 20 s se leen del tiempo hasta
esa solución (incluida la construcción del modelo), en una sola corrida.

Uso: python -I b1_global.py --work corridas_b1 --results resultados_b1.csv --cores 0 2 4 6 [--solo N] [--presupuesto 20]
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import comun  # noqa: F401  (rutas)
from comun import AQUI, REPO
import argparse, csv, json, multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor, as_completed

from evaluar_75 import init_worker, paths, save
from piloto_otto import Instance
from reparacion_fase2 import reparar_global
from capturar_incumbentes import capturar

CORTES = (0.75, 5.0, 20.0)


def caso(work, presupuesto, fila):
    n, fam, nombre = int(fila["n"]), fila["family"], fila["instance"]
    inc = capturar(work / "incumbentes", n, fam, nombre)
    destino = work / "global" / fam / nombre
    destino.mkdir(parents=True, exist_ok=True)
    archivo = destino / "b1.json"
    if archivo.is_file():
        return json.loads(archivo.read_text())
    out = dict(evaluacion=fila["evaluacion"], n=n, family=fam, instance=nombre, gana_fase2=fila["gana"],
               hook_lb_fase2=int(fila["hook_lb"]), hook_ub_fase2=int(fila["hook_ub"]),
               lb=inc["lb"], ub=inc["ub"], mismo_incumbente=None, estado="", llega_lb=False, t_lb="",
               segundos="", **{f"lb_{c}s": False for c in CORTES})
    if inc["bins"] is None:
        out["estado"] = "SIN_PUNTO_DE_REPARACION"
    else:
        out["mismo_incumbente"] = (inc["lb"], inc["ub"]) == (out["hook_lb_fase2"], out["hook_ub_fase2"])
        items, grafo = paths(REPO, n, fam, nombre)
        inst = Instance.read(items, grafo)
        sol, estados, seg, pasos = reparar_global(inst, inc["bins"], inc["lb"], presupuesto)
        out.update(estado=",".join(f"{k}:{v}" for k, v in sorted(estados.items())), segundos=round(seg, 3))
        if pasos:
            inst.validate(sol, inc["lb"])
            (destino / "solucion.json").write_text(json.dumps(sol))
            out.update(llega_lb=True, t_lb=round(seg, 3), **{f"lb_{c}s": seg <= c for c in CORTES})
    archivo.write_text(json.dumps(out))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lista", type=Path, default=AQUI / "lista_b1.csv")
    ap.add_argument("--work", type=Path, required=True)
    ap.add_argument("--results", type=Path, required=True)
    ap.add_argument("--cores", type=int, nargs="+", required=True)
    ap.add_argument("--presupuesto", type=float, default=20.0)
    ap.add_argument("--solo", type=int)
    a = ap.parse_args()
    filas = list(csv.DictReader(open(a.lista, encoding="utf-8")))
    if a.solo:
        filas = filas[:a.solo]
    ctx = mp.get_context("spawn"); q = ctx.Queue()
    for c in a.cores:
        q.put(c)
    res, fallas = [], 0
    with ProcessPoolExecutor(len(a.cores), mp_context=ctx, initializer=init_worker, initargs=(q,)) as ex:
        futs = {ex.submit(caso, a.work, a.presupuesto, f): f for f in filas}
        for f in as_completed(futs):
            try:
                r = f.result(); res.append(r)
                print(r["instance"], r["family"], r["evaluacion"], r["estado"], "llega" if r["llega_lb"] else "no llega",
                      r["t_lb"], flush=True)
            except Exception as e:
                fallas += 1; print("FALLA", futs[f]["instance"], repr(e), flush=True)
            save(sorted(res, key=lambda r: (r["evaluacion"], r["family"], r["instance"])), a.results)
    print(f"FIN: {len(res)} pares, {fallas} fallas", flush=True)


if __name__ == "__main__":
    main()
