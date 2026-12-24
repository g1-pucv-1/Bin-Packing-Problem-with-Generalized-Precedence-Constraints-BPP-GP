import sys, subprocess
from pathlib import Path
A = Path(__file__).resolve().parent; R = A.parents[1]; sys.path[:0] = [str(A.parent / "sondas"), str(A.parent / "emparejamiento"), str(R / "Prueba Piloto"), "C:/Users/ignac/Documents/Codex/2026-12-11/ne/work/pydeps"]
from comun import DATOS, leer_instancia, leer_grafo
def leer(n, k, fam):
    """fam: '01', '03', 'P' (BPP-P, t = 1) o 'S' (SALBP-I, t = 0)."""
    x = f"instance_n={n}_{k}"; C, w = leer_instancia(n, x); arcs = leer_grafo("separation-" + (fam if fam in ("01", "03") else "01"), n, x)
    return C, w, arcs if fam in ("01", "03") else [(i, j, int(fam == "P")) for i, j, _ in arcs]
def correr(C, w, arcs, lb, seg, sem=1, sol=None):
    e = f"{len(w)} {C} {len(arcs)}\n{' '.join(map(str, w))}\n" + "\n".join("%d %d %d" % a for a in arcs) + f"\n{lb} {seg} {sem}\n" + (f"{max(sol)} {' '.join(map(str, sol))}\n" if sol else "")
    p = subprocess.run([str(A / "bmils.exe")], input=e, capture_output=True, text=True); o = p.stdout.split("\n"); assert p.returncode == 0, (p.returncode, p.stdout[:200])
    H, tb, tt, H0, it, ls = o[0].split(); b = list(map(int, o[1].split())); c = {}
    for i, q in enumerate(b): c[q] = c.get(q, 0) + w[i]
    assert min(b) >= 1 and max(b) == int(H) and max(c.values()) <= C and all(b[j] - b[i] >= t for i, j, t in arcs)      # validacion externa
    return dict(H=int(H), t_mejor=float(tb), t=float(tt), H0=int(H0), it=int(it), ls=int(ls), hist=[(float(a), int(z)) for a, z in (q.split(":") for q in o[2].split())], pos=b)
