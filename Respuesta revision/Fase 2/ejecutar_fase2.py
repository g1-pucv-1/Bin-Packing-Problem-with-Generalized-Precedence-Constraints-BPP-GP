"""Corre los brazos nuevos de la fase 2 (PROTOCOLO.md) con la misma integración que las
evaluaciones: PRECPACK_PILOT_REPAIR_PIPE, un único punto de reparación al terminar la
inicialización, el binario buildplain, 75 s y 24 GiB.

Evaluaciones y brazos:
  brecha1   global, iterativa, guided    (lista de Cribado brecha 1)
  brecha23  global, aleatoria_iterativa, iterativa    (lista de Brecha 2-3)

El rango de cada par es su sample_rank en la evaluación original: fija el orden de
los brazos (random.Random(20261211 + rango)) y la semilla de la iterativa aleatoria
(20261211 + rango). Reanudable: reutiliza telemetry.json.

Ejemplo:
  python -I ejecutar_fase2.py --evaluacion brecha1 --work corridas_brecha1 \
      --results resultados_fase2_brecha1.csv --cores 0 2 4 6
"""
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
import argparse, csv, json, multiprocessing as mp, os, random, subprocess, sys, time

AQUI = Path(__file__).resolve().parent
BPP = AQUI.parent.parent
TRABAJO = Path("C:/Users/ignac/Documents/Codex/2026-12-11/ne/work")
for ruta in (AQUI, BPP / "Brecha 2-3", BPP / "Medicion", BPP / "Prueba Piloto", TRABAJO / "pydeps"):
    if str(ruta) not in sys.path:
        sys.path.insert(0, str(ruta))
WINLIBS = Path(os.environ.get("LOCALAPPDATA", "")) / (
    "Microsoft/WinGet/Packages/BrechtSanders.WinLibs.POSIX.UCRT_Microsoft.Winget.Source_"
    "8wekyb3d8bbwe/mingw64/bin")
if WINLIBS.is_dir():
    os.environ["PATH"] = str(WINLIBS) + os.pathsep + os.environ.get("PATH", "")
sys.stdout.reconfigure(encoding="utf-8")

from evaluar_75 import SEED, init_worker, paths, save  # noqa: E402
from piloto_otto import Instance, read_solution, run_arm  # noqa: E402
from reparacion_iterativa import run_iterative  # noqa: E402
from reparacion_fase2 import reparar_global, iterativa_aleatoria  # noqa: E402

EVALUACIONES = {
    "brecha1": dict(lista=BPP / "Cribado brecha 1/lista_evaluacion_brecha1.csv",
                    previos=BPP / "Cribado brecha 1/resultados_evaluacion_brecha1.csv",
                    brazos=("global", "iterativa", "guided")),
    "brecha23": dict(lista=BPP / "Brecha 2-3/lista_evaluacion_brecha23.csv",
                     previos=BPP / "Brecha 2-3/resultados_evaluacion_brecha23.csv",
                     brazos=("global", "aleatoria_iterativa", "iterativa")),
}
PRESUPUESTO = 0.75


def reparar(arm, dataset, bins, lower, budget, rango):
    if arm == "guided":
        sol, counts, elapsed, removed = run_arm(dataset, bins, budget, None)
        return sol, counts, elapsed, 0 if removed is None else 1
    if arm == "iterativa":
        return run_iterative(dataset, bins, lower, budget)
    if arm == "aleatoria_iterativa":
        return iterativa_aleatoria(dataset, bins, lower, budget, SEED + rango)
    if arm == "global":
        return reparar_global(dataset, bins, lower, budget)
    raise ValueError(arm)


def solve(args, n, family, name, arm, rango):
    items, graph = paths(args.repo, n, family, name)
    destino = args.work / family / name / arm
    destino.mkdir(parents=True, exist_ok=True)
    dataset = Instance.read(items, graph)
    archivo = destino / "telemetry.json"
    if archivo.is_file():
        return json.loads(archivo.read_text())
    env = os.environ.copy()
    for var in ("PRECPACK_PILOT_REPAIR_PIPE", "PRECPACK_PILOT_EXTRA_INIT"):
        env.pop(var, None)
    env["PRECPACK_PILOT_REPAIR_PIPE"] = "1"
    cmd = [str(args.exe), "--problem", "bpp-gp", "--instance", str(items), "--graph", str(graph),
           "--output-dir", str(destino), "--time-limit", str(args.limite), "--memory-limit-mb", "24576"]
    data = {"instance": name, "n": n, "family": family, "arm": arm, "sample_rank": rango,
            "hook_ub": None, "hook_lb": None, "repair_ub": None, "repair_s": 0, "attempts": 0,
            "pasos": 0, "statuses": "{}"}
    inicio = time.monotonic()
    with (destino / "stderr.log").open("w+") as stderr:
        with subprocess.Popen(cmd, stdin=subprocess.PIPE, env=env, stdout=subprocess.PIPE,
                              stderr=stderr, text=True) as proc:
            try:
                for line in proc.stdout:
                    if not line.startswith("REPAIR "):
                        continue
                    _, lower, remaining, *pos = line.split()
                    bins = list(map(int, pos))
                    dataset.validate(bins, max(bins))
                    budget = min(PRESUPUESTO, max(0, float(remaining) - 0.05))
                    sol, counts, elapsed, pasos = reparar(arm, dataset, bins, int(lower), budget, rango)
                    data.update(hook_ub=max(bins), hook_lb=int(lower), repair_s=round(elapsed, 6),
                                attempts=sum(counts.values()), pasos=pasos,
                                statuses=json.dumps(counts, sort_keys=True))
                    if pasos == 0 or max(sol) >= max(bins):
                        data["pasos"] = 0
                        proc.stdin.write("0\n")
                    else:
                        dataset.validate(sol, max(sol))
                        (destino / "repair.json").write_text(json.dumps(sol))
                        data["repair_ub"] = max(sol)
                        proc.stdin.write(f"{max(sol)} " + " ".join(map(str, sol)) + "\n")
                    proc.stdin.flush()
                if proc.wait() != 0:
                    stderr.seek(0)
                    raise RuntimeError(f"{name} {arm} {proc.returncode}: {stderr.read()}")
            finally:
                if proc.poll() is None:
                    proc.kill()
    with (destino / "BPP-GP_Results.csv").open(newline="") as fh:
        row, = list(csv.DictReader(fh))
    asignacion, = (destino / "solutions").rglob("*.sol")
    bins = read_solution(asignacion, n)
    upper, lower = int(row["upper_bound"]), int(row["lower_bound"])
    dataset.validate(bins, upper)
    assert max(bins) == upper and lower <= upper
    if data["repair_ub"] is not None:
        assert upper <= data["repair_ub"]
    data.update(lower=lower, upper=upper, status=row["status"], solver_s=float(row["time_seconds"]),
                peak_bytes=int(row["bbr_peak_memory_bytes"]),
                wall_s=round(time.monotonic() - inicio, 6),
                states=int(row["bbr_states_created"]), assignment=str(asignacion))
    archivo.write_text(json.dumps(data))
    return data


def caso(args, n, familia, nombre, rango):
    brazos = list(args.brazos)
    random.Random(SEED + rango).shuffle(brazos)
    filas = []
    for brazo in brazos:
        f = solve(args, n, familia, nombre, brazo, rango)
        filas.append(f)
        print(f"{nombre} {familia} {brazo} {f['lower']}..{f['upper']} {f['status']} "
              f"{f['solver_s']:.2f}s pasos={f['pasos']}", flush=True)
    return filas


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--evaluacion", choices=EVALUACIONES, required=True)
    ap.add_argument("--repo", type=Path, default=TRABAJO / "PrecPack")
    ap.add_argument("--exe", type=Path, default=TRABAJO / "buildplain/precpack.exe")
    ap.add_argument("--work", type=Path, required=True)
    ap.add_argument("--results", type=Path, required=True)
    ap.add_argument("--cores", type=int, nargs="+", required=True)
    ap.add_argument("--limite", type=float, default=75)
    ap.add_argument("--solo", type=int)
    args = ap.parse_args()
    ev = EVALUACIONES[args.evaluacion]
    args.brazos = ev["brazos"]
    args.exe = args.exe.resolve()
    rango = {}
    for r in csv.DictReader(open(ev["previos"], encoding="utf-8")):
        rango[(r["instance"], r["family"])] = int(r["sample_rank"])
    lista = list(csv.DictReader(open(ev["lista"], encoding="utf-8")))
    assert all((r["instance"], r["family"]) in rango for r in lista)
    if args.solo:
        lista = lista[:args.solo]
    print(f"{args.evaluacion}: {len(lista)} pares x {len(args.brazos)} brazos {args.brazos}, "
          f"límite {args.limite} s", flush=True)
    ctx = mp.get_context("spawn")
    q = ctx.Queue()
    for c in args.cores:
        q.put(c)
    filas, fallas = [], 0
    with ProcessPoolExecutor(len(args.cores), mp_context=ctx, initializer=init_worker,
                             initargs=(q,)) as ex:
        futs = {ex.submit(caso, args, int(r["n"]), r["family"], r["instance"],
                          rango[(r["instance"], r["family"])]): r for r in lista}
        for f in as_completed(futs):
            try:
                filas.extend(f.result())
            except Exception as e:
                fallas += 1
                r = futs[f]
                print(f"FALLA {r['instance']} {r['family']}: {e!r}", flush=True)
            save(sorted(filas, key=lambda r: (r["family"], r["n"], r["instance"], r["arm"])),
                 args.results)
    print(f"FIN: {len(filas)} corridas, {fallas} pares con falla", flush=True)


if __name__ == "__main__":
    main()
