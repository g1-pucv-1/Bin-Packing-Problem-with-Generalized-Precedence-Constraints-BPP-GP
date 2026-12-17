"""Diagnóstico: tamaño de la instancia tras el preprocesamiento de PrecPack (search_instance)
en los 248 pares de las dos evaluaciones. PrecPack solo usa Gurobi (refuerzo de la cota en
la raíz) si ese tamaño es <= 100 (kMaximumPositionFreeRootItems, root_column_generation.hpp).

Usa una copia del código con una línea extra que imprime SEARCH_ITEMS en stderr
(PRECPACK_DIAG_SEARCH=1); los binarios de las evaluaciones no se tocan.
Uso: python -I tamano_busqueda.py --exe <precpack diag> [--hilos 6]
"""
import argparse, csv, os, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
AQUI = Path(__file__).resolve().parent; BPP = AQUI.parent
TRABAJO = Path("C:/Users/ignac/Documents/Codex/2026-12-11/ne/work")
for _r in (BPP / "Medicion", BPP / "Prueba Piloto", TRABAJO / "pydeps"): sys.path.insert(0, str(_r))
sys.stdout.reconfigure(encoding="utf-8")
from evaluar_75 import paths

LISTAS = (("brecha1", BPP / "Cribado brecha 1/lista_evaluacion_brecha1.csv"),
          ("brecha23", BPP / "Brecha 2-3/lista_evaluacion_brecha23.csv"))

def correr(exe, conj, r):
    items, graph = paths(TRABAJO / "PrecPack", int(r["n"]), r["family"], r["instance"])
    with tempfile.TemporaryDirectory() as tmp:
        env = dict(os.environ, PRECPACK_DIAG_SEARCH="1")
        p = subprocess.run([exe, "--problem", "bpp-gp", "--instance", str(items), "--graph", str(graph),
                            "--output-dir", tmp, "--time-limit", "5", "--memory-limit-mb", "24576"],
                           capture_output=True, text=True, env=env)
    m = re.search(r"SEARCH_ITEMS (\d+) LB (\d+)", p.stderr)
    return dict(conjunto=conj, n=r["n"], family=r["family"], instance=r["instance"],
                search_items=m.group(1) if m else "", lb_init=m.group(2) if m else "")

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--exe", required=True); ap.add_argument("--hilos", type=int, default=6)
    a = ap.parse_args()
    tareas = [(c, r) for c, f in LISTAS for r in csv.DictReader(open(f, encoding="utf-8"))]
    with ThreadPoolExecutor(a.hilos) as ex:
        filas = list(ex.map(lambda t: correr(a.exe, *t), tareas))
    with open(AQUI / "tamano_busqueda.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(filas[0])); w.writeheader(); w.writerows(filas)
    v = [int(f["search_items"]) for f in filas if f["search_items"]]
    print(f"{len(filas)} pares; con dato {len(v)}; <= 100 ítems: {sum(x <= 100 for x in v)}; "
          f"mínimo {min(v)}, mediana {sorted(v)[len(v)//2]}, máximo {max(v)}")

if __name__ == "__main__":
    main()
