"""Contraste con la tabla 3 de Kramer et al. (2017): clases de items grandes de SALBP-I con 1.000 items, 5 pares por clase (1, 7, 13, 19 y 25). 60 s."""
import csv
from concurrent.futures import ProcessPoolExecutor
from tabla1 import uno
PUB = {26: (.42, .34), 101: (.56, .48), 176: (.99, .86), 251: (1.82, 1.67), 326: (.51, .44), 401: (1.14, 1.07), 476: (2.02, 1.89)}    # 180 s y 300 s
if __name__ == "__main__":
    T = [(1000, k + d, "S", 60) for k in PUB for d in (0, 6, 12, 18, 24)]
    with ProcessPoolExecutor(7) as e: R = list(e.map(uno, T))
    w = csv.DictWriter(open("tabla3_1000_S.csv", "w", newline=""), R[0].keys()); w.writeheader(); w.writerows(R); M = []
    for k, (a, b) in PUB.items(): g = [100 * (r["H"] - r["lb"]) / r["H"] for r in R if k <= r["k"] < k + 25]; M.append(sum(g) / 5); print(f"clase {k}-{k + 24}: nuestra {M[-1]:.2f} % | publicada {a:.2f} (180 s) {b:.2f} (300 s)")
    print(f"media: nuestra {sum(M) / 7:.2f} | publicada {sum(p[0] for p in PUB.values()) / 7:.2f} (180 s) {sum(p[1] for p in PUB.values()) / 7:.2f} (300 s)")
