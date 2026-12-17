"""Diagnóstico de los pares con brecha 1 que la reparación guiada no certificó a 75 s.

Para cada par (LB = UB - 1 al final de la corrida guiada) decide:
  A  existe una solución con UB - 1 posiciones (= LB): la reparación falló;
  B  el óptimo es UB: ninguna reparación puede certificar, falta probar la cota;
  C  indeterminado dentro del presupuesto.

Etapa 1: PrecPack original con --time-limit 600 y 4 GiB de memoria BBR.
Etapa 2 (si sigue abierto): vecindarios CP-SAT grandes (60 s) y modelo completo
CP-SAT a horizonte UB - 1 (hasta completar 300 s), ambos de referencia_primal.py
(acción 2). El modelo completo es exacto: INFEASIBLE prueba que UB es óptimo.

Uso:
  python -I diagnosticar.py --work corridas --results diagnostico.csv --cores 0 2 4
"""
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
import argparse, csv, json, zlib, multiprocessing as mp, os, subprocess, sys, time

AQUI = Path(__file__).resolve().parent
BPP = AQUI.parent
TRABAJO = Path("C:/Users/ignac/Documents/Codex/2026-12-11/ne/work")
for ruta in (AQUI, BPP / "Medicion", BPP / "Prueba Piloto", TRABAJO / "pydeps"):
    if str(ruta) not in sys.path:
        sys.path.insert(0, str(ruta))
WINLIBS = Path(os.environ.get("LOCALAPPDATA", "")) / (
    "Microsoft/WinGet/Packages/BrechtSanders.WinLibs.POSIX.UCRT_Microsoft.Winget.Source_"
    "8wekyb3d8bbwe/mingw64/bin")
if WINLIBS.is_dir():
    os.environ["PATH"] = str(WINLIBS) + os.pathsep + os.environ.get("PATH", "")
sys.stdout.reconfigure(encoding="utf-8")

from evaluar_75 import SEED, init_worker, paths  # noqa: E402
from piloto_otto import Instance, read_solution  # noqa: E402
from referencia_primal import full_model, many_neighborhoods  # noqa: E402

CRIBADO = BPP / "Cribado brecha 1"
FUENTES = (("evaluacion", CRIBADO / "resultados_evaluacion_brecha1.csv"),
           ("diseno", CRIBADO / "resultados_diseno_brecha1.csv"))
CAMPOS = ["conjunto", "n", "family", "instance", "lower75", "upper75", "clase", "metodo",
          "pp_status", "pp_lower", "pp_upper", "pp_s", "pp_peak_bytes",
          "vecindarios_llamadas", "completo_status", "segundos"]


def casos():
    out = []
    for conjunto, archivo in FUENTES:
        for r in csv.DictReader(open(archivo, encoding="utf-8")):
            if r["arm"] == "guided" and r["status"] != "OPTIMAL":
                out.append({"conjunto": conjunto, "n": int(r["n"]), "family": r["family"],
                            "instance": r["instance"], "lower75": int(r["lower"]),
                            "upper75": int(r["upper"]),
                            "assignment": str(CRIBADO / r["assignment"].replace("\\", "/"))})
    return out


def precpack(args, items, graph, destino, limite):
    destino.mkdir(parents=True, exist_ok=True)
    cmd = [str(args.exe), "--problem", "bpp-gp", "--instance", str(items), "--graph", str(graph),
           "--output-dir", str(destino), "--time-limit", str(limite),
           "--memory-limit-mb", str(args.memoria)]
    env = os.environ.copy()
    for v in ("PRECPACK_PILOT_REPAIR_PIPE", "PRECPACK_PILOT_EXTRA_INIT"):
        env.pop(v, None)
    with open(destino / "stdout.log", "w") as so, open(destino / "stderr.log", "w") as se:
        rc = subprocess.run(cmd, stdout=so, stderr=se, env=env).returncode
    res = destino / "BPP-GP_Results.csv"
    if rc or not res.is_file():
        return {"status": f"FALLA_{rc}"}, None
    fila, = list(csv.DictReader(open(res, newline="")))
    sol = next((destino / "solutions").rglob("*.sol"), None)
    return fila, sol


def diagnosticar(args, c):
    destino = args.work / c["conjunto"] / c["family"] / c["instance"]
    resumen = destino / "summary.json"
    if resumen.is_file():
        return json.loads(resumen.read_text())
    n = c["n"]
    items, graph = paths(args.repo, n, c["family"], c["instance"])
    inst = Instance.read(items, graph)
    lb, ub = c["lower75"], c["upper75"]
    incumbente = read_solution(Path(c["assignment"]), n)
    inst.validate(incumbente, ub)
    assert max(incumbente) == ub and ub == lb + 1
    t0 = time.monotonic()
    out = {k: c[k] for k in ("conjunto", "n", "family", "instance", "lower75", "upper75")}
    out.update(clase="C", metodo="", pp_status="", pp_lower="", pp_upper="", pp_s="",
               pp_peak_bytes="", vecindarios_llamadas=0, completo_status="")
    print(f"INICIO {c['conjunto']} {c['instance']} {c['family']} {lb}..{ub}", flush=True)
    # Etapa 1
    fila, sol = precpack(args, items, graph, destino / "precpack600", args.limite1)
    out["pp_status"] = fila.get("status", "")
    if "lower_bound" in fila:
        plb, pub = int(fila["lower_bound"]), int(fila["upper_bound"])
        out.update(pp_lower=plb, pp_upper=pub, pp_s=fila["time_seconds"], pp_peak_bytes=fila["bbr_peak_memory_bytes"])
        if sol is not None:
            s = read_solution(sol, n)
            inst.validate(s, pub)
            if pub < ub:
                out.update(clase="A", metodo="precpack600")
                (destino / "testigo.json").write_text(json.dumps(s))
        if out["clase"] == "C" and plb >= ub:
            out.update(clase="B", metodo="precpack600")
    # Etapa 2
    if out["clase"] == "C":
        t2 = time.monotonic()
        counts, s = many_neighborhoods(inst, incumbente, min(60, args.limite2),
                                       SEED + zlib.crc32(c["instance"].encode()) % 1000)
        out["vecindarios_llamadas"] = sum(counts.values())
        if s is not None:
            inst.validate(s, ub - 1)
            out.update(clase="A", metodo="vecindarios")
            (destino / "testigo.json").write_text(json.dumps(s))
        else:
            fin = t2 + args.limite2
            st, s = full_model(inst, incumbente, fin)
            out["completo_status"] = st
            if st == "INFEASIBLE":
                out.update(clase="B", metodo="cp_sat_completo")
            elif s is not None:
                inst.validate(s, ub - 1)
                out.update(clase="A", metodo="cp_sat_completo")
                (destino / "testigo.json").write_text(json.dumps(s))
    out["segundos"] = round(time.monotonic() - t0, 1)
    destino.mkdir(parents=True, exist_ok=True)
    resumen.write_text(json.dumps(out))
    print(f"FIN {c['conjunto']} {c['instance']} {c['family']} clase {out['clase']}"
          f" ({out['metodo'] or 'sin decidir'}) pp={out['pp_status']} {out['segundos']}s", flush=True)
    return out


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--repo", type=Path, default=TRABAJO / "PrecPack")
    p.add_argument("--exe", type=Path, default=TRABAJO / "buildplain/precpack.exe")
    p.add_argument("--work", type=Path, required=True)
    p.add_argument("--results", type=Path, required=True)
    p.add_argument("--cores", type=int, nargs="+", required=True)
    p.add_argument("--limite1", type=float, default=600)
    p.add_argument("--limite2", type=float, default=300)
    p.add_argument("--memoria", type=int, default=4096)
    p.add_argument("--solo", type=int, help="procesar solo los primeros N casos (prueba)")
    args = p.parse_args()
    args.exe = args.exe.resolve()
    lista = casos()[: args.solo] if args.solo else casos()
    print(f"{len(lista)} casos", flush=True)
    q = mp.Queue()
    for core in args.cores:
        q.put(core)
    filas = []
    with ProcessPoolExecutor(len(args.cores), initializer=init_worker, initargs=(q,)) as ex:
        futs = {ex.submit(diagnosticar, args, c): c for c in lista}
        for f in as_completed(futs):
            try:
                filas.append(f.result())
            except Exception as e:  # se informa y sigue
                c = futs[f]
                print(f"ERROR {c['instance']} {c['family']}: {e!r}", flush=True)
    filas.sort(key=lambda r: (r["conjunto"], r["n"], r["family"], r["instance"]))
    with open(args.results, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=CAMPOS, extrasaction="ignore")
        w.writeheader(); w.writerows(filas)
    from collections import Counter
    print("clases:", Counter((r["conjunto"], r["clase"]) for r in filas), flush=True)


if __name__ == "__main__":
    main()
