"""P1 integrada: la heuristica de emparejar y secuenciar entra a PrecPack por el punto de reparacion.

Brazos a 75 s (mismo binario y configuracion que las evaluaciones, 24 GiB, un nucleo por proceso):
- baseline: PrecPack original (sin punto de reparacion);
- emparejar: en el punto de reparacion corre la heuristica (presupuesto fijo, cuenta en el reloj
  de PrecPack) y, si mejora la UB, devuelve esa solucion como incumbente.
Pares: los 22 de M con brecha >= 4 de Medicion/diseno. Exploratorio, sin protocolo congelado.

Uso: python integrada_p1.py <segundos_heuristica> --cores 0 2 4 6
"""
import argparse, csv, ctypes, json, os, subprocess, sys, time
from concurrent.futures import ProcessPoolExecutor, as_completed
import multiprocessing as mp
from pathlib import Path
AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
from comun import pares, leer_instancia, leer_grafo
from emparejar_secuenciar import resolver, validar

TRABAJO = Path("C:/Users/ignac/Documents/Codex/2026-12-11/ne/work")
EXE = TRABAJO / "buildplain/precpack.exe"
DATOS = TRABAJO / "PrecPack/data"
RAIZ = AQUI.parents[1]
# Igual que Medicion/ejecutar_brazos.py: las DLL de WinLibs antes que las de Git Bash (evita 0xC0000139).
WINLIBS = Path(os.environ.get("LOCALAPPDATA", "")) / (
    "Microsoft/WinGet/Packages/BrechtSanders.WinLibs.POSIX.UCRT_Microsoft.Winget.Source_"
    "8wekyb3d8bbwe/mingw64/bin")
if WINLIBS.is_dir():
    os.environ["PATH"] = str(WINLIBS) + os.pathsep + os.environ.get("PATH", "")


def fijar(q):
    core = q.get()
    api = ctypes.WinDLL("kernel32", use_last_error=True)
    api.GetCurrentProcess.restype = ctypes.c_void_p
    api.SetProcessAffinityMask.argtypes = [ctypes.c_void_p, ctypes.c_size_t]
    api.SetProcessAffinityMask(api.GetCurrentProcess(), 1 << core)


def correr(n, fam, inst, brazo, seg, work):
    dest = work / fam / inst / brazo; dest.mkdir(parents=True, exist_ok=True)
    tel = dest / "telemetry.json"
    if tel.is_file(): return json.loads(tel.read_text())
    size = f"n_{n:04d}"
    items = DATOS / "instances/otto" / size / f"{inst}.txt"; graph = DATOS / "bpp-gp-graphs" / fam / size / f"{inst}.graph"
    C, w = leer_instancia(n, inst); arcs = leer_grafo(fam, n, inst)
    env = os.environ.copy(); env.pop("PRECPACK_PILOT_REPAIR_PIPE", None); env.pop("PRECPACK_PILOT_EXTRA_INIT", None)
    if brazo == "emparejar": env["PRECPACK_PILOT_REPAIR_PIPE"] = "1"
    cmd = [str(EXE), "--problem", "bpp-gp", "--instance", str(items), "--graph", str(graph),
           "--output-dir", str(dest), "--time-limit", "75", "--memory-limit-mb", "24576"]
    d = dict(instance=inst, n=n, family=fam, arm=brazo, hook_lb=None, hook_ub=None, heur_ub=None, heur_s=None)
    with (dest / "stderr.log").open("w+") as err, subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                                                   stderr=err, env=env, text=True) as p:
        for line in p.stdout:
            if not line.startswith("REPAIR "): continue
            _, lb, rest, *ps = line.split(); bins = list(map(int, ps))
            pos, H, corr, dt = resolver(n, w, C, arcs, min(seg, max(0.0, float(rest) - 1.0)))
            validar(pos, w, C, arcs)
            d.update(hook_lb=int(lb), hook_ub=max(bins), heur_ub=H, heur_s=round(dt, 3))
            if H < max(bins):
                p.stdin.write(f"{H} " + " ".join(map(str, pos)) + "\n")
            else:
                p.stdin.write("0\n")
            p.stdin.flush()
        if p.wait() != 0: raise RuntimeError(f"{inst} {fam} {brazo} {p.returncode}")
    row, = list(csv.DictReader((dest / "BPP-GP_Results.csv").open(newline="")))
    d.update(lower=int(row["lower_bound"]), upper=int(row["upper_bound"]), status=row["status"],
             solver_s=float(row["time_seconds"]), peak_bytes=int(row["bbr_peak_memory_bytes"]))
    tel.write_text(json.dumps(d)); return d


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("seg", type=float); ap.add_argument("--cores", type=int, nargs="+", default=[0, 2, 4, 6])
    ap.add_argument("--work", type=Path, default=AQUI / "corridas_integrada"); a = ap.parse_args()
    est = {(r['family'], r['instance']): r for r in pares()}
    res = list(csv.DictReader(open(RAIZ / "Medicion/diseno/resultados_diseno.csv", encoding="utf-8")))
    casos = [(int(r['n']), r['family'], r['instance']) for r in res if r['arm'] == 'baseline'
             and int(est[(r['family'], r['instance'])]['gap_init']) >= 4 and int(r['n']) / int(est[(r['family'], r['instance'])]['lb_init']) < 2.5]
    q = mp.Manager().Queue()
    for c in a.cores: q.put(c)
    filas = []
    with ProcessPoolExecutor(len(a.cores), initializer=fijar, initargs=(q,)) as ex:
        fut = [ex.submit(correr, n, f, i, b, a.seg, a.work) for n, f, i in casos for b in ("baseline", "emparejar")]
        for f in as_completed(fut):
            d = f.result(); filas.append(d)
            print(d["instance"], d["family"][-2:], d["arm"], f"{d['lower']}..{d['upper']}", d["status"], d.get("heur_ub"), flush=True)
    with open(AQUI / "resultados_integrada.csv", "w", newline="") as fh:
        k = sorted({x for d in filas for x in d}); w = csv.DictWriter(fh, fieldnames=k); w.writeheader(); w.writerows(filas)


if __name__ == "__main__":
    main()
