"""Repite con 12 GiB las corridas de lista_12gib.csv (300 s, un proceso).

Usa la función solve() de Robustez 300s/ejecutar_robustez.py sin cambios:
mismo binario, misma integración, mismo presupuesto de reparación (0,75 s) y
mismo sample_rank que en la prueba a 4 GiB. Solo cambia --memoria (12288 MiB).
Se puede reanudar: una corrida con telemetry.json no se repite.

  python -I ejecutar_12gib.py --work corridas --results resultados_12gib.csv --core 0 --clase decisivo

--clase decisivo corre solo las 39 corridas del original en pares decisivos
(opción B, elegida el 18-12-2026).
"""
from pathlib import Path
import argparse, csv, sys
AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / "Robustez 300s"))
import ejecutar_robustez as er  # noqa: E402  (configura rutas, PATH y stdout)
from evaluar_75 import save  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", type=Path, default=er.TRABAJO / "PrecPack")
    ap.add_argument("--exe", type=Path, default=er.TRABAJO / "buildplain/precpack.exe")
    ap.add_argument("--lista", type=Path, default=AQUI / "lista_12gib.csv")
    ap.add_argument("--work", type=Path, required=True)
    ap.add_argument("--results", type=Path, required=True)
    ap.add_argument("--core", type=int, default=0)
    ap.add_argument("--solo", type=int)
    ap.add_argument("--clase", choices=("decisivo", "ninguno"))
    ap.add_argument("--limite", type=float, default=300)
    ap.add_argument("--memoria", type=int, default=12288)
    args = ap.parse_args()
    args.exe = args.exe.resolve()
    class _Cola:  # init_worker de las evaluaciones espera una cola con el núcleo
        def get(self): return args.core
    er.init_worker(_Cola())  # un solo proceso, fijado a un núcleo como en las demás pruebas
    lista = list(csv.DictReader(open(args.lista, encoding="utf-8")))
    if args.clase:
        lista = [r for r in lista if r["clase75"] == args.clase]
    if args.solo:
        lista = lista[:args.solo]
    print(f"{len(lista)} corridas, límite {args.limite:g} s, {args.memoria} MiB, 1 proceso", flush=True)
    filas, fallas = [], 0
    for r in lista:
        try:
            f = er.solve(args, int(r["n"]), r["family"], r["instance"], r["arm"], int(r["sample_rank"]))
            filas.append(f)
            print(f"{r['instance']} {r['family']} {r['arm']} {f['lower']}..{f['upper']} {f['status']} "
                  f"{f['solver_s']:.2f}s pico={f['peak_bytes'] / 2**30:.2f} GiB", flush=True)
        except Exception as e:
            fallas += 1
            print(f"FALLA {r['instance']} {r['family']} {r['arm']}: {e!r}", flush=True)
        save(sorted(filas, key=lambda x: (x["family"], x["n"], x["instance"], x["arm"])), args.results)
    print(f"FIN: {len(filas)} corridas, {fallas} fallas", flush=True)


if __name__ == "__main__":
    main()
