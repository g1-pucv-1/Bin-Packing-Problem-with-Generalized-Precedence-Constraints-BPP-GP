"""PrecPack con cota de emparejamiento y busqueda por ventanas en items grandes (PROTOCOLO.md). 75 s, 1 nucleo por proceso.
Brazos:  original  PrecPack sin punto externo
         haz       cota + haz solo, 8 s
         ventanas  cota + 0,5 s de haz + ventanas hasta 8 s
Los 8 s incluyen la cota y corren dentro del reloj de PrecPack. Se devuelve la LB y, si mejora, la solucion.
Uso: python ejecutar.py --lista lista.csv --work corridas --results resultados.csv --cores 0 2 4 6 [--limite 75]"""
import sys, csv, json, os, random, argparse, subprocess, time, multiprocessing as mp
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor, as_completed
A = Path(__file__).resolve().parent; B = A.parent; E = B / "Propuestas nuevas/emparejamiento"; W = Path("C:/Users/ignac/Documents/Codex/2026-12-11/ne/work")
sys.path[:0] = [str(E), str(B / "Propuestas nuevas/sondas"), str(B / "Medicion"), str(B / "Prueba Piloto"), str(W / "pydeps")]
import numpy as np
from evaluar_75 import SEED, init_worker, paths, save
from piloto_otto import Instance, read_solution
from comun import leer_instancia, leer_grafo
from cota_emp import Cota
from cota_l2_fn import L2
BRAZOS = ("original", "haz", "ventanas"); PRESUPUESTO = 8.0; EXE = W / "buildlb/precpack.exe"; REPO = W / "PrecPack"
PARAM = {"haz": "{s} 1 4 {s} 100 8 1", "ventanas": "{s} 1 4 0.5 100 8 1"}  # seg, semilla, ancho inicial, seg de haz, ventana, ancho, meseta


def punto(arm, n, C, w, arcs, bins, lb, resto):
    t0 = time.perf_counter(); cota = max(lb, L2(w, C), Cota(w, C, arcs).M(np.arange(n))); tc = time.perf_counter() - t0; ub = max(bins)
    if cota >= ub: return cota, bins, tc, tc, ub
    s = max(0.0, min(PRESUPUESTO, resto - 1) - tc); p = PARAM[arm].format(s=f"{s:.3f}")
    ent = f"{n} {C} {len(arcs)}\n{' '.join(map(str, w))}\n" + "\n".join("%d %d %d" % a for a in arcs) + f"\n{cota} {p}\n{ub} {' '.join(map(str, bins))}\n"
    o = subprocess.run([str(E / "ventanas.exe")], input=ent, capture_output=True, text=True, check=True).stdout.split("\n")
    return cota, list(map(int, o[1].split())), tc, time.perf_counter() - t0, int(o[0].split()[4])


def solve(a, n, fam, name, arm, rango):
    items, graph = paths(REPO, n, fam, name); D = a.work / fam / name / arm; D.mkdir(parents=True, exist_ok=True); tel = D / "telemetry.json"
    if tel.is_file(): return json.loads(tel.read_text())
    I = Instance.read(items, graph); C, w = leer_instancia(n, name); arcs = leer_grafo(fam, n, name); env = os.environ.copy()
    for v in ("PRECPACK_PILOT_REPAIR_PIPE", "PRECPACK_PILOT_EXTRA_INIT", "PRECPACK_PILOT_EXTERNAL_LB"): env.pop(v, None)
    if arm != "original": env["PRECPACK_PILOT_REPAIR_PIPE"] = env["PRECPACK_PILOT_EXTERNAL_LB"] = "1"
    cmd = [str(EXE), "--problem", "bpp-gp", "--instance", str(items), "--graph", str(graph), "--output-dir", str(D), "--time-limit", str(a.limite), "--memory-limit-mb", "4096"]
    d = dict(instance=name, n=n, family=fam, arm=arm, sample_rank=rango, hook_lb=None, hook_ub=None, cota=None, haz_ub=None, ext_ub=None, cota_s=None, ext_s=None)
    with (D / "stderr.log").open("w+") as err, subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=err, env=env, text=True) as p:
        try:
            for l in p.stdout:
                if not l.startswith("REPAIR "): continue
                _, lb, resto, *x = l.split(); bins = list(map(int, x)); ub = max(bins); I.validate(bins, ub)
                cota, sol, tc, t, hz = punto(arm, n, C, w, arcs, bins, int(lb), float(resto)); h = max(sol); I.validate(sol, h); assert cota <= h
                d.update(hook_lb=int(lb), hook_ub=ub, cota=cota, haz_ub=hz, ext_ub=h, cota_s=round(tc, 3), ext_s=round(t, 3))
                p.stdin.write(f"{cota} " + (f"{h} " + " ".join(map(str, sol)) if h < ub else "0") + "\n"); p.stdin.flush()
            if p.wait() != 0: err.seek(0); raise RuntimeError(f"{name} {fam} {arm} {p.returncode}: {err.read()[-400:]}")
        finally:
            if p.poll() is None: p.kill()
    row, = list(csv.DictReader((D / "BPP-GP_Results.csv").open(newline=""))); f, = (D / "solutions").rglob("*.sol"); s = read_solution(f, n)
    up, lo = int(row["upper_bound"]), int(row["lower_bound"]); I.validate(s, up); assert max(s) == up and lo <= up
    assert d["cota"] is None or (lo >= d["cota"] and up <= d["ext_ub"])
    d.update(lower=lo, upper=up, status=row["status"], solver_s=float(row["time_seconds"]), peak_bytes=int(row["bbr_peak_memory_bytes"]), states=int(row["bbr_states_created"]))
    tel.write_text(json.dumps(d)); return d


def caso(a, r):
    br = list(BRAZOS); k = int(r["sample_rank"]); random.Random(SEED + k).shuffle(br); R = []
    for b in br:
        x = solve(a, int(r["n"]), r["family"], r["instance"], b, k); R.append(x)
        print(r["instance"], r["family"], b, f"{x['lower']}..{x['upper']}", x["status"], round(x["solver_s"], 1), "s | punto", x["hook_lb"], x["hook_ub"], "->", x["cota"], x["ext_ub"], x["ext_s"], "s | GiB", round(x["peak_bytes"] / 2**30, 1), flush=True)
    return R


def main():
    ap = argparse.ArgumentParser(); [ap.add_argument(o, type=Path, required=True) for o in ("--lista", "--work", "--results")]
    ap.add_argument("--cores", type=int, nargs="+", required=True); ap.add_argument("--limite", type=float, default=75); a = ap.parse_args(); a.work = a.work.resolve()
    L = list(csv.DictReader(open(a.lista, encoding="utf-8"))); ctx = mp.get_context("spawn"); q = ctx.Queue(); T, mal = [], 0
    for c in a.cores: q.put(c)
    with ProcessPoolExecutor(len(a.cores), mp_context=ctx, initializer=init_worker, initargs=(q,)) as ex:
        fu = {ex.submit(caso, a, r): r for r in L}
        for f in as_completed(fu):
            try: T.extend(f.result())
            except Exception as e: mal += 1; print("FALLA", fu[f]["instance"], fu[f]["family"], repr(e), flush=True)
            if T: save(sorted(T, key=lambda r: (r["family"], r["n"], r["instance"], r["arm"])), a.results)
    print("FIN:", len(T), "corridas, fallas:", mal, flush=True)


if __name__ == "__main__": main()
