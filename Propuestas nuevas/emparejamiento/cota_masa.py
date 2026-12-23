"""Cota por masa dual propagada. Con u dual factible del LP de configuraciones (toda configuracion suma <= 1), un conjunto S
necesita al menos ceil(u(S)) posiciones, para cualquier S. Se propaga por las precedencias:
  cabeza:  h_j >= a + ceil(u(S)) + c - 1,  S = ancestros de j con desfase >= c (c >= 1) y cabeza >= a
           h_j >= a + ceil(u(S + j)) - 1,  S = todos los ancestros con cabeza >= a (caso c = 0)
  colas:   igual en el grafo invertido.   global:  LB >= a + c + ceil(u({h >= a, q >= c})).
Se usa un conjunto de duales: el global, el de capacidad y los de LP resueltos en los subconjuntos que dan las mejores cotas.
"""
import math, time
import numpy as np
from cota_lp import LP
EPS = 1e-6


class Masa:
    def __init__(self, cota):
        self.c = cota; n = self.n = cota.n; D = cota.D; self.U = [cota.w / cota.C]; self.vistos = set()
        self.h = np.zeros(n, dtype=np.int64); self.q = np.zeros(n, dtype=np.int64); o = list(cota.orden)
        self.anc = [self._pre(D[:, j]) for j in range(n)]; self.des = [self._pre(D[i, :]) for i in range(n)]; self.o = o

    def _pre(self, d):
        P = np.flatnonzero(d >= 0); d = d[P].astype(np.int64); return P, d

    def lp(self, S, seg=5):
        k = S.tobytes()
        if k in self.vistos or len(S) == 0: return 0
        self.vistos.add(k); l = LP(self.c, S); v = l.resolver(seg); u = np.zeros(self.n); u[np.concatenate([l.G, l.P])] = l.u; self.U.append(u); return v

    def propagar(self):
        """Una pasada hacia adelante y otra hacia atras; devuelve si algo cambio."""
        U = np.stack(self.U); antes = self.h.sum() + self.q.sum()
        for x, rel, orden in ((self.h, self.anc, self.o), (self.q, self.des, self.o[::-1])):
            for j in orden:
                P, d = rel[j]
                if not len(P): continue
                a = x[P]; b = max(int(x[j]), int((a + d).max()))
                for c in range(0, int(min(d.max(), 3)) + 1):
                    m = d >= c; s = np.argsort(-a[m], kind="stable"); Pc, ac = P[m][s], a[m][s]; acu = np.cumsum(U[:, Pc], axis=1)
                    if c == 0: acu = acu + U[:, [j]]
                    b = max(b, int((ac + np.ceil(acu.max(axis=0) - EPS)).max()) + max(c, 0) - 1)
                x[j] = b
        return self.h.sum() + self.q.sum() > antes

    def glob(self, k=1):
        """Mejor cota global y los k mejores conjuntos (a, c)."""
        U = np.stack(self.U); L = [(int((self.h + self.q).max()) + 1, 0, 0)]
        for c in np.unique(self.q):
            m = self.q >= c; a = self.h[m]; s = np.argsort(-a, kind="stable"); v = a[s] + c + np.ceil(np.cumsum(U[:, m][:, s], axis=1).max(axis=0) - EPS)
            for t in np.argsort(-v)[:3]: L.append((int(v[t]), int(a[s][t]), int(c)))
        L.sort(reverse=True); return L[:k]

    def resolver(self, seg=20):
        t0 = time.perf_counter(); self.lp0 = self.lp(np.arange(self.n), 10)
        for _ in range(3): self.propagar()
        self.tras_prop = self.glob()[0][0]; best = max(self.lp0, self.tras_prop); quieto = 0
        while time.perf_counter() - t0 < seg and quieto < 3:
            nuevos = 0
            for v, a, c in self.glob(40):
                S = np.flatnonzero((self.h >= a) & (self.q >= c)); r = self.lp(S, 3) if S.tobytes() not in self.vistos else 0
                if r: nuevos += 1; best = max(best, a + c + r)
                if nuevos >= 3 or time.perf_counter() - t0 > seg: break
            if not nuevos: break
            self.propagar(); g = self.glob()[0][0]; quieto = 0 if g > best else quieto + 1; best = max(best, g)
        self.t = time.perf_counter() - t0; return best
