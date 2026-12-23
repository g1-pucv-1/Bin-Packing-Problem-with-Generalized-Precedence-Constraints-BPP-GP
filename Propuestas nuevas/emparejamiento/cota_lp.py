"""Cota LP de configuraciones para items grandes, con conflictos de precedencia entre grandes.
Una configuracion = a lo mas dos items > C/3 compatibles + items chicos que quepan (los conflictos de los
chicos se relajan: la cota sigue siendo valida). Generacion de columnas con pywraplp/GLOP. La cota usa solo los
duales, reescalados por el valor maximo de una configuracion, asi que vale aunque el LP no termine.
"""
import sys, time, math
sys.path.insert(0, "C:/Users/ignac/Documents/Codex/2026-12-11/ne/work/pydeps")
import numpy as np
from ortools.linear_solver import pywraplp


class LP:
    def __init__(self, cota, S=None):
        """cota: cota_emp.Cota (da pesos y compatibilidad)."""
        S = np.arange(cota.n) if S is None else np.asarray(S); self.C = C = cota.C; w = cota.w
        self.G = S[cota.grande[S]]; self.P = S[~cota.grande[S]]; self.wg = w[self.G]; self.wp = w[self.P]; g = len(self.G)
        self.hueco = np.full((g + 1, g + 1), -1, dtype=np.int64)   # indice g = nadie
        c = cota.comp[np.ix_(self.G, self.G)]; self.hueco[:g, :g] = np.where(c, C - self.wg[:, None] - self.wg[None, :], -1)
        self.hueco[:g, g] = self.hueco[g, :g] = C - self.wg; self.hueco[g, g] = C; self.g = g

    def mochila(self, v):
        """K[r] = mejor valor de chicos con peso <= r; guarda decisiones."""
        K = np.zeros(self.C + 1); self.dec = []
        for x, p in zip(self.wp, v):
            t = np.zeros(self.C + 1, dtype=bool)
            if p > 1e-12: N = K[:-x] + p; t[x:] = N > K[x:] + 1e-12; K[x:] = np.where(t[x:], N, K[x:])
            self.dec.append(t)
        return K

    def chicos(self, r):
        o = []
        for a in range(len(self.wp) - 1, -1, -1):
            if self.dec[a][r]: o.append(a); r -= self.wp[a]
        return o

    def valores(self, u):
        ug = np.append(u[:self.g], 0.0); K = self.mochila(u[self.g:]); return np.where(self.hueco >= 0, ug[:, None] + ug[None, :] + K[np.maximum(self.hueco, 0)], -1.0)

    def resolver(self, seg=20.0, tope=None):
        t0 = time.perf_counter(); g, m = self.g, self.g + len(self.P); s = pywraplp.Solver.CreateSolver("GLOP"); ob = s.Objective(); ob.SetMinimization()
        R = [s.Constraint(1, s.infinity()) for _ in range(m)]; vistas = set(); self.best = 0.0; self.u = np.zeros(m); self.it = 0
        def col(I):
            k = tuple(sorted(I))
            if k in vistas or not k: return 0
            vistas.add(k); x = s.NumVar(0, s.infinity(), ""); ob.SetCoefficient(x, 1)
            for i in k: R[i].SetCoefficient(x, 1)
            return 1
        for i in range(m): col([i])
        for i in range(g):   # la pareja mas pesada compatible
            j = np.where(self.hueco[i, :g] >= 0, self.wg, -1).argmax() if g else 0
            if self.hueco[i, j] >= 0: col([i, j])
        while True:
            s.Solve(); self.it += 1; u = np.array([max(0.0, r.dual_value()) for r in R]); V = self.valores(u); mx = V.max(); z = u.sum()
            if z / max(mx, 1.0) > self.best: self.best = z / max(mx, 1.0); self.u = u / max(mx, 1.0)
            self.z = z; cota = math.ceil(self.best - 1e-6)
            if mx <= 1 + 1e-7 or cota >= math.ceil(z - 1e-6) or time.perf_counter() - t0 > seg: break
            n = 0
            for i in range(g + 1):
                o = np.argsort(-V[i])[:3]
                for j in o:
                    if V[i, j] > 1 + 1e-7: n += col([x for x in {i, int(j)} if x < g] + [g + a for a in self.chicos(int(self.hueco[i, j]))])
            if not n: break
        self.t = time.perf_counter() - t0; return cota
