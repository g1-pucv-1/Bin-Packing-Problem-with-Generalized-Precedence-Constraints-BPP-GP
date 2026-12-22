"""Prueba corta (PROTOCOLO.md). Dos brazos, 20 s en total cada uno, 1 hilo, mismo incumbente:
  R   reparacion iterativa guiada sola
  GR  CP-SAT global sin pista, hasta 5 s, y la misma reparacion con el tiempo que quede
Uso: python -I probar.py --lista lista.csv --work corridas --results resultados.csv --cores 0 2 4 6"""
import sys, csv, json, random, argparse, multiprocessing as mp
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor, as_completed
A = Path(__file__).resolve().parent; sys.path.insert(0, str(A))
from metodo import global_y_reparar, REPO
from reparacion_iterativa import run_iterative
from evaluar_75 import init_worker, paths, save
from piloto_otto import Instance
from capturar_incumbentes import capturar
TOTAL, SEG_G = 20.0, 5.0


def caso(work, f, orden):
    n, fam, x = int(f["n"]), f["family"], f["instance"]; d = work / "resultados" / fam; d.mkdir(parents=True, exist_ok=True); a = d / f"{x}.json"
    if a.is_file(): return json.loads(a.read_text())
    inc = capturar(work / "incumbentes", n, fam, x); out = dict(n=n, family=fam, instance=x, banda=f["banda"], lb=inc["lb"], ub=inc["ub"], hook_s=inc["hook_s"], orden="-".join(orden))
    if inc["bins"] is None: out["estado"] = "SIN_PUNTO"; a.write_text(json.dumps(out)); return out
    inst = Instance.read(*paths(REPO, n, fam, x)); sols = {}
    for b in orden:
        if b == "R":
            s, c, seg, p = run_iterative(inst, inc["bins"], inc["lb"], TOTAL); out.update(R_ub=max(s), R_s=round(seg, 2), R_pasos=p)
        else:
            i, s = global_y_reparar(inst, inc["bins"], inc["lb"], TOTAL, SEG_G, pista=False)
            out.update(G_ub=i["ub_global"], G_estado=i["estado_global"], G_s=i["s_global"], G_tray=json.dumps(i["tray"]), GR_ub=i["ub"], GR_s=i["s"], GR_pasos=i["pasos"])
        inst.validate(s, max(s)); sols[b] = s
    out["estado"] = "OK"; (d / f"{x}.sol.json").write_text(json.dumps(sols)); a.write_text(json.dumps(out)); return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--lista", type=Path, required=True); ap.add_argument("--work", type=Path, required=True)
    ap.add_argument("--results", type=Path, required=True); ap.add_argument("--cores", type=int, nargs="+", required=True); a = ap.parse_args()
    F = list(csv.DictReader(open(a.lista, encoding="utf-8"))); ctx = mp.get_context("spawn"); q = ctx.Queue(); res, mal = [], 0
    for c in a.cores: q.put(c)
    with ProcessPoolExecutor(len(a.cores), mp_context=ctx, initializer=init_worker, initargs=(q,)) as ex:
        fu = {ex.submit(caso, a.work, f, random.Random(20261222 + k).sample(["R", "GR"], 2)): f for k, f in enumerate(F)}
        for t in as_completed(fu):
            try: r = t.result(); res.append(r); print(r["instance"], r["estado"], "lb", r["lb"], "ub", r["ub"], "R", r.get("R_ub"), "G", r.get("G_ub"), "GR", r.get("GR_ub"), r.get("GR_s"), flush=True)
            except Exception as e: mal += 1; print("FALLA", fu[t]["instance"], repr(e), flush=True)
    res.sort(key=lambda r: (r["banda"], r["instance"])); llaves = list(dict.fromkeys(k for r in res for k in r)); a.results.parent.mkdir(parents=True, exist_ok=True)
    save([{k: r.get(k, "") for k in llaves} for r in res], a.results); print("FIN:", len(res), "pares,", mal, "fallas", flush=True)


if __name__ == "__main__": main()
