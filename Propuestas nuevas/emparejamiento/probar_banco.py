"""Compara configuraciones en banco/. Uso: probar_banco.py seg semilla filtro config [config...]; config = segh,Lmax,ancho,meseta,modo,filtro,empuje,gamma
filtro: prefijos separados por | (p. ej. P_500|R_). Todas las corridas de todas las configuraciones se reparten entre 8 procesos."""
import sys, json, glob, os, subprocess; from concurrent.futures import ThreadPoolExecutor
seg, sem, pre = float(sys.argv[1]), sys.argv[2], sys.argv[3].split("|"); K = sys.argv[4:]
B = {f[6:-5]: json.load(open(f)) for f in sorted(glob.glob("banco/*.json")) if any(f[6:].startswith(p) for p in pre)}
def uno(a):
    k, b = a; d = B[b]; sh, *o = k.split(","); n = d["n"]
    e = f"{n} {d['C']} {len(d['arcs'])}\n{' '.join(map(str, d['w']))}\n" + "\n".join("%d %d %d" % tuple(z) for z in d["arcs"]) + f"\n{d['lb']} {seg} {sem} 4 {sh} {o[0]} {o[1]} {o[2]}\n{' '.join(o[3:])}\n{' '.join(map(str, d['u']))}\n"
    r = subprocess.run([os.environ.get("EXE", "./buscar.exe")], input=e, capture_output=True, text=True).stdout.split("\n"); q = r[0].split(); pos = list(map(int, r[1].split())); c = {}
    for i, p in enumerate(pos): c[p] = c.get(p, 0) + d["w"][i]
    assert len(pos) == n and min(pos) >= 1 and max(pos) == int(q[0]) and max(c.values()) <= d["C"] and all(pos[j] - pos[i] >= t for i, j, t in d["arcs"]), (b, k)
    return int(q[0]) - d["lb"], q
with ThreadPoolExecutor(8) as ex: R = dict(zip([(k, b) for b in B for k in K], ex.map(uno, [(k, b) for b in B for k in K])))
G = ["C_", "P_500", "P_750", "P_1000", "R_"]
for k in K:
    o = []
    for g in G:
        v = [R[k, b][0] for b in B if b.startswith(g)]
        if v: o.append(f"{g}: suma {sum(v)} de {len(v)}, cierra {v.count(0)}")
    n = len(B); print(k, "|", " | ".join(o), "| tramos", sum(int(R[k, b][1][5]) for b in B) // n, "pasos de expulsion", sum(int(R[k, b][1][8]) for b in B) // n, "H tras ventanas", sum(int(R[k, b][1][9]) for b in B) // n, flush=True)
if os.environ.get("DET"): [print(b, "lb", B[b]["lb"], "ref", B[b]["ref"], "H", *[R[k, b][1][0] for k in K]) for b in B]
