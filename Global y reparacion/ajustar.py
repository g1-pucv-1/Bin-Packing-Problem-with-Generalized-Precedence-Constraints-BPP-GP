"""Elige la configuracion de un hilo en 8 pares YA USADOS (no entran en lista.csv)."""
import sys, json
from pathlib import Path
from multiprocessing import Pool
sys.path.insert(0, str(Path(__file__).resolve().parent))
from metodo import global_min, REPO
from evaluar_75 import paths
from piloto_otto import Instance
from capturar_incumbentes import capturar
P = [(500, "500_140"), (750, "750_145"), (750, "750_249"), (750, "750_229"), (1000, "1000_133"), (1000, "1000_127"), (1000, "1000_100"), (1000, "1000_381")]
CONF = {"1h_pista": {}, "1h_sin_pista": dict(pista=False), "1h_interc": dict(intercalar=True), "1h_interc_sin": dict(intercalar=True, pista=False), "8h_pista": dict(workers=8)}
W = Path(__file__).resolve().parent / "ajuste"; F = "separation-03"
def uno(a):
    (n, x), c = a; x = "instance_n=" + x; inc = capturar(W, n, F, x); inst = Instance.read(*paths(REPO, n, F, x))
    s, e, t = global_min(inst, inc["bins"], inc["lb"], 15, **CONF[c]); inst.validate(s, max(s)); return x, c, inc["lb"], inc["ub"], max(s), e, t[-3:]
if __name__ == "__main__":
    cs = sys.argv[2:]
    with Pool(int(sys.argv[1])) as p:
        list(p.starmap(capturar, [(W, n, F, "instance_n=" + x) for n, x in P]))
        for r in p.imap_unordered(uno, [(q, c) for q in P for c in cs]): print(*r, flush=True)
