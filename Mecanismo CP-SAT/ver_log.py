import sys; sys.path.insert(0, "."); from base import *
from multiprocessing import Pool
P = [("separation-03", "instance_n=" + x) for x in ("750_248", "1000_92", "1000_94", "1000_76", "1000_80", "1000_241")] + [k for k, r in RES.items() if k[0] == "separation-01"][::9][:6]
def f(k):
    I, lb, ub = cargar(*k); u, st, t, L, s = resolver(I, lb, ub, log=True); (A / "logs").mkdir(exist_ok=True); (A / "logs" / f"{k[0][-2:]}_{k[1][11:]}.log").write_text(L, encoding="utf-8")
    return k, lb, ub, u, st, t, [l.strip()[:150] for l in L.split("\n") if l.startswith("#") and "Bound" not in l and not l.startswith("#Mod")]
if __name__ == "__main__":
    with Pool(4) as p:
        for r in p.imap(f, P): print(*r[:6]); [print("     ", l) for l in r[6][:9]]
