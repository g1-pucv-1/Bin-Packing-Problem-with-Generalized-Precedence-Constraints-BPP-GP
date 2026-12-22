"""Cota inferior por emparejamiento propagado para el BPP-GP (regimen de items grandes).

M(S): posiciones que necesita un conjunto S. Es el maximo entre la cota de capacidad y
|G| - floor(nu_f), con G = items de S con peso > C/3 (a lo mas 2 por posicion) y nu_f el
emparejamiento fraccionario maximo en el grafo de compatibilidad (nu_f >= nu, cota valida).
Dos items son compatibles si no hay camino de desfase >= 1 entre ellos y caben juntos con
todos los items que un camino de desfase 0 obliga a poner en la misma posicion.

Propagacion: si todo i de S tiene cabeza h_i >= a y desfase a j >= c >= 1, entonces
  h_j >= a + M(S) + c - 1.       (cabeza = primera posicion posible - 1)
Colas: igual en el grafo invertido.
Global: LB >= a + M({i: h_i >= a, q_i >= c}) + c.
Destructiva: para un horizonte H se quitan ademas las parejas cuyas ventanas no se cruzan.
"""
import sys
import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_bipartite_matching


def topo(n, arcs):
    suc = [[] for _ in range(n)]; deg = [0] * n
    for i, j, t in arcs: suc[i].append((j, t)); deg[j] += 1
    q = [i for i in range(n) if deg[i] == 0]; o = []
    while q:
        i = q.pop(); o.append(i)
        for j, _ in suc[i]:
            deg[j] -= 1
            if deg[j] == 0: q.append(j)
    assert len(o) == n
    return o, suc


def cierre(n, arcs):
    o, suc = topo(n, arcs)
    D = np.full((n, n), -1, dtype=np.int16)
    for i in reversed(o):
        for j, t in suc[i]:
            np.maximum(D[i], np.where(D[j] >= 0, D[j] + t, -1), out=D[i])
            D[i, j] = max(D[i, j], t)
    return o, D


class Cota:
    def __init__(self, w, C, arcs, conflictos=True):
        self.n = n = len(w); self.w = np.array(w, dtype=np.int64); self.C = C
        self.orden, self.D = cierre(n, arcs)
        D = self.D
        R = (D >= 0).astype(np.float32)
        entre = np.rint((R * self.w.astype(np.float32)) @ R).astype(np.int64)
        suma = self.w[:, None] + self.w[None, :] + np.maximum(entre, entre.T)
        self.comp = suma <= C
        if conflictos: self.comp &= (D < 1) & (D.T < 1)
        np.fill_diagonal(self.comp, False)
        self.grande = 3 * self.w > C
        self.llamadas = 0

    def M(self, S, extra=None):
        if len(S) == 0: return 0
        cap = -(-int(self.w[S].sum()) // self.C)
        G = S[self.grande[S]]
        G = G[np.argsort(-self.w[G], kind='stable')]   # sin este orden, Hopcroft-Karp puede tardar minutos
        if len(G) <= cap: return cap
        A = self.comp[np.ix_(G, G)]
        if extra is not None: A = A & extra[np.ix_(G, G)]
        self.llamadas += 1
        m = maximum_bipartite_matching(csr_matrix(A), perm_type='column')
        return max(cap, len(G) - int((m >= 0).sum()) // 2)

    def _propagar(self, orden, D, simple=False):
        """D[i, j] = desfase maximo de i a j; devuelve cabezas."""
        h = np.zeros(self.n, dtype=np.int64)
        for j in orden:
            P = np.flatnonzero(D[:, j] >= 0)
            if len(P) == 0: continue
            d = D[P, j].astype(np.int64); best = int((h[P] + d).max())
            if not simple:
                for c in np.unique(d[d >= 1])[:4]:
                    Pc = P[d >= c]; hs = h[Pc]
                    v = np.unique(hs)
                    if len(v) > 10: v = np.unique(v[np.linspace(0, len(v) - 1, 10).astype(int)])
                    for a in v:
                        S = Pc[hs >= a]
                        if a + len(S) + c - 1 <= best: continue
                        best = max(best, int(a + self.M(S) + c - 1))
            h[j] = best
        return h

    def ventanas(self, simple=False):
        self.h = self._propagar(self.orden, self.D, simple)
        self.q = self._propagar(self.orden[::-1], self.D.T, simple)
        return self

    def _umbrales(self, x, k):
        v = np.unique(x)
        return v if len(v) <= k else np.unique(v[np.linspace(0, len(v) - 1, k).astype(int)])

    def global_(self, k=25, extra=None, base=0, parar=None):
        best = max(base, int((self.h + self.q).max()) + 1)
        for a in self._umbrales(self.h, k):
            for c in self._umbrales(self.q, k):
                S = np.flatnonzero((self.h >= a) & (self.q >= c))
                if len(S) == 0 or a + c + len(S) <= best: continue
                best = max(best, int(a + c + self.M(S, extra)))
                if parar is not None and best > parar: return best
        return best

    def destructiva(self, lb, k=12, tope=10**9):
        """Sube H mientras las ventanas [h+1, H-q] lo hagan infactible."""
        H = lb
        while H < tope:
            solapan = self.h[:, None] <= (H - 1 - self.q)[None, :]
            if self.global_(k, extra=solapan & solapan.T, base=0, parar=H) <= H: break
            H += 1
        return H
