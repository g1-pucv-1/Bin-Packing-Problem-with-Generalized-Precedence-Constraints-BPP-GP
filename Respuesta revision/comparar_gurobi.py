"""Comprobación empírica: PrecPack original con y sin Gurobi en 20 pares de las evaluaciones.

Pares (regla fija, sin sorteo): 1 de cada 15 de la lista de evaluación de brecha 1 (10 pares)
y 1 de cada 10 de la de brecha 2-3 (10 pares), en el orden de cada lista.
Binarios: work/buildmsvc_grb (Gurobi 13.0.2, con PRECPACK_REQUIRE_GUROBI_RUNTIME=1) y
work/buildmsvc_plain (sin Gurobi); mismo código y compilador (MSVC, pila de 8 MB con /STACK:8388608:
con la pila por defecto de 1 MB, PrecPack se cae por desbordamiento de pila en algunos pares). Brazo original (sin reparación),
75 s, 24.576 MiB, 4 corridas simultáneas.

Se espera: mismo estado y mismas cotas en cada par; tiempos iguales salvo ruido. Como referencia
se agregan los resultados del binario MinGW (buildplain) en las evaluaciones.
"""
import csv, os, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
AQUI = Path(__file__).resolve().parent; BPP = AQUI.parent
TRABAJO = Path("C:/Users/ignac/Documents/Codex/2026-12-11/ne/work")
for _r in (BPP / "Medicion", BPP / "Prueba Piloto", TRABAJO / "pydeps"): sys.path.insert(0, str(_r))
sys.stdout.reconfigure(encoding="utf-8")
from evaluar_75 import paths

BIN = {"gurobi": TRABAJO / "buildmsvc_grb/Release/precpack.exe", "sin_gurobi": TRABAJO / "buildmsvc_plain/Release/precpack.exe"}
FUENTES = (("brecha1", BPP / "Cribado brecha 1/lista_evaluacion_brecha1.csv", 15, BPP / "Cribado brecha 1/resultados_evaluacion_brecha1.csv"),
           ("brecha23", BPP / "Brecha 2-3/lista_evaluacion_brecha23.csv", 10, BPP / "Brecha 2-3/resultados_evaluacion_brecha23.csv"))

def pares():
    out = []
    for conj, lista, paso, res in FUENTES:
        ref = {(r["instance"], r["family"]): r for r in csv.DictReader(open(res, encoding="utf-8")) if r["arm"] == "baseline"}
        filas = list(csv.DictReader(open(lista, encoding="utf-8")))
        for r in filas[::paso][:10]:
            m = ref[(r["instance"], r["family"])]
            out.append(dict(conjunto=conj, n=int(r["n"]), family=r["family"], instance=r["instance"],
                            mingw_status=m["status"], mingw_lower=m["lower"], mingw_upper=m["upper"], mingw_s=m["solver_s"]))
    return out

def correr(tarea):
    p, b = tarea
    items, graph = paths(TRABAJO / "PrecPack", p["n"], p["family"], p["instance"])
    env = dict(os.environ)
    env["PATH"] = "C:\\gurobi1302\\win64\\win64\\bin;" + env.get("PATH", "")
    for v in ("PRECPACK_PILOT_REPAIR_PIPE", "PRECPACK_PILOT_EXTRA_INIT"): env.pop(v, None)
    if b == "gurobi": env["PRECPACK_REQUIRE_GUROBI_RUNTIME"] = "1"
    dest = AQUI / "comparar_gurobi_corridas" / b / p["family"] / p["instance"]
    if dest.exists():
        import shutil; shutil.rmtree(dest)
    dest.mkdir(parents=True)
    t0 = time.monotonic()
    pr = subprocess.run([str(BIN[b]), "--problem", "bpp-gp", "--instance", str(items), "--graph", str(graph),
                         "--output-dir", str(dest), "--time-limit", "75", "--memory-limit-mb", "24576"],
                        capture_output=True, text=True, env=env)
    (dest / "stderr.log").write_text(pr.stderr, encoding="utf-8")
    with open(dest / "BPP-GP_Results.csv", encoding="utf-8") as fh:
        r = next(csv.DictReader(fh), None)
    if r is None:  # el proceso terminó sin escribir resultados (caída)
        r = dict(status=f"CAIDA_{pr.returncode & 0xFFFFFFFF:08X}", lower_bound="", upper_bound="", time_seconds="nan")
    fila = dict(p, binario=b, status=r["status"], lower=r["lower_bound"], upper=r["upper_bound"],
                solver_s=r["time_seconds"], wall_s=round(time.monotonic() - t0, 2), returncode=pr.returncode)
    print(p["instance"], p["family"], b, r["status"], r["lower_bound"], r["upper_bound"], r["time_seconds"], flush=True)
    return fila

def main():
    ps = pares()
    tareas = [(p, b) for p in ps for b in BIN]
    print(f"{len(ps)} pares x {len(BIN)} binarios", flush=True)
    with ThreadPoolExecutor(4) as ex:
        filas = list(ex.map(correr, tareas))
    with open(AQUI / "comparar_gurobi.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(filas[0])); w.writeheader(); w.writerows(filas)
    print("FIN:", len(filas), "corridas;", sum(f["returncode"] != 0 for f in filas), "con código de salida distinto de 0", flush=True)

if __name__ == "__main__":
    main()
