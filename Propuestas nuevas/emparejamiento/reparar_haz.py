"""Reparacion iterativa guiada (la actual) desde las soluciones del haz. Uso: reparar_haz.py salida_haz.csv seg brecha_max"""
import sys, csv, json, time
from pathlib import Path
from multiprocessing import Pool
sys.path[:0] = [".", "../sondas", "../../Prueba Piloto", "../../Brecha 2-3", "C:/Users/ignac/Documents/Codex/2026-12-11/ne/work/pydeps"]
from comun import DATOS
from piloto_otto import Instance
from reparacion_iterativa import run_iterative
def uno(a):
    f, seg = a; n = int(f['n']); fam = "separation-" + f['fam']
    I = Instance.read(Path(f"{DATOS}/instances/otto/n_{n:04d}/{f['inst']}.txt"), Path(f"{DATOS}/bpp-gp-graphs/{fam}/n_{n:04d}/{f['inst']}.graph"))
    pos = json.load(open(f"soluciones/{f['inst']}_{f['fam']}.json")); lb = max(int(f['lb_emp']), int(f['lb600']) if f['lb600'] == f['ub600'] else 0)
    t = time.time(); sol, c, *_ = run_iterative(I, pos, lb, seg); I.validate(sol, max(sol))
    return f['inst'], f['fam'], "lb", lb, "lb600", f['lb600'], "ub600", f['ub600'], "haz", max(pos), "rep", max(sol), round(time.time() - t, 1), dict(c)
if __name__ == "__main__":
    F = [f for f in csv.DictReader(open(sys.argv[1], encoding="utf-8")) if int(f['haz']) - int(f['lb_emp']) <= int(sys.argv[3])]
    with Pool(4) as p:
        for x in p.imap_unordered(uno, [(f, float(sys.argv[2])) for f in F]): print(*x, flush=True)
