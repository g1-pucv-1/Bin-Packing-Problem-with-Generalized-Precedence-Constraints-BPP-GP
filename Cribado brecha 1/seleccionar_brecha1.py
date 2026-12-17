"""Aplica las reglas de selección de PROTOCOLO.md al resultado del cribado.

  1. Población: pares con gap_init = 1 en cribado_completo.csv.
  2. Pares de bases con resultados ya vistos (64 excluidas + 30 de diseño) -> diseño.
  3. Resto: se reparte por instancia base con random.Random(20261216); 2/3 de las
     bases (redondeo hacia arriba) a evaluación y el resto a diseño.
  4. Aviso si la evaluación queda con menos de 40 pares.
"""

from math import ceil
from pathlib import Path
import csv
import hashlib
import random
import sys

sys.stdout.reconfigure(encoding="utf-8")
SEMILLA = 20261216
AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent


def leer(ruta):
    with ruta.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def clave_base(base):
    n, k = base.removeprefix("instance_n=").split("_")
    return int(n), int(k)


vistas = ({r["instance"] for r in leer(RAIZ / "Evaluacion reservada/bases_excluidas.csv")}
          | {r["instance"] for r in leer(RAIZ / "Medicion/diseno/lista_diseno.csv")})
assert len(vistas) == 94, len(vistas)

cribado = leer(AQUI / "cribado_completo.csv")
assert len(cribado) == 3150, f"cribado incompleto: {len(cribado)} pares"
brecha1 = [r for r in cribado if r["gap_init"] == "1"]

diseno = [r for r in brecha1 if r["instance"] in vistas]
nuevas = sorted({r["instance"] for r in brecha1 if r["instance"] not in vistas}, key=clave_base)
random.Random(SEMILLA).shuffle(nuevas)
k = ceil(2 * len(nuevas) / 3)
a_evaluacion = set(nuevas[:k])
evaluacion = [r for r in brecha1 if r["instance"] in a_evaluacion]
diseno += [r for r in brecha1 if r["instance"] in set(nuevas[k:])]

campos = ["n", "family", "instance", "lb_init", "ub_init", "gap_init"]
for nombre, filas in (("lista_evaluacion_brecha1.csv", evaluacion),
                      ("lista_diseno_brecha1.csv", diseno)):
    filas.sort(key=lambda r: (clave_base(r["instance"]), r["family"]))
    with (AQUI / nombre).open("w", newline="", encoding="utf-8") as f:
        escritor = csv.DictWriter(f, fieldnames=campos, extrasaction="ignore")
        escritor.writeheader()
        escritor.writerows(filas)
    huella = hashlib.sha256((AQUI / nombre).read_bytes()).hexdigest()
    print(f"{nombre}: {len(filas)} pares de {len({r['instance'] for r in filas})} bases; "
          f"SHA-256 {huella}")

print(f"Brecha 1: {len(brecha1)} de {len(cribado)} pares; bases nuevas {len(nuevas)}, "
      f"a evaluación {k}")
if len(evaluacion) < 40:
    print("AVISO: la evaluación tiene menos de 40 pares; decidir con el equipo antes de seguir.")
