"""Diagnóstico de brecha ≥ 4: hacia dónde se mueven la LB y la UB con más tiempo.

Etapa 1: PrecPack original, --time-limit 600 y 4 GiB, en paralelo (un núcleo
         por proceso, como en el diagnóstico de brecha 1).
Etapa 2: para los pares que no certifican, CP-SAT global desde la solución de la
         etapa 1 ("vaciar" de Proximidad/probar_proximidad.py: minimizar la carga
         por encima de la LB de la etapa 1), 8 workers, 60 s, en serie.

Uso:
  python -I ejecutar.py --etapa 1 --work corridas --cores 0 2 4
  python -I ejecutar.py --etapa 2 --work corridas
Se puede reanudar: cada par guarda etapa1.json y etapa2.json.
"""
import argparse
import csv
import json
import multiprocessing as mp
import os
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

AQUI = Path(__file__).resolve().parent
BPP = AQUI.parent
TRABAJO = Path("C:/Users/ignac/Documents/Codex/2026-12-11/ne/work")
for ruta in (BPP / "Medicion", BPP / "Prueba Piloto", BPP / "Brecha 2-3",
             BPP / "Mejoras de la reparacion", BPP / "Proximidad", TRABAJO / "pydeps"):
    if str(ruta) not in sys.path:
        sys.path.insert(0, str(ruta))
WINLIBS = Path(os.environ.get("LOCALAPPDATA", "")) / (
    "Microsoft/WinGet/Packages/BrechtSanders.WinLibs.POSIX.UCRT_Microsoft.Winget.Source_"
    "8wekyb3d8bbwe/mingw64/bin")
if WINLIBS.is_dir():
    os.environ["PATH"] = str(WINLIBS) + os.pathsep + os.environ.get("PATH", "")
sys.stdout.reconfigure(encoding="utf-8")
from evaluar_75 import init_worker, paths  # noqa: E402
from piloto_otto import Instance, read_solution  # noqa: E402

EXE = TRABAJO / "buildplain" / "precpack.exe"


def etapa1(args, c):
    destino = args.work / c["family"] / c["instance"]
    archivo = destino / "etapa1.json"
    if archivo.is_file():
        return json.loads(archivo.read_text())
    n = int(c["n"])
    items, grafo = paths(TRABAJO / "PrecPack", n, c["family"], c["instance"])
    pp = destino / "precpack"
    pp.mkdir(parents=True, exist_ok=True)
    cmd = [str(EXE), "--problem", "bpp-gp", "--instance", str(items), "--graph", str(grafo),
           "--output-dir", str(pp), "--time-limit", str(args.limite),
           "--memory-limit-mb", str(args.memoria)]
    env = os.environ.copy()
    for v in ("PRECPACK_PILOT_REPAIR_PIPE", "PRECPACK_PILOT_EXTRA_INIT"):
        env.pop(v, None)
    t0 = time.monotonic()
    with open(pp / "stdout.log", "w") as so, open(pp / "stderr.log", "w") as se:
        rc = subprocess.run(cmd, stdout=so, stderr=se, env=env).returncode
    fila, = list(csv.DictReader(open(pp / "BPP-GP_Results.csv", newline="")))
    if rc:
        raise RuntimeError(f"{c['instance']} {c['family']}: código {rc}")
    sol = next((pp / "solutions").rglob("*.sol"))
    ub = int(fila["upper_bound"])
    Instance.read(items, grafo).validate(read_solution(sol, n), ub)
    out = {k: c[k] for k in ("n", "family", "instance", "banda", "lb_init", "ub_init", "gap_init")}
    out.update(status=fila["status"], lb1=int(fila["lower_bound"]), ub1=ub,
               s1=float(fila["time_seconds"]), pico=int(fila["bbr_peak_memory_bytes"]),
               reloj1=round(time.monotonic() - t0, 1), sol1=str(sol))
    archivo.write_text(json.dumps(out))
    print(f"E1 {c['instance']} {c['family']} {c['lb_init']}..{c['ub_init']} -> "
          f"{out['lb1']}..{out['ub1']} {out['status']} {out['s1']:.0f}s", flush=True)
    return out


def etapa2(args, e1):
    destino = args.work / e1["family"] / e1["instance"]
    archivo = destino / "etapa2.json"
    if archivo.is_file():
        return json.loads(archivo.read_text())
    from probar_proximidad import vaciar
    out = dict(e1)
    if e1["status"] == "OPTIMAL":
        out.update(estado2="", ub2=e1["ub1"], s2=0.0)
    else:
        n = int(e1["n"])
        inst = Instance.read(*paths(TRABAJO / "PrecPack", n, e1["family"], e1["instance"]))
        inc = read_solution(Path(e1["sol1"]), n)
        inst.validate(inc, e1["ub1"])
        estado, cb, seg = vaciar(inst, inc, e1["lb1"], False, workers=args.workers, limite=args.limite2)
        ub2 = e1["ub1"]
        if cb.mejor_ub is not None and cb.mejor_ub < ub2:
            inst.validate(cb.mejor_sol, cb.mejor_ub)
            ub2 = cb.mejor_ub
            (destino / "testigo2.json").write_text(json.dumps(cb.mejor_sol))
        out.update(estado2=estado, ub2=ub2, s2=round(seg, 1), mejoras2=json.dumps(cb.mejoras))
    archivo.write_text(json.dumps(out))
    print(f"E2 {e1['instance']} {e1['family']} lb1={e1['lb1']} ub1={e1['ub1']} -> ub2={out['ub2']} "
          f"{out['estado2']} {out['s2']}s", flush=True)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--etapa", type=int, choices=(1, 2), required=True)
    ap.add_argument("--lista", type=Path, default=AQUI / "lista.csv")
    ap.add_argument("--work", type=Path, required=True)
    ap.add_argument("--cores", type=int, nargs="+", default=[0, 2, 4])
    ap.add_argument("--limite", type=float, default=600)
    ap.add_argument("--memoria", type=int, default=4096)
    ap.add_argument("--limite2", type=float, default=60)
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--solo", type=int)
    args = ap.parse_args()
    lista = list(csv.DictReader(open(args.lista, encoding="utf-8")))
    if args.solo:
        lista = lista[:args.solo]
    if args.etapa == 1:
        print(f"etapa 1: {len(lista)} pares, {args.limite} s, {args.memoria} MiB, núcleos {args.cores}", flush=True)
        q = mp.Queue()
        for core in args.cores:
            q.put(core)
        fallas = 0
        with ProcessPoolExecutor(len(args.cores), initializer=init_worker, initargs=(q,)) as ex:
            futs = {ex.submit(etapa1, args, c): c for c in lista}
            for f in as_completed(futs):
                try:
                    f.result()
                except Exception as e:
                    fallas += 1
                    print(f"ERROR {futs[f]['instance']}: {e!r}", flush=True)
        print(f"FIN etapa 1: {len(lista)} pares, {fallas} fallas", flush=True)
    else:
        filas = []
        for c in lista:
            e1 = json.loads((args.work / c["family"] / c["instance"] / "etapa1.json").read_text())
            filas.append(etapa2(args, e1))
        with open(AQUI / "resultados.csv", "w", newline="", encoding="utf-8") as fh:
            campos = sorted({k for f in filas for k in f}, key=lambda k: list(filas[0]).index(k) if k in filas[0] else 99)
            w = csv.DictWriter(fh, fieldnames=campos)
            w.writeheader()
            w.writerows(filas)
        print(f"FIN etapa 2: {len(filas)} pares", flush=True)


if __name__ == "__main__":
    main()
