"""Brazos `regla` y `regla_rep` de ../Comparacion con regla/ejecutar.py, sin cambios, sobre otro directorio de instancias.
Uso: python -I evaluar.py <directorio> --lista lista.csv --work corridas --results resultados.csv --cores 0 2 4 6"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "Comparacion con regla"))
import ejecutar
if __name__ == "__main__": ejecutar.REPO = Path(sys.argv.pop(1)).resolve(); assert ejecutar.REPO.is_dir(); ejecutar.main()
