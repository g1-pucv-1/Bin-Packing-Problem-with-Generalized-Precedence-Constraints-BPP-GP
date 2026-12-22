import sys, os, multiprocessing as mp
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import ejecutar_b2  # aplica el parche como en la corrida real
from concurrent.futures import ProcessPoolExecutor

def en_hijo(_):
    import piloto_otto
    return piloto_otto.cp_model.CpSolver.__name__, os.environ.get("SEMILLA_CPSAT")

if __name__ == "__main__":
    os.environ["SEMILLA_CPSAT"] = "2"
    with ProcessPoolExecutor(2, mp_context=mp.get_context("spawn")) as ex:
        print(list(ex.map(en_hijo, range(2))))
