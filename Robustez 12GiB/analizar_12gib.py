"""Análisis prefijado de la prueba a 300 s con 12 GiB (PROTOCOLO.md).

1. Combina: para cada corrida, el resultado con 12 GiB si se repitió y el de
   4 GiB si no (las que no tocaron el tope). Escribe resultados_robustez.csv y
   copia lista_robustez.csv en esta carpeta.
2. Ejecuta sin cambios el análisis de Robustez 300s/analizar_robustez.py sobre
   esos archivos (mismas métricas que el experimento 18).
3. Agrega la lectura prefijada de los decisivos: para los pares que el
   original no certifica, si termina por tiempo (el método certifica algo que
   el original no resuelve con 300 s y 12 GiB) o por memoria (indeterminado).

Con --clase decisivo (opción B) solo se repiten las corridas de los pares
decisivos; las de los pares "ninguno" que agotaron la memoria se conservan con
4 GiB, y los totales de población se rotulan como mixtos.
"""
from pathlib import Path
import argparse, csv, shutil, sys
from collections import Counter
sys.stdout.reconfigure(encoding="utf-8")
AQUI = Path(__file__).resolve().parent
ROB = AQUI.parent / "Robustez 300s"
ap = argparse.ArgumentParser(); ap.add_argument("--clase", choices=("decisivo", "ninguno")); CLASE = ap.parse_args().clase
nuevas = {(r["instance"], r["family"], r["arm"]): r
          for r in csv.DictReader(open(AQUI / "resultados_12gib.csv", encoding="utf-8"))}
pedidas = {(r["instance"], r["family"], r["arm"]) for r in csv.DictReader(open(AQUI / "lista_12gib.csv", encoding="utf-8"))
           if CLASE is None or r["clase75"] == CLASE}
faltan = pedidas - set(nuevas)
assert not faltan, f"faltan {len(faltan)} corridas con 12 GiB"
viejas = list(csv.DictReader(open(ROB / "resultados_robustez.csv", encoding="utf-8")))
combinadas = []
for r in viejas:
    k = (r["instance"], r["family"], r["arm"])
    if k in pedidas:
        combinadas.append(nuevas[k])
    else:
        assert r["status"] != "MEMORY_LIMIT" or CLASE is not None, k
        combinadas.append(r)
campos = list(viejas[0])
with open(AQUI / "resultados_robustez.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=campos, extrasaction="ignore"); w.writeheader(); w.writerows(combinadas)
shutil.copy(ROB / "lista_robustez.csv", AQUI / "lista_robustez.csv")
print("# Prueba a 300 s con 12 GiB (combinada)\n")
print(f"Corridas repetidas con 12 GiB: {len(pedidas)}; reutilizadas de 4 GiB: {len(combinadas) - len(pedidas)}")
if CLASE:
    print(f"Opción B: solo se repitieron los pares {CLASE}. Las demás corridas sin memoria siguen con 4 GiB, "
          "así que los totales de población son MIXTOS y no sustituyen a los del experimento 18.")
print("Estados de las repetidas:", dict(Counter((r['arm'], r['status']) for r in nuevas.values())))
print(f"Pico máximo con 12 GiB: {max(int(r['peak_bytes']) for r in nuevas.values()) / 2**30:.2f} GiB\n")
fuente = (ROB / "analizar_robustez.py").read_text(encoding="utf-8")
exec(compile(fuente, str(AQUI / "analizar_robustez.py"), "exec"),
     {"__file__": str(AQUI / "analizar_robustez.py"), "__name__": "__main__"})
# Lectura prefijada de los decisivos
lista = {(r["instance"], r["family"]): r for r in csv.DictReader(open(AQUI / "lista_robustez.csv", encoding="utf-8"))}
por_par = {}
for r in combinadas:
    por_par.setdefault((r["instance"], r["family"]), {})[r["arm"]] = r
print("\n===== Lectura prefijada: decisivos a 75 s =====")
for conj in ("brecha1", "brecha23"):
    c = Counter()
    for k, v in por_par.items():
        if lista[k]["conjunto"] != conj or lista[k]["clase75"] != "decisivo":
            continue
        b = v["baseline"]
        if b["status"] == "OPTIMAL" and float(b["solver_s"]) <= 300:
            c["original certifica (adelanto)"] += 1
        elif b["status"] == "TIME_LIMIT":
            c["original agota 300 s (el método resuelve y el original no)"] += 1
        else:
            c[f"original termina en {b['status']} (indeterminado)"] += 1
    print(conj, dict(c))
