import csv
DATOS = "C:/Users/ignac/Documents/Codex/2026-12-11/ne/work/PrecPack/data"
EST = "C:/Users/ignac/OneDrive/Escritorio/BPP-GP/Familia 0-1/estructura_pares.csv"
def pares(): return list(csv.DictReader(open(EST, encoding="utf-8")))
def leer_instancia(n, inst):
    ruta = f"{DATOS}/instances/otto/n_{int(n):04d}/{inst}.txt"
    sec, C, w = None, None, {}
    for l in open(ruta, encoding="utf-8-sig"):
        s = l.strip()
        if not s or s.startswith("#"): continue
        if s.startswith("<"): sec = s.lower(); continue
        if sec == "<cycle time>": C = int(s)
        elif sec == "<task times>":
            i, p = s.split(); w[int(i) - 1] = int(p)
    return C, [w[i] for i in range(len(w))]
def leer_grafo(fam, n, inst):
    ruta = f"{DATOS}/bpp-gp-graphs/{fam}/n_{int(n):04d}/{inst}.graph"
    L = [l.split() for l in open(ruta) if l.strip()]
    return [(int(a) - 1, int(b) - 1, int(t)) for a, b, t in L[1:]]
