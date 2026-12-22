// Busqueda en haz para el BPP-GP con items grandes (~2 por posicion).
// Construye posicion por posicion. Cada estado se evalua con la cota por emparejamiento de lo
// que queda, sin conflictos (grafo de umbral, exacto con dos punteros), por niveles de cola:
//   f_c = k + M0({i sin ubicar: q_i >= c}) + c
// Entrada (stdin): n C m / pesos / arcos i j t (base 0) / LB segundos semilla ancho_inicial
// Salida: H, segundos, ancho alcanzado y las posiciones (base 1).
#include <algorithm>
#include <array>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <memory>
#include <numeric>
#include <random>
#include <unordered_set>
#include <vector>
using namespace std;
typedef vector<int> VI;
struct Inst { int n, C; VI w; vector<vector<pair<int,int>>> suc, pre; };
struct Est {
    vector<uint8_t> hecho; VI falta, temp, listos; int quedan; uint64_t hash;
    shared_ptr<struct Nodo> nodo;
};
struct Nodo { shared_ptr<Nodo> padre; VI items; int k; };
struct Carga { int padre; VI items; double f; int fmax; uint64_t hash; };
static double ahora() { return chrono::duration<double>(chrono::steady_clock::now().time_since_epoch()).count(); }

struct Haz {
    const Inst& I; int n, C; VI q, ord; VI nivel; vector<uint64_t> z; mt19937 rng;
    Haz(const Inst& I_, int sem) : I(I_), n(I_.n), C(I_.C), rng(sem) {
        VI deg(n), o; for (int i = 0; i < n; i++) deg[i] = I.pre[i].size();
        for (int i = 0; i < n; i++) if (!deg[i]) o.push_back(i);
        for (size_t a = 0; a < o.size(); a++) for (auto& e : I.suc[o[a]]) if (!--deg[e.first]) o.push_back(e.first);
        q.assign(n, 0); for (int a = n - 1; a >= 0; a--) for (auto& e : I.suc[o[a]]) q[o[a]] = max(q[o[a]], q[e.first] + e.second);
        ord.resize(n); iota(ord.begin(), ord.end(), 0); sort(ord.begin(), ord.end(), [&](int a, int b) { return I.w[a] < I.w[b]; });
        VI v = q; sort(v.begin(), v.end()); v.erase(unique(v.begin(), v.end()), v.end());
        int K = min<int>(12, v.size()); for (int a = 0; a < K; a++) nivel.push_back(v[K == 1 ? 0 : (size_t)a * (v.size() - 1) / (K - 1)]);
        nivel.erase(unique(nivel.begin(), nivel.end()), nivel.end());
        z.resize(n); mt19937_64 g(12345); for (auto& x : z) x = g();
    }
    VI buf;
    int M0(const vector<uint8_t>& h, int c) {
        buf.clear(); long long s = 0; int g = 0;
        for (int i : ord) if (!h[i] && q[i] >= c) { s += I.w[i]; if (3 * I.w[i] > C) buf.push_back(I.w[i]); }
        int l = 0, r = (int)buf.size() - 1;
        while (l <= r) { g++; if (l < r && buf[l] + buf[r] <= C) l++; r--; }
        return max<long long>(g, (s + C - 1) / C);
    }
    // evalua el estado tras cerrar la posicion k
    double evaluar(const vector<uint8_t>& h, int k, int meta, int& fmax) {
        double p = 0; fmax = 0;
        for (int c : nivel) { int m = M0(h, c); if (!m) continue; int f = k + m + c; fmax = max(fmax, f); p += exp(0.7 * (f - meta)); }
        return p;
    }
    void abrir(Est& s, int i, int k) {
        s.hecho[i] = 1; s.quedan--; s.hash ^= z[i];
        s.listos.erase(find(s.listos.begin(), s.listos.end(), i));
        for (auto& e : I.suc[i]) { s.temp[e.first] = max(s.temp[e.first], k + e.second); if (!--s.falta[e.first]) s.listos.push_back(e.first); }
    }
    bool correr(int ancho, int ramas, int meta, int cota, double fin, VI& pos, int& H) {
        Est s0; s0.hecho.assign(n, 0); s0.falta.resize(n); s0.temp.assign(n, 1); s0.quedan = n; s0.hash = 0;
        for (int i = 0; i < n; i++) if (!(s0.falta[i] = I.pre[i].size())) s0.listos.push_back(i);
        vector<Est> cur{s0};
        uniform_real_distribution<double> U(0, 1); int qmax = *max_element(q.begin(), q.end()) + 1;
        for (int k = 1; k < cota; k++) {
            vector<Carga> cs; unordered_set<uint64_t> visto;
            for (int e = 0; e < (int)cur.size(); e++) {
                if (ahora() > fin) return false;
                for (int r = 0; r < ramas; r++) {
                    Est t = cur[e]; VI den; int resto = C;
                    double a = U(rng) * 2, b = U(rng), ru = r ? 0.25 : 0;
                    while (true) {
                        int mej = -1; double vm = -1e9;
                        for (int i : t.listos) if (t.temp[i] <= k && I.w[i] <= resto) {
                            double v = den.empty() ? a * q[i] / qmax + b * I.w[i] / C : (double)I.w[i] / C + 0.3 * a * q[i] / qmax;
                            v += ru * U(rng); if (v > vm) vm = v, mej = i;
                        }
                        if (mej < 0) break;
                        den.push_back(mej); resto -= I.w[mej]; abrir(t, mej, k);
                    }
                    if (!visto.insert(t.hash).second) continue;
                    if (!t.quedan) { // termino
                        pos.assign(n, 0); for (int i : den) pos[i] = k;
                        for (auto p = cur[e].nodo; p; p = p->padre) for (int i : p->items) pos[i] = p->k;
                        H = k; return true;
                    }
                    Carga c; c.padre = e; c.items = den; c.hash = t.hash; c.f = evaluar(t.hecho, k, meta, c.fmax);
                    if (c.fmax < cota) cs.push_back(move(c));
                }
            }
            if (cs.empty()) return false;
            int m = min<int>(ancho, cs.size());
            partial_sort(cs.begin(), cs.begin() + m, cs.end(), [](const Carga& x, const Carga& y) { return x.f < y.f; });
            vector<Est> nx;
            for (int a = 0; a < m; a++) {
                Est t = cur[cs[a].padre]; for (int i : cs[a].items) abrir(t, i, k);
                t.nodo = make_shared<Nodo>(Nodo{cur[cs[a].padre].nodo, cs[a].items, k}); nx.push_back(move(t));
            }
            cur.swap(nx);
        }
        return false;
    }
};
int main() {
    Inst I; int m; if (scanf("%d %d %d", &I.n, &I.C, &m) != 3) return 1;
    I.w.resize(I.n); for (auto& x : I.w) if (scanf("%d", &x) != 1) return 1;
    I.suc.resize(I.n); I.pre.resize(I.n);
    vector<array<int,3>> A(m);
    for (auto& a : A) { if (scanf("%d %d %d", &a[0], &a[1], &a[2]) != 3) return 1; }
    int LB, sem, w0; double seg; if (scanf("%d %lf %d %d", &LB, &seg, &sem, &w0) != 4) return 1;
    double t0 = ahora(), fin = t0 + seg, tm = 0; VI mejor; int H = 2 * I.n + 5, wm = 0, vuelta = 0;
    Inst R = I;
    for (auto& a : A) { I.suc[a[0]].push_back({a[1], a[2]}); I.pre[a[1]].push_back({a[0], a[2]}); R.suc[a[1]].push_back({a[0], a[2]}); R.pre[a[0]].push_back({a[1], a[2]}); }
    Haz F(I, sem), B(R, sem + 1);
    for (int w = w0; ahora() < fin && H > LB; vuelta++) {
        VI p; int h = 0; bool rev = vuelta & 1;
        if ((rev ? B : F).correr(w, 8, LB, H, fin, p, h) && h < H) {
            if (rev) for (int& x : p) x = h + 1 - x;
            H = h; mejor = p; wm = rev ? -w : w; tm = ahora() - t0;
        }
        if (rev) w *= 2;
    }
    printf("%d %.2f %d %.2f\n", H, tm, wm, ahora() - t0);
    for (int x : mejor) printf("%d ", x);
    puts("");
}
