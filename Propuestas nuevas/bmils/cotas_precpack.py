"""LB (y UB) de PrecPack para los pares de la tabla 1 que quedaron abiertos. Uso: cotas_precpack.py archivo.csv seg procesos. Deja archivo_lb.csv y rehace el resumen con la mejor LB."""
import sys, csv, subprocess, tempfile
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
W = Path("C:/Users/ignac/Documents/Codex/2026-12-11/ne/work"); D = W / "PrecPack/data"
def uno(a):
    r, seg = a; n, x, v = int(r["n"]), f"instance_n={r['n']}_{r['k']}", r["var"]
    if r["H"] == r["lb"]: return r, int(r["lb"]), int(r["H"])
    with tempfile.TemporaryDirectory() as t:
        c = [str(W / "buildplain/precpack.exe"), "--problem", {"S": "salbp-i", "P": "bpp-p"}.get(v, "bpp-gp"), "--instance", str(D / f"instances/otto/n_{n:04d}/{x}.txt"), "--output-dir", t, "--time-limit", seg, "--memory-limit-mb", "1500"]
        if v in ("01", "03"): c += ["--graph", str(D / f"bpp-gp-graphs/separation-{v}/n_{n:04d}/{x}.graph")]
        p = subprocess.run(c, capture_output=True, text=True); assert p.returncode == 0, (p.returncode, p.stderr[-300:]); f, = Path(t).glob("*_Results.csv"); q, = csv.DictReader(open(f)); return r, int(q["lower_bound"]), int(q["upper_bound"])
if __name__ == "__main__":
    R = list(csv.DictReader(open(sys.argv[1])))
    with ThreadPoolExecutor(int(sys.argv[3])) as e: S = list(e.map(uno, [(r, sys.argv[2]) for r in R]))
    w = csv.writer(open(sys.argv[1].replace(".csv", "_lb.csv"), "w", newline="")); w.writerow(["n", "k", "var", "lb_propia", "lb_precpack", "ub_precpack", "H"]); w.writerows([r["n"], r["k"], r["var"], r["lb"], l, u, r["H"]] for r, l, u in S)
    for v in dict.fromkeys(r["var"] for r in R):
        Q = [(int(r["H"]), max(int(r["lb"]), l), u) for r, l, u in S if r["var"] == v]; assert all(b <= min(h, u) for h, b, u in Q)
        print(R[0]["n"], v, f"optimos {sum(h == b for h, b, _ in Q)}/42 brecha {sum(100 * (h - b) / h for h, b, _ in Q) / 42:.2f} % | BM-ILS peor que UB de PrecPack en {sum(h > u for h, b, u in Q)}, mejor en {sum(h < u for h, b, u in Q)}", flush=True)
