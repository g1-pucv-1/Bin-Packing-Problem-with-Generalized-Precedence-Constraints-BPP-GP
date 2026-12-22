"""B2: el método (iterativa guiada) con otras semillas de CP-SAT (PROTOCOLO.md).

Usa sin cambios el runner de la fase 2 (Respuesta revision/Fase 2/ejecutar_fase2.py):
mismo binario buildplain, 75 s, 24 GiB, mismo punto de reparación, 4 procesos. Lo único
que cambia es la semilla de CP-SAT en el subproblema (piloto_otto.repair fija
random_seed = 1): aquí se reemplaza por la variable de entorno SEMILLA_CPSAT al momento
de resolver. La semilla 1 es la corrida de la fase 2.

Uso: python -I ejecutar_b2.py --semilla 2 --evaluacion brecha1 --work corridas_b2_s2_brecha1 \
         --results resultados_b2_s2_brecha1.csv --cores 0 2 4 6 [--solo N] [--limite 75]
"""
import os
import sys
import types
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import comun  # noqa: F401  (rutas)

import piloto_otto
from ortools.sat.python import cp_model as _cp

LLAMADAS = {"n": 0}


class _SolverConSemilla(_cp.CpSolver):
    def solve(self, model, *args, **kwargs):
        self.parameters.random_seed = int(os.environ["SEMILLA_CPSAT"])
        LLAMADAS["n"] += 1
        return super().solve(model, *args, **kwargs)


_shim = types.SimpleNamespace(**{k: getattr(_cp, k) for k in dir(_cp) if not k.startswith("__")})
_shim.CpSolver = _SolverConSemilla
# Se aplica también en los procesos hijos (spawn importa este archivo como __mp_main__).
piloto_otto.cp_model = _shim


def main():
    args = sys.argv[1:]
    i = args.index("--semilla")
    semilla = int(args[i + 1])
    del args[i:i + 2]
    assert semilla != 1, "la semilla 1 ya es la corrida de la fase 2"
    os.environ["SEMILLA_CPSAT"] = str(semilla)
    import ejecutar_fase2
    for ev in ejecutar_fase2.EVALUACIONES.values():
        ev["brazos"] = ("iterativa",)
    sys.argv = ["ejecutar_fase2.py"] + args
    ejecutar_fase2.main()


if __name__ == "__main__":
    main()
