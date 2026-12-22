"""POSTERIOR a la prueba, no prefijado. (1) PrecPack original, 75 s, en los pares que cerro GR.
(2) Haz sin CP-SAT (../Propuestas nuevas/emparejamiento/haz.exe, 5 s, 1 hilo) en los 40."""
import sys, csv, json, os, subprocess, time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
A = Path(__file__).resolve().parent; sys.path.insert(0, str(A))
from metodo import REPO
from comun import EXE, WINLIBS
from evaluar_75 import paths
from piloto_otto import Instance
R = list(csv.DictReader(open(A / "resultados.csv", encoding="utf-8")))
def pp(r):
    d = A / "posterior" / r["instance"]; d.mkdir(parents=True, exist_ok=True); it, gr = paths(REPO, int(r["n"]), r["family"], r["instance"])
    env = {k: v for k, v in os.environ.items() if not k.startswith("PRECPACK_PILOT")}; env["PATH"] = str(WINLIBS) + os.pathsep + env["PATH"]; t = time.time()
    subprocess.run([str(EXE), "--problem", "bpp-gp", "--instance", str(it), "--graph", str(gr), "--output-dir", str(d), "--time-limit", "75", "--memory-limit-mb", "24576"], stdin=subprocess.DEVNULL, stdout=open(d / "out.log", "w"), stderr=subprocess.STDOUT, env=env)
    q = list(csv.DictReader(open(next(d.rglob("BPP-GP_Results.csv")), encoding="utf-8-sig")))[0]; return r["instance"], round(time.time() - t, 1), q
def haz(r):
    I = Instance.read(*paths(REPO, int(r["n"]), r["family"], r["instance"])); n = len(I.weights)
    e = f"{n} {I.capacity} {len(I.arcs)}\n{' '.join(map(str, I.weights))}\n" + "\n".join("%d %d %d" % tuple(a) for a in I.arcs) + f"\n{r['lb']} 5 1 1\n"
    o = subprocess.run([str(A.parent / "Propuestas nuevas/emparejamiento/haz.exe")], input=e, capture_output=True, text=True).stdout.split("\n"); p = list(map(int, o[1].split())); I.validate(p, max(p)); return max(p), o[0]
if "--pp" not in sys.argv:
  with ThreadPoolExecutor(4) as ex: H = list(ex.map(haz, R))
  out = [dict(instance=r["instance"], items_por_pos=round(int(r["n"]) / int(r["lb"]), 2), lb=r["lb"], R=r["R_ub"], G=r["G_ub"], G_s=r["G_s"], GR=r["GR_ub"], haz=h[0], haz_det=h[1]) for r, h in zip(R, H)]
  for f in sorted(out, key=lambda f: -f["items_por_pos"]): print(*f.values(), sep="\t")
  print("haz llega a LB:", sum(f["haz"] == int(f["lb"]) for f in out), "| en los 9 de GR:", sum(f["haz"] == int(f["lb"]) == int(f["GR"]) for f in out), "| haz<GR", sum(f["haz"] < int(f["GR"]) for f in out), "haz>GR", sum(f["haz"] > int(f["GR"]) for f in out), flush=True)
  w = csv.DictWriter(open(A / "posterior.csv", "w", newline="", encoding="utf-8"), out[0].keys()); w.writeheader(); w.writerows(out)
if "--pp" in sys.argv:
    with ThreadPoolExecutor(4) as ex:
        res = list(ex.map(pp, [r for r in R if r["GR_ub"] == r["lb"]]))
    for x, t, q in res: print(x, t, {k: v for k, v in q.items() if any(s in k.lower() for s in ("status", "lower", "upper", "bound", "objective"))}, flush=True)
