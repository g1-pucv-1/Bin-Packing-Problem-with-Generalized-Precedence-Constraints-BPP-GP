"""B3: réplica fuera de la muestra con 250 ítems, familia 0-3 (PROTOCOLO.md).

Etapas:
  cribado     cribar_brecha.py (Cribado brecha 1) sobre los 525 pares n = 250, separation-03:
              brecha UB - LB al terminar la inicialización (75 s, 24 GiB, se detiene en REPAIR).
  seleccion   todos los pares con brecha 1, 2 o 3 en el cribado (sin sorteo, sin diseño:
              el método está congelado). El rango de cada par sale de barajar la lista con
              random.Random(20261222); fija el orden de los brazos (20261211 + rango) y la
              semilla de la iterativa aleatoria (20261211 + rango), como en la fase 2.
  evaluacion  tres brazos a 75 s, 24 GiB, 4 procesos, binario buildplain:
                baseline             PrecPack original (sin punto de reparación)
                iterativa            el método (Brecha 2-3/reparacion_iterativa.py), sin cambios
                aleatoria_iterativa  el control más fuerte (Fase 2/reparacion_fase2.py), sin cambios

Uso:
  python -I ejecutar_b3.py cribado    --work corridas_b3_cribado --results cribado_b3.csv --cores 0 2 4 6
  python -I ejecutar_b3.py seleccion  --cribado cribado_b3.csv --lista lista_b3.csv
  python -I ejecutar_b3.py evaluacion --lista lista_b3.csv --work corridas_b3 --results resultados_b3.csv --cores 0 2 4 6
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import comun  # noqa: F401
from comun import AQUI, BPP, EXE, REPO
import argparse, csv, json, multiprocessing as mp, os, random, subprocess, time
from concurrent.futures import ProcessPoolExecutor, as_completed

from evaluar_75 import SEED, init_worker, paths, save
from piloto_otto import Instance, read_solution
import ejecutar_fase2

N, FAMILIA, SEMILLA_LISTA = 250, "separation-03", 20261222
BRAZOS = ("baseline", "iterativa", "aleatoria_iterativa")


def cribado(a):
    lista = AQUI / "lista_cribado_b3.csv"
    with open(lista, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["n", "family", "instance"])
        for k in range(1, 526):
            w.writerow([N, FAMILIA, f"instance_n={N}_{k}"])
    cmd = [sys.executable, "-I", str(BPP / "Cribado brecha 1" / "cribar_brecha.py"), "--lista", str(lista),
           "--work", str(a.work), "--results", str(a.results), "--cores", *map(str, a.cores)]
    if a.solo:
        filas = list(csv.DictReader(open(lista, encoding="utf-8")))[:a.solo]
        corta = AQUI / "prueba_humo" / "lista_cribado_humo.csv"; corta.parent.mkdir(exist_ok=True)
        with open(corta, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=["n", "family", "instance"]); w.writeheader(); w.writerows(filas)
        cmd[cmd.index(str(lista))] = str(corta)
    subprocess.run(cmd, check=True)


def seleccion(a):
    filas = [r for r in csv.DictReader(open(a.cribado, encoding="utf-8"))
             if r["gap_init"] not in ("", None) and 1 <= int(r["gap_init"]) <= 3]
    filas.sort(key=lambda r: int(r["instance"].rsplit("_", 1)[1]))
    random.Random(SEMILLA_LISTA).shuffle(filas)
    with open(a.lista, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["n", "family", "instance", "gap_init", "sample_rank"])
        w.writeheader()
        for rango, r in enumerate(filas):
            w.writerow(dict(n=r["n"], family=r["family"], instance=r["instance"], gap_init=r["gap_init"], sample_rank=rango))
    from collections import Counter
    print(len(filas), "pares con brecha 1-3:", dict(Counter(int(r["gap_init"]) for r in filas)))


def original(args, n, family, name, rango):
    """PrecPack original, sin punto de reparación (como el brazo baseline de las evaluaciones)."""
    items, graph = paths(args.repo, n, family, name)
    destino = args.work / family / name / "baseline"
    destino.mkdir(parents=True, exist_ok=True)
    archivo = destino / "telemetry.json"
    if archivo.is_file():
        return json.loads(archivo.read_text())
    env = os.environ.copy()
    for var in ("PRECPACK_PILOT_REPAIR_PIPE", "PRECPACK_PILOT_EXTRA_INIT"):
        env.pop(var, None)
    cmd = [str(args.exe), "--problem", "bpp-gp", "--instance", str(items), "--graph", str(graph),
           "--output-dir", str(destino), "--time-limit", str(args.limite), "--memory-limit-mb", "24576"]
    inicio = time.monotonic()
    with (destino / "stderr.log").open("w") as stderr:
        p = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=stderr, env=env)
    if p.returncode != 0:
        raise RuntimeError(f"{name} baseline {p.returncode}")
    with (destino / "BPP-GP_Results.csv").open(newline="") as fh:
        row, = list(csv.DictReader(fh))
    asignacion, = (destino / "solutions").rglob("*.sol")
    bins = read_solution(asignacion, n)
    upper, lower = int(row["upper_bound"]), int(row["lower_bound"])
    Instance.read(items, graph).validate(bins, upper)
    data = {"instance": name, "n": n, "family": family, "arm": "baseline", "sample_rank": rango,
            "hook_ub": None, "hook_lb": None, "repair_ub": None, "repair_s": 0, "attempts": 0,
            "pasos": 0, "statuses": "{}", "lower": lower, "upper": upper, "status": row["status"],
            "solver_s": float(row["time_seconds"]), "peak_bytes": int(row["bbr_peak_memory_bytes"]),
            "wall_s": round(time.monotonic() - inicio, 6), "states": int(row["bbr_states_created"]),
            "assignment": str(asignacion)}
    archivo.write_text(json.dumps(data))
    return data


def caso(args, n, familia, nombre, rango):
    brazos = list(BRAZOS)
    random.Random(SEED + rango).shuffle(brazos)
    filas = []
    for brazo in brazos:
        f = original(args, n, familia, nombre, rango) if brazo == "baseline" else \
            ejecutar_fase2.solve(args, n, familia, nombre, brazo, rango)
        filas.append(f)
        print(f"{nombre} {familia} {brazo} {f['lower']}..{f['upper']} {f['status']} {f['solver_s']:.2f}s pasos={f['pasos']}", flush=True)
    return filas


def evaluacion(a):
    a.repo, a.exe = REPO, EXE.resolve()
    lista = list(csv.DictReader(open(a.lista, encoding="utf-8")))
    if a.solo:
        lista = lista[:a.solo]
    print(f"B3: {len(lista)} pares x {len(BRAZOS)} brazos, límite {a.limite} s", flush=True)
    ctx = mp.get_context("spawn"); q = ctx.Queue()
    for c in a.cores:
        q.put(c)
    filas, fallas = [], 0
    with ProcessPoolExecutor(len(a.cores), mp_context=ctx, initializer=init_worker, initargs=(q,)) as ex:
        futs = {ex.submit(caso, a, int(r["n"]), r["family"], r["instance"], int(r["sample_rank"])): r for r in lista}
        for f in as_completed(futs):
            try:
                filas.extend(f.result())
            except Exception as e:
                fallas += 1; print(f"FALLA {futs[f]['instance']}: {e!r}", flush=True)
            save(sorted(filas, key=lambda r: (r["family"], r["n"], r["instance"], r["arm"])), a.results)
    print(f"FIN: {len(filas)} corridas, {fallas} pares con falla", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("etapa", choices=("cribado", "seleccion", "evaluacion"))
    ap.add_argument("--work", type=Path)
    ap.add_argument("--results", type=Path)
    ap.add_argument("--cores", type=int, nargs="+")
    ap.add_argument("--cribado", type=Path, default=AQUI / "cribado_b3.csv")
    ap.add_argument("--lista", type=Path, default=AQUI / "lista_b3.csv")
    ap.add_argument("--limite", type=float, default=75)
    ap.add_argument("--solo", type=int)
    a = ap.parse_args()
    {"cribado": cribado, "seleccion": seleccion, "evaluacion": evaluacion}[a.etapa](a)


if __name__ == "__main__":
    main()
