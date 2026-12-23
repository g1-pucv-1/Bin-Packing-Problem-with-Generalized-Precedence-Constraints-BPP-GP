// Con una etapa final de expulsion (experimento 37), al estilo de la reduccion de rutas de Nagata y Braysy: se borra una posicion,
// sus items quedan fuera y se reinsertan de a uno en la posicion que expulsa items de menor penalizacion acumulada; entre
// inserciones se perturba con traslados e intercambios factibles. Usa la clausura transitiva de los desfases.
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

struct Haz {
    const Inst& I; int n, C; VI q, ord; VI nivel; vector<uint64_t> z; mt19937 rng; VI rel;
    Haz(const Inst& I_, int sem, const VI* cola0 = nullptr, const VI* rel0 = nullptr) : I(I_), n(I_.n), C(I_.C), rng(sem) {
        VI deg(n), o; for (int i = 0; i < n; i++) deg[i] = I.pre[i].size();
        for (int i = 0; i < n; i++) if (!deg[i]) o.push_back(i);
        for (size_t a = 0; a < o.size(); a++) for (auto& e : I.suc[o[a]]) if (!--deg[e.first]) o.push_back(e.first);
        q.assign(n, 0); if (cola0) q = *cola0; rel.assign(n, 1); if (rel0) rel = *rel0; for (int a = n - 1; a >= 0; a--) for (auto& e : I.suc[o[a]]) q[o[a]] = max(q[o[a]], q[e.first] + e.second);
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
        double p = 0; fmax = 0; for (int i = 0; i < n; i++) if (!h[i]) fmax = max(fmax, k + 1 + q[i]);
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
                            v += ru * U(rng); if (v > vm) vm = v, mej = i;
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
static bool ventana(const Inst& I, VI& pos, int& H, int a, int L, int T, int ancho, int ramas, mt19937& rng, double fin, bool azar) {
    int d = L - T, b = a + L - 1; VI id(I.n, -1), v;
    for (int i = 0; i < I.n; i++) if (pos[i] >= a && pos[i] <= b) { id[i] = v.size(); v.push_back(i); }
    Inst S; S.n = v.size(); S.C = I.C; if (!S.n) return false; S.suc.resize(S.n); S.pre.resize(S.n);
    VI cola(S.n, 0), rel(S.n, 1); long long antes = 0, desp = 0; long long suma = 0;
    for (int x = 0; x < S.n; x++) {
        int i = v[x]; S.w.push_back(I.w[i]); suma += I.w[i];
        for (auto& e : I.suc[i]) if (id[e.first] >= 0) S.suc[x].push_back({id[e.first], e.second});
            else cola[x] = max(cola[x], T - (pos[e.first] - d - e.second - a + 1));
        for (auto& e : I.pre[i]) if (id[e.first] >= 0) S.pre[x].push_back({id[e.first], e.second});
            else rel[x] = max(rel[x], pos[e.first] + e.second - a + 1);
    }
    if (suma > (long long)T * I.C) return false;
    Haz h(S, rng(), &cola, &rel); VI p; int hh = 0;
    if (!h.correr(ancho, ramas, T, T + 1, fin, p, hh)) return false;
    if (!d && !azar) { // en la meseta: concentrar el hueco
        VI u(L + 1, 0), z(L + 1, 0); for (int x = 0; x < S.n; x++) u[pos[v[x]] - a + 1] += I.w[v[x]], z[p[x]] += I.w[v[x]];
        for (int k = 1; k <= L; k++) antes += (long long)u[k] * u[k], desp += (long long)z[k] * z[k];
        if (desp < antes) return false;
    }
    for (int i = 0; i < I.n; i++) if (pos[i] > b) pos[i] -= d;
    for (int x = 0; x < S.n; x++) pos[v[x]] = a + p[x] - 1;
    H = *max_element(pos.begin(), pos.end()); return true;  // puede bajar tambien en la meseta
}
struct Expulsion {
    const Inst& I; int n, C, H = 0; vector<vector<pair<int,int>>> an, de; VI hd, tl, pos, fuera; vector<VI> bin; VI car; vector<long long> pen; mt19937& g; long long pasos = 0;
    Expulsion(const Inst& I_, mt19937& g_) : I(I_), n(I_.n), C(I_.C), an(n), de(n), hd(n, 1), tl(n, 0), pen(n, 1), g(g_) {
        VI deg(n), o; for (int i = 0; i < n; i++) deg[i] = I.pre[i].size();
        for (int i = 0; i < n; i++) if (!deg[i]) o.push_back(i);
        for (size_t a = 0; a < o.size(); a++) for (auto& e : I.suc[o[a]]) if (!--deg[e.first]) o.push_back(e.first);
        vector<VI> D(n); for (int a = n - 1; a >= 0; a--) { int i = o[a]; D[i].assign(n, -1);
            for (auto& e : I.suc[i]) { D[i][e.first] = max(D[i][e.first], e.second); for (int k = 0; k < n; k++) if (D[e.first][k] >= 0) D[i][k] = max(D[i][k], D[e.first][k] + e.second); }
            for (int k = 0; k < n; k++) if (D[i][k] >= 0) de[i].push_back({k, D[i][k]}), an[k].push_back({i, D[i][k]}), tl[i] = max(tl[i], D[i][k]), hd[k] = max(hd[k], D[i][k] + 1); }
    }
    void quitar(int i) { int p = pos[i]; auto& b = bin[p]; b.erase(find(b.begin(), b.end(), i)); car[p] -= I.w[i]; pos[i] = 0; }
    void poner(int i, int p) { pos[i] = p; bin[p].push_back(i); car[p] += I.w[i]; }
    void expulsar(int i) { quitar(i); fuera.push_back(i); }
    void rango(int i, int& a, int& b, int sin = -1) { a = hd[i]; b = H - tl[i];
        for (auto& e : an[i]) if (pos[e.first] && e.first != sin) a = max(a, pos[e.first] + e.second);
        for (auto& e : de[i]) if (pos[e.first] && e.first != sin) b = min(b, pos[e.first] - e.second); }
    void mover() {
        int i = g() % n, p = pos[i]; if (!p) return; int a, b; rango(i, a, b); if (a >= b) return;
        int x = a + g() % (b - a + 1); if (x == p) return;
        if (car[x] + I.w[i] <= C) { quitar(i); poner(i, x); return; }
        int m = bin[x].size(), s = g() % m; for (int y = 0; y < m; y++) { int j = bin[x][(s + y) % m];
            if (car[x] - I.w[j] + I.w[i] > C || car[p] - I.w[i] + I.w[j] > C) continue;
            int c, d; rango(j, c, d, i); if (p < c || p > d) continue;
            int e, f; rango(i, e, f, j); if (x < e || x > f) continue;
            bool rel = false; for (auto& z : an[i]) if (z.first == j) rel = true; for (auto& z : de[i]) if (z.first == j) rel = true; if (rel) continue;
            quitar(i); quitar(j); poner(i, x); poner(j, p); return; }
    }
    // intenta pasar de H0 a H0 - 1; pos0 en base 1
    bool reducir(VI& pos0, int H0, int pert, double fin) {
        H = H0 - 1; pos = pos0; bin.assign(H + 2, {}); car.assign(H + 2, 0); fuera.clear(); for (int i = 0; i < n; i++) if (tl[i] + hd[i] > H) return false;
        VI peso(H0 + 1, 0); for (int i = 0; i < n; i++) peso[pos0[i]] += I.w[i];
        int k = 1; for (int t = 0; t < 8; t++) { int c = 1 + g() % H0; if (!t || peso[c] < peso[k]) k = c; }
        VI orden(n); iota(orden.begin(), orden.end(), 0); shuffle(orden.begin(), orden.end(), g); fill(pos.begin(), pos.end(), 0);
        for (int i : orden) { int p = pos0[i]; if (p == k) { fuera.push_back(i); continue; } if (p > k) p--; int a, b; rango(i, a, b); if (p < a || p > b) fuera.push_back(i); else poner(i, p); }
        shuffle(fuera.begin(), fuera.end(), g); vector<long long> cos(H + 3);
        while (!fuera.empty()) {
            if (!(++pasos & 63) && ahora() > fin) return false;
            int v = fuera.back(); fuera.pop_back(); pen[v]++;
            fill(cos.begin(), cos.end(), 0);   // costo por precedencia de poner v en p
            for (auto& e : an[v]) if (int q = pos[e.first]) { cos[1] += pen[e.first]; if (q + e.second <= H) cos[q + e.second] -= pen[e.first]; }  // estorba si p < q + t
            for (auto& e : de[v]) if (int q = pos[e.first]) cos[max(1, q - e.second + 1)] += pen[e.first];                                 // estorba si p > q - t
            long long ac = 0, mej = -1; int mp = 0, ms = 0, emp = 0;
            for (int p = 1; p <= H - tl[v]; p++) { ac += cos[p]; if (p < hd[v] || (mej >= 0 && ac > mej)) continue;
                int falta = car[p] + I.w[v] - C, s = 0; long long c = ac;
                if (falta > 0) { auto& b = bin[p]; int m = b.size(); if (m > 6) continue; long long bc = -1; for (int z = 1; z < 1 << m; z++) { long long t = 0; int w = 0; for (int y = 0; y < m; y++) if (z >> y & 1) t += pen[b[y]], w += I.w[b[y]]; if (w >= falta && (bc < 0 || t < bc)) bc = t, s = z; } c += bc; }
                if (mej < 0 || c < mej) mej = c, mp = p, ms = s, emp = 1; else if (c == mej && g() % ++emp == 0) mp = p, ms = s; }
            if (!mp) return false;
            VI x; for (size_t y = 0; y < bin[mp].size(); y++) if (ms >> y & 1) x.push_back(bin[mp][y]);
            for (auto& e : an[v]) if (pos[e.first] && pos[e.first] + e.second > mp) x.push_back(e.first);
            for (auto& e : de[v]) if (pos[e.first] && pos[e.first] - e.second < mp) x.push_back(e.first);
            shuffle(x.begin(), x.end(), g); for (int i : x) if (pos[i]) expulsar(i);
            poner(v, mp); for (int t = 0; t < pert; t++) mover();
        }
        pos0 = pos; return true;
    }
};
int main() {
    Inst I; int m; if (scanf("%d %d %d", &I.n, &I.C, &m) != 3) return 1;
    I.w.resize(I.n); for (auto& x : I.w) if (scanf("%d", &x) != 1) return 1;
    I.suc.resize(I.n); I.pre.resize(I.n);
    vector<array<int,3>> A(m);
    for (auto& a : A) { if (scanf("%d %d %d", &a[0], &a[1], &a[2]) != 3) return 1; }
    int LB, sem, w0, Lmax, anv, azar; double seg, segh; if (scanf("%d %lf %d %d %lf %d %d %d", &LB, &seg, &sem, &w0, &segh, &Lmax, &anv, &azar) != 8) return 1;
    double segv; int pert, z1, z2; if (scanf("%lf %d %d %d", &segv, &pert, &z1, &z2) != 4) return 1; for (int i = 0; i < I.n; i++) { double x; if (scanf("%lf", &x) != 1) return 1; }
    double t0 = ahora(), fin = t0 + seg, finh = t0 + segh, tm = 0; VI mejor; int H = 2 * I.n + 5, wm = 0, vuelta = 0;
    Inst R = I;
    for (auto& a : A) { I.suc[a[0]].push_back({a[1], a[2]}); I.pre[a[1]].push_back({a[0], a[2]}); R.suc[a[1]].push_back({a[0], a[2]}); R.pre[a[0]].push_back({a[1], a[2]}); }
    Haz F(I, sem), B(R, sem + 1);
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
    while (ahora() < t0 + segv && H > LB && !mejor.empty()) {
        for (int& x : mejor) x = H + 1 - x;  // alterna el sentido
        prob++; const Inst& J = prob & 1 ? R : I;
        int L = min(H, tmax + 1 + (int)(g() % max(1, Lmax - tmax))), a = 1 + g() % (H - L + 1);
        if (ventana(J, mejor, H, a, L, L - 1, anv, 6, g, min(fin, t0 + segv), azar)) comp++;
        else mes += ventana(J, mejor, H, a, L, L, max(1, anv / 4), 6, g, fin, azar);
        if (H < Hm) Hm = H, tm = ahora() - t0;
    }
    if (prob & 1) for (int& x : mejor) x = H + 1 - x;
    int Hv = H; long long pasos = 0; if (H > LB && ahora() < fin) { Expulsion E(I, g); while (H > LB && ahora() < fin) { VI p = mejor; if (E.reducir(p, H, pert, fin)) { mejor = p; H = *max_element(p.begin(), p.end()); tm = ahora() - t0; } } pasos = E.pasos; }
    printf("%d %.2f %d %.2f %d %d %d %d %lld %d\n", H, tm, wm, ahora() - t0, H0, prob, comp, mes, pasos, Hv);
    for (int x : mejor) printf("%d ", x);
    puts("");
}
