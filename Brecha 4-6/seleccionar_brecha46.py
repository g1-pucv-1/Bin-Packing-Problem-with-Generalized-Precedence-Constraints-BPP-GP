"""Selección de pares con brecha 4 a 6 para diseño y evaluación.

  1. Población: pares con gap_init en {4, 5, 6} en Cribado brecha 1/cribado_completo.csv
     (brecha medida al terminar la inicialización; intención de tratar).
  2. Pares cuya instancia base ya tiene resultados vistos -> diseño: las 94 bases
     de pilotos y primer diseño, y las bases de los 243 pares con brecha 1 y de los 145 con brecha 2 o 3.
  3. El resto se baraja por instancia base con random.Random(20261218). Van a
     evaluación round(2/3 * total) pares y el resto a diseño.
"""
from pathlib import Path
import csv, hashlib, random, sys

sys.stdout.reconfigure(encoding="utf-8")
SEMILLA = 20261218
AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent


def leer(p):
    with open(p, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def clave(base):
    n, k = base.removeprefix("instance_n=").split("_")
    return int(n), int(k)


vistas = ({r["instance"] for r in leer(RAIZ / "Evaluacion reservada/bases_excluidas.csv")}
          | {r["instance"] for r in leer(RAIZ / "Medicion/diseno/lista_diseno.csv")}
          | {r["instance"] for r in leer(RAIZ / "Cribado brecha 1/lista_diseno_brecha1.csv")}
          | {r["instance"] for r in leer(RAIZ / "Cribado brecha 1/lista_evaluacion_brecha1.csv")}
          | {r["instance"] for r in leer(RAIZ / "Brecha 2-3/lista_diseno_brecha23.csv")}
          | {r["instance"] for r in leer(RAIZ / "Brecha 2-3/lista_evaluacion_brecha23.csv")})
cribado = leer(RAIZ / "Cribado brecha 1/cribado_completo.csv")
assert len(cribado) == 3150
poblacion = [r for r in cribado if r["gap_init"] in ("4", "5", "6")]
diseno = [r for r in poblacion if r["instance"] in vistas]
nuevas = sorted({r["instance"] for r in poblacion if r["instance"] not in vistas}, key=clave)
random.Random(SEMILLA).shuffle(nuevas)
k = round(2 * len(poblacion) / 3)
a_eval = set(nuevas[:k])
evaluacion = [r for r in poblacion if r["instance"] in a_eval]
diseno += [r for r in poblacion if r["instance"] in set(nuevas[k:])]

campos = ["n", "family", "instance", "lb_init", "ub_init", "gap_init"]
for nombre, filas in (("lista_evaluacion_brecha46.csv", evaluacion),
                      ("lista_diseno_brecha46.csv", diseno)):
    filas.sort(key=lambda r: (clave(r["instance"]), r["family"]))
    with open(AQUI / nombre, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=campos, extrasaction="ignore")
        w.writeheader(); w.writerows(filas)
    h = hashlib.sha256((AQUI / nombre).read_bytes()).hexdigest()
    brechas = {g: sum(r["gap_init"] == g for r in filas) for g in ("4", "5", "6")}
    print(f"{nombre}: {len(filas)} pares de {len({r['instance'] for r in filas})} bases;"
          f" brechas 4/5/6: {brechas['4']}/{brechas['5']}/{brechas['6']}; SHA-256 {h}")
print(f"Población: {len(poblacion)} pares; bases ya vistas: {len(poblacion) - len(nuevas)}")
