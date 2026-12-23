// Version guiada por precios (experimento 37): u_i = precio dual del LP de configuraciones (cota_lp.py). Una posicion pierde
// 1 - suma de u; un tramo solo se puede acortar si pierde al menos 1. Parametros extra: modo (0 emparejamiento, 1 precios, 2 los dos)
// en la evaluacion del haz; filtro (no intenta acortar tramos sin perdida suficiente); empuje (barre rehaciendo tramos para
// llevar la perdida a un extremo); gamma (peso del precio al elegir items).
// Haz + reoptimizacion por ventanas contiguas. Una ventana de L >= tmax+1 posiciones se rehace
// con el mismo haz para que quepa en L-1 (comprime) o en L (se mueve por la meseta).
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

static int MODO = 0, FILTRO = 0, EMPUJE = 0; static double GAMMA = 0;
struct Haz {
    vector<double> u; VI niv; vector<double> mas;
    const Inst& I; int n, C; VI q, ord; VI nivel; vector<uint64_t> z; mt19937 rng; VI rel;
    Haz(const Inst& I_, int sem, const VI* cola0 = nullptr, const VI* rel0 = nullptr, const vector<double>* u0 = nullptr) : I(I_), n(I_.n), C(I_.C), rng(sem) {
        VI deg(n), o; for (int i = 0; i < n; i++) deg[i] = I.pre[i].size();
        for (int i = 0; i < n; i++) if (!deg[i]) o.push_back(i);
        for (size_t a = 0; a < o.size(); a++) for (auto& e : I.suc[o[a]]) if (!--deg[e.first]) o.push_back(e.first);
        q.assign(n, 0); if (cola0) q = *cola0; rel.assign(n, 1); if (rel0) rel = *rel0; for (int a = n - 1; a >= 0; a--) for (auto& e : I.suc[o[a]]) q[o[a]] = max(q[o[a]], q[e.first] + e.second);
        ord.resize(n); iota(ord.begin(), ord.end(), 0); sort(ord.begin(), ord.end(), [&](int a, int b) { return I.w[a] < I.w[b]; });
        VI v = q; sort(v.begin(), v.end()); v.erase(unique(v.begin(), v.end()), v.end());
        int K = min<int>(12, v.size()); for (int a = 0; a < K; a++) nivel.push_back(v[K == 1 ? 0 : (size_t)a * (v.size() - 1) / (K - 1)]);
        nivel.erase(unique(nivel.begin(), nivel.end()), nivel.end());
        u.assign(n, 0); if (u0) u = *u0; niv.resize(n); for (int i = 0; i < n; i++) niv[i] = int(upper_bound(nivel.begin(), nivel.end(), q[i]) - nivel.begin()) - 1;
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
        double p = 0; fmax = 0; for (int i = 0; i < n; i++) if (!h[i]) fmax = max(fmax, k + 1 + q[i]);
        if (MODO) { mas.assign(nivel.size() + 1, 0); for (int i = 0; i < n; i++) if (!h[i] && niv[i] >= 0) mas[niv[i]] += u[i];
            for (int a = (int)nivel.size() - 1; a >= 0; a--) { mas[a] += mas[a + 1]; if (mas[a] <= 1e-9) continue; double f = k + mas[a] + nivel[a]; fmax = max(fmax, (int)ceil(f - 1e-6)); p += exp(0.7 * (f - meta)); } }
        if (MODO != 1)
        for (int c : nivel) { int m = M0(h, c); if (!m) continue; int f = k + m + c; fmax = max(fmax, f); p += exp(0.7 * (f - meta)); }
        return p;
    }
    void abrir(Est& s, int i, int k) {
        s.hecho[i] = 1; s.quedan--; s.hash ^= z[i];
        s.listos.erase(find(s.listos.begin(), s.listos.end(), i));
        for (auto& e : I.suc[i]) { s.temp[e.first] = max(s.temp[e.first], k + e.second); if (!--s.falta[e.first]) s.listos.push_back(e.first); }
    }
    bool correr(int ancho, int ramas, int meta, int cota, double fin, VI& pos, int& H) {
        Est s0; s0.hecho.assign(n, 0); s0.falta.resize(n); s0.temp = rel; s0.quedan = n; s0.hash = 0;
        for (int i = 0; i < n; i++) if (!(s0.falta[i] = I.pre[i].size())) s0.listos.push_back(i);
        vector<Est> cur{s0};
        uniform_real_distribution<double> U(0, 1); int qmax = *max_element(q.begin(), q.end()) + 1;
        for (int k = 1; k < cota; k++) {
            vector<Carga> cs; unordered_set<uint64_t> visto;
            for (int e = 0; e < (int)cur.size(); e++) {
                if (ahora() > fin) return false;
                for (int r = 0; r < ramas; r++) {
                    Est t = cur[e]; VI den; int resto = C; bool muerto = false;
                    double a = U(rng) * 2, b = U(rng), ru = r ? 0.25 : 0;
                    while (true) {
                        int mej = -1; double vm = -1e9;
                        for (int i : t.listos) if (t.temp[i] <= k && I.w[i] <= resto) {
                            double v = den.empty() ? a * q[i] / qmax + b * I.w[i] / C : (double)I.w[i] / C + 0.3 * a * q[i] / qmax;
                            v += GAMMA * u[i] + ru * U(rng); if (v > vm) vm = v, mej = i;
                        }
                        if (mej < 0) break;
                        if (k + q[mej] >= cota) { muerto = true; break; }
                        den.push_back(mej); resto -= I.w[mej]; abrir(t, mej, k);
                    }
                    if (muerto || !visto.insert(t.hash).second) continue;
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
// Rehace [a, a+L-1] en T posiciones (L-1 o L). Devuelve true y actualiza pos y H.
static bool ventana(const Inst& I, const vector<double>& u, VI& pos, int& H, int a, int L, int T, int ancho, int ramas, mt19937& rng, double fin, bool azar) {
    int d = L - T, b = a + L - 1; VI id(I.n, -1), v;
    for (int i = 0; i < I.n; i++) if (pos[i] >= a && pos[i] <= b) { id[i] = v.size(); v.push_back(i); }
    Inst S; S.n = v.size(); S.C = I.C; if (!S.n) return false; S.suc.resize(S.n); S.pre.resize(S.n);
    vector<double> us(S.n); for (int x = 0; x < S.n; x++) us[x] = u[v[x]];
    VI cola(S.n, 0), rel(S.n, 1); long long antes = 0, desp = 0; long long suma = 0;
    for (int x = 0; x < S.n; x++) {
        int i = v[x]; S.w.push_back(I.w[i]); suma += I.w[i];
        for (auto& e : I.suc[i]) if (id[e.first] >= 0) S.suc[x].push_back({id[e.first], e.second});
            else cola[x] = max(cola[x], T - (pos[e.first] - d - e.second - a + 1));
        for (auto& e : I.pre[i]) if (id[e.first] >= 0) S.pre[x].push_back({id[e.first], e.second});
            else rel[x] = max(rel[x], pos[e.first] + e.second - a + 1);
    }
    if (suma > (long long)T * I.C) return false;
    Haz h(S, rng(), &cola, &rel, &us); VI p; int hh = 0;
    if (!h.correr(ancho, ramas, T, T + 1, fin, p, hh)) return false;
    if (!d && azar == 2) { // empuje: la perdida no debe volver atras
        double x0 = 0, x1 = 0; for (int x = 0; x < S.n; x++) x0 += us[x] * (pos[v[x]] - a + 1), x1 += us[x] * p[x];
        if (x1 > x0 + 1e-9) return false;
    }
    if (!d && !azar) { // en la meseta: concentrar el hueco
        VI u(L + 1, 0), z(L + 1, 0); for (int x = 0; x < S.n; x++) u[pos[v[x]] - a + 1] += I.w[v[x]], z[p[x]] += I.w[v[x]];
        for (int k = 1; k <= L; k++) antes += (long long)u[k] * u[k], desp += (long long)z[k] * z[k];
        if (desp < antes) return false;
    }
    for (int i = 0; i < I.n; i++) if (pos[i] > b) pos[i] -= d;
    for (int x = 0; x < S.n; x++) pos[v[x]] = a + p[x] - 1;
    H = *max_element(pos.begin(), pos.end()); return true;  // puede bajar tambien en la meseta
}
int main() {
    Inst I; int m; if (scanf("%d %d %d", &I.n, &I.C, &m) != 3) return 1;
    I.w.resize(I.n); for (auto& x : I.w) if (scanf("%d", &x) != 1) return 1;
    I.suc.resize(I.n); I.pre.resize(I.n);
    vector<array<int,3>> A(m);
    for (auto& a : A) { if (scanf("%d %d %d", &a[0], &a[1], &a[2]) != 3) return 1; }
    int LB, sem, w0, Lmax, anv, azar; double seg, segh; if (scanf("%d %lf %d %d %lf %d %d %d", &LB, &seg, &sem, &w0, &segh, &Lmax, &anv, &azar) != 8) return 1;
    if (scanf("%d %d %d %lf", &MODO, &FILTRO, &EMPUJE, &GAMMA) != 4) return 1; vector<double> u(I.n); for (auto& x : u) if (scanf("%lf", &x) != 1) return 1;
    double t0 = ahora(), fin = t0 + seg, finh = t0 + segh, tm = 0; VI mejor; int H = 2 * I.n + 5, wm = 0, vuelta = 0;
    Inst R = I;
    for (auto& a : A) { I.suc[a[0]].push_back({a[1], a[2]}); I.pre[a[1]].push_back({a[0], a[2]}); R.suc[a[1]].push_back({a[0], a[2]}); R.pre[a[0]].push_back({a[1], a[2]}); }
    Haz F(I, sem, nullptr, nullptr, &u), B(R, sem + 1, nullptr, nullptr, &u);
    for (int w = w0; ahora() < (mejor.empty() ? fin : finh) && H > LB; vuelta++) {
        VI p; int h = 0; bool rev = vuelta & 1;
        if ((rev ? B : F).correr(w, 8, LB, H, mejor.empty() ? fin : finh, p, h) && h < H) {
            if (rev) for (int& x : p) x = h + 1 - x;
            H = h; mejor = p; wm = rev ? -w : w; tm = ahora() - t0;
        }
        if (rev) w *= 2;
    }
    int H0 = H, Hi;  // solucion inicial opcional: horizonte y posiciones; se usa si es mejor que la del haz
    if (scanf("%d", &Hi) == 1) { VI p(I.n); for (int& x : p) if (scanf("%d", &x) != 1) return 1; if (Hi < H) H = Hi, mejor = p, wm = 0; }
    int Hm = H, prob = 0, comp = 0, mes = 0; mt19937 g(sem + 77);
    int tmax = 1; for (auto& a : A) tmax = max(tmax, a[2]);
    bool rev = false; int a = 1, barr = 0, filt = 0; const int Lmin = tmax + 1;
    auto masa = [&](int a, int L) { double m = 0; for (int i = 0; i < I.n; i++) if (mejor[i] >= a && mejor[i] < a + L) m += u[i]; return m; };
    auto voltear = [&] { for (int& x : mejor) x = H + 1 - x; rev = !rev; };
    while (ahora() < fin && H > LB && !mejor.empty()) {
        if (!EMPUJE) voltear();
        else if (a >= H) { a = 1; if (++barr % EMPUJE == 0) voltear(); }
        int L = min(H, Lmin + (int)(g() % max(1, Lmax - tmax)));
        if (EMPUJE) { L = min(H, max(L, Lmax / 3)); a = min(a, H - L + 1); } else a = 1 + g() % (H - L + 1);
        const Inst& J = rev ? R : I; prob++; bool ok = false;
        if (FILTRO && masa(a, L) > L - 1 + 1e-6) filt++;
        else if ((ok = ventana(J, u, mejor, H, a, L, L - 1, anv, 6, g, fin, 0))) comp++;
        if (!ok) mes += ventana(J, u, mejor, H, a, L, L, EMPUJE ? anv : max(1, anv / 4), 6, g, fin, EMPUJE ? 2 : azar);
        if (EMPUJE) { if (a + L - 1 >= H) a = H; else a += max(1, L / 3 + (int)(g() % max(1, L / 3))); }
        if (H < Hm) Hm = H, tm = ahora() - t0;
    }
    if (rev) for (int& x : mejor) x = H + 1 - x;
    printf("%d %.2f %d %.2f %d %d %d %d %d %d\n", H, tm, wm, ahora() - t0, H0, prob, comp, mes, filt, barr);
    for (int x : mejor) printf("%d ", x);
    puts("");
}
