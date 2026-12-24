// BM-ILS de Kramer, Dell'Amico e Iori (2017, IJPR 55(21), 6288-6304), reimplementada desde el articulo.
// Sigue los algoritmos 1 a 3: solucion inicial, busqueda local por lotes (Relocate, Swap(2,1), Push) con aptitud suma L_i^2,
// y perturbacion DestroyShrinkRepair con rho en [1, max(8, n/15)]. Acepta siempre la solucion perturbada, como en el algoritmo 1.
// Diferencias con el articulo (LEEME.md): sin SSPC (alla solo con n <= 100), sin el arranque MILP (1)-(7), y el subset sum con
// parejas (11) se resuelve con una enumeracion acotada en vez de CPLEX. La LB de parada se recibe de fuera.
// Entrada: n C m / pesos / arcos i j t (base 0) / LB segundos semilla [H y posiciones base 1 de una solucion inicial]
// Salida: H, segundos del ultimo cambio, segundos totales, H inicial, iteraciones ILS, iteraciones de busqueda local / posiciones / historia t:H
#include <algorithm>
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <numeric>
#include <random>
#include <vector>
using namespace std;
typedef vector<int> VI; typedef long long ll;
static double ahora() { return chrono::duration<double>(chrono::steady_clock::now().time_since_epoch()).count(); }
struct Mov { ll g; int a, b, c, h, i, x; uint8_t tipo; };   // 0 relocate a:h->i; 1 swap a,b:h->i c:i->h; 2 push a:h->i c:i->x
int n, C, m, LB; VI w; vector<vector<pair<int,int>>> suc, pre; vector<int8_t> T; vector<int16_t> D; VI topo; double t0, lim; mt19937 rng;
inline int8_t arco(int a, int b) { return T[(size_t)a * n + b]; }
inline int d(int a, int b) { return D[(size_t)a * n + b]; }
bool tiempo() { return ahora() - t0 >= lim; }

struct Sol {
    VI b, L; vector<VI> it; int H = 0;     // posiciones 1..H
    void armar() { H = *max_element(b.begin(), b.end()); L.assign(H + 2, 0); it.assign(H + 2, {}); for (int i = 0; i < n; i++) if (b[i]) { L[b[i]] += w[i]; it[b[i]].push_back(i); } }
    void sacar(int i) { auto& v = it[b[i]]; v.erase(find(v.begin(), v.end(), i)); L[b[i]] -= w[i]; b[i] = 0; }
    void poner(int i, int p) { b[i] = p; L[p] += w[i]; it[p].push_back(i); }
};
// ventana con arcos directos (solucion completa); ig = item que se ignora
void ventana(const Sol& s, int j, int& e, int& l, int ig = -1) { e = 1; l = s.H; for (auto& p : pre[j]) if (p.first != ig) e = max(e, s.b[p.first] + p.second); for (auto& p : suc[j]) if (p.first != ig) l = min(l, s.b[p.first] - p.second); }

void preproceso() {     // clausura con desfases reforzados: t_jk >= ceil(peso de los items en caminos j..k / C) - 1
    D.assign((size_t)n * n, -1);
    for (int a = n - 1; a >= 0; a--) { int i = topo[a]; for (auto& e : suc[i]) { int j = e.first, t = e.second; D[(size_t)i * n + j] = max<int>(d(i, j), t); for (int k = 0; k < n; k++) if (d(j, k) >= 0) D[(size_t)i * n + k] = max<int>(d(i, k), t + d(j, k)); } }
    for (int vuelta = 0; vuelta < 5; vuelta++) {
        bool cambio = false; VI r;
        for (int a = n - 1; a >= 0; a--) {      // de atras hacia adelante: d(j, k) ya reforzado para los intermedios j
            int i = topo[a]; r.clear(); for (int b = a + 1; b < n; b++) if (d(i, topo[b]) >= 0) r.push_back(topo[b]);
            for (int k : r) { int v = d(i, k); ll s = w[i] + w[k]; for (int j : r) if (j != k && d(j, k) >= 0) { s += w[j]; v = max(v, d(i, j) + d(j, k)); } v = max<int>(v, (s + C - 1) / C - 1); if (v > d(i, k)) { D[(size_t)i * n + k] = v; cambio = true; } }
        }
        if (!cambio) break;
    }
}

Sol primer_ajuste() {
    Sol s; s.b.assign(n, 0); s.H = 0; s.L.assign(2, 0); s.it.assign(2, {});
    for (int j : topo) { int e = 1; for (auto& p : pre[j]) e = max(e, s.b[p.first] + p.second); while (e <= s.H && s.L[e] + w[j] > C) e++; while (s.H < e) { s.H++; s.L.push_back(0); s.it.push_back({}); } s.poner(j, e); }
    s.armar(); return s;
}
// segundo voraz: llena cada posicion al maximo con items disponibles (subset sum con parejas), enumeracion con tope de nodos
struct Lleno { const VI& N; const vector<VI>& req; VI sel, mejor; vector<char> en; int best = -1; ll nod = 0; VI resto;
    void rec(int a, int c) {
        if (c > best) { best = c; mejor = sel; }
        if (a == (int)N.size() || best == C || ++nod > 200000 || c + resto[a] <= best) return;
        bool ok = c + w[N[a]] <= C; for (int r : req[a]) ok &= en[r];
        if (ok) { en[a] = 1; sel.push_back(a); rec(a + 1, c + w[N[a]]); sel.pop_back(); en[a] = 0; }
        rec(a + 1, c);
    } };
bool voraz_llenado(Sol& s) {
    s.b.assign(n, 0); int falta = n;
    for (int i = 1; falta; i++) {
        if (i > 4 * n || tiempo()) return false;
        VI N, idx(n, -1); vector<VI> req;
        for (int j : topo) if (!s.b[j]) {       // disponible: predecesores ubicados con su desfase, o en N con desfase 0
            bool ok = true; VI r; for (auto& p : pre[j]) { if (s.b[p.first]) ok &= s.b[p.first] + p.second <= i; else if (p.second == 0 && idx[p.first] >= 0) r.push_back(idx[p.first]); else ok = false; }
            if (ok) { idx[j] = N.size(); N.push_back(j); req.push_back(r); } }
        if (N.empty()) continue;
        Lleno z{N, req, {}, {}, vector<char>(N.size(), 0)}; z.resto.assign(N.size() + 1, 0); for (int a = (int)N.size() - 1; a >= 0; a--) z.resto[a] = z.resto[a + 1] + w[N[a]];
        z.rec(0, 0); for (int a : z.mejor) { s.b[N[a]] = i; falta--; }
    }
    s.armar(); return true;
}

// quitar la posicion vacia p es factible si toda pareja que la cruza conserva su desfase
bool puede_quitar(const Sol& s, int p, bool parcial, int movido = -1, int destino = 0) {
    auto P = [&](int i) { return i == movido ? destino : s.b[i]; };
    if (!parcial) { for (int i = 0; i < n; i++) { int bi = P(i); if (bi < p) for (auto& e : suc[i]) { int bj = P(e.first); if (bj > p && bj - 1 - bi < e.second) return false; } } return true; }
    for (int i = 0; i < n; i++) if (s.b[i] && s.b[i] < p) for (int j = 0; j < n; j++) if (s.b[j] > p && d(i, j) >= 0 && s.b[j] - 1 - s.b[i] < d(i, j)) return false;
    return true;
}
bool encoger(Sol& s, bool parcial) {
    bool c = false;
    for (int p = s.H; p >= 1; p--) if (s.it[p].empty() && (p == s.H || puede_quitar(s, p, parcial))) { for (int i = 0; i < n; i++) if (s.b[i] > p) s.b[i]--; s.L.erase(s.L.begin() + p); s.it.erase(s.it.begin() + p); s.H--; c = true; }
    return c;
}

const ll MUCHO = (ll)4e17; ll itLS = 0;
ll gan(ll L, ll x) { return (L + x) * (L + x) - L * L; }
ll valor(const Sol& s, const Mov& v) {   // mejora de la aptitud; MUCHO si baja el numero de posiciones
    if (v.tipo == 0) { ll g = gan(s.L[v.h], -w[v.a]) + gan(s.L[v.i], w[v.a]); if (s.it[v.h].size() == 1 && (v.h == s.H || puede_quitar(s, v.h, false, v.a, v.i))) g += MUCHO; return g; }
    if (v.tipo == 1) { ll x = w[v.a] + w[v.b] - w[v.c]; return gan(s.L[v.h], -x) + gan(s.L[v.i], x); }
    ll g = gan(s.L[v.h], -w[v.a]) + gan(s.L[v.i], w[v.a] - w[v.c]) + gan(s.L[v.x], w[v.c]); if (v.h == s.H && s.it[v.h].size() == 1) g += MUCHO; return g;
}
bool factible(const Sol& s, const Mov& v) {
    if (s.b[v.a] != v.h) return false; int e, l;
    if (v.tipo == 0) { if (s.L[v.i] + w[v.a] > C) return false; ventana(s, v.a, e, l); return e <= v.i && v.i <= l; }
    if (s.b[v.c] != v.i) return false;
    if (v.tipo == 1) {
        if (s.b[v.b] != v.h) return false; int x = w[v.a] + w[v.b] - w[v.c]; if (s.L[v.i] + x > C || s.L[v.h] - x > C) return false;
        for (int a : {v.a, v.b}) { if (arco(a, v.c) >= 0 || arco(v.c, a) >= 0) return false; ventana(s, a, e, l, a == v.a ? v.b : v.a); if (v.i < e || v.i > l) return false; }
        ventana(s, v.c, e, l); return e <= v.h && v.h <= l;
    }
    if (s.L[v.i] + w[v.a] - w[v.c] > C || s.L[v.x] + w[v.c] > C) return false;
    ventana(s, v.a, e, l, v.c); if (v.i < e || v.i > l) return false; ventana(s, v.c, e, l, v.a); if (v.x < e || v.x > l) return false;
    if (arco(v.a, v.c) >= 0 && v.x - v.i < arco(v.a, v.c)) return false; if (arco(v.c, v.a) >= 0 && v.i - v.x < arco(v.c, v.a)) return false; return true;
}
void aplicar(Sol& s, const Mov& v) { s.sacar(v.a); if (v.tipo == 1) s.sacar(v.b); if (v.tipo) s.sacar(v.c); s.poner(v.a, v.i); if (v.tipo == 1) { s.poner(v.b, v.i); s.poner(v.c, v.h); } if (v.tipo == 2) s.poner(v.c, v.x); }

#ifdef PRUEBA
#include <set>
#include <array>
ll comparados = 0;
bool legal(const Sol& s) { VI L(s.H + 1, 0); for (int i = 0; i < n; i++) { if (s.b[i] < 1 || s.b[i] > s.H) return false; L[s.b[i]] += w[i]; for (auto& e : suc[i]) if (s.b[e.first] - s.b[i] < e.second) return false; } for (int x : L) if (x > C) return false; return true; }
void fuerza_bruta(const Sol& s, const vector<Mov>& S) {      // todos los movimientos legales que mejoran la aptitud, aplicandolos de verdad
    typedef array<int, 5> K; set<K> A, B; auto F = [&](const Sol& z) { ll f = 0; for (int p = 1; p <= z.H; p++) f += (ll)z.L[p] * z.L[p]; return f; }; ll f0 = F(s);
    for (auto& v : S) { K k{v.tipo, v.a, v.b, v.c, v.tipo == 2 ? v.x : v.i}; if (v.tipo == 1 && k[1] > k[2]) swap(k[1], k[2]); if (!A.insert(k).second) { puts("ERROR repetido"); exit(4); } if (!factible(s, v)) { puts("ERROR infactible en el lote"); exit(4); } }
    auto ver = [&](const Mov& v, K k) { Sol z = s; aplicar(z, v); bool ok = legal(z); if (ok != factible(s, v)) { puts("ERROR factible()"); exit(4); } if (!ok) return; bool vac = z.it[v.h].empty() && (v.h == z.H || (v.tipo == 0 && puede_quitar(z, v.h, false))); if (F(z) > f0 || vac) B.insert(k); };
    for (int j = 0; j < n; j++) for (int i = 1; i <= s.H; i++) if (i != s.b[j]) { ver({0, j, -1, -1, s.b[j], i, 0, 0}, {0, j, -1, -1, i});
        for (int c : s.it[i]) { for (int b : s.it[s.b[j]]) if (b > j) ver({0, j, b, c, s.b[j], i, 0, 1}, {1, j, b, c, i}); for (int x = 1; x <= s.H; x++) if (x != i && x != s.b[j]) ver({0, j, -1, c, s.b[j], i, x, 2}, {2, j, -1, c, x}); } }
    comparados += B.size(); if (A != B) { printf("ERROR vecindario %zu %zu\n", A.size(), B.size()); for (auto& k : B) if (!A.count(k)) { printf("falta %d %d %d %d %d\n", k[0], k[1], k[2], k[3], k[4]); break; } for (auto& k : A) if (!B.count(k)) { printf("sobra %d %d %d %d %d\n", k[0], k[1], k[2], k[3], k[4]); break; } exit(4); }
}
#endif
void busqueda_local(Sol& s) {
    static vector<Mov> S; VI E(n), F(n); vector<VI> dest(n);
    while (!tiempo()) {
        itLS++; S.clear(); for (int j = 0; j < n; j++) { ventana(s, j, E[j], F[j]); dest[j].clear(); for (int i = E[j]; i <= F[j]; i++) if (i != s.b[j] && s.L[i] + w[j] <= C) dest[j].push_back(i); }
        auto add = [&](Mov v) { v.g = valor(s, v); if (v.g > 0) S.push_back(v); };
        for (int j = 0; j < n; j++) for (int i : dest[j]) if (s.L[i] + w[j] > s.L[s.b[j]] || s.it[s.b[j]].size() == 1) add({0, j, -1, -1, s.b[j], i, 0, 0});
        for (int h = 1; h <= s.H; h++) { auto& B = s.it[h]; for (size_t x = 0; x < B.size(); x++) for (size_t y = x + 1; y < B.size(); y++) {
            int a = B[x], b = B[y], e = max(E[a], E[b]), l = min(F[a], F[b]), wab = w[a] + w[b];
            if (arco(a, b) >= 0 || arco(b, a) >= 0) { int e2, l2; ventana(s, a, e, l, b); ventana(s, b, e2, l2, a); e = max(e, e2); l = min(l, l2); }   // se mueven juntos: su arco no limita
            for (int i = e; i <= l; i++) if (i != h) for (int c : s.it[i]) { int q = wab - w[c]; if (s.L[i] + q > C || s.L[h] - q > C || (ll)q * (s.L[i] - s.L[h] + q) <= 0 || h < E[c] || h > F[c]) continue; if (arco(a, c) >= 0 || arco(c, a) >= 0 || arco(b, c) >= 0 || arco(c, b) >= 0) continue; add({0, a, b, c, h, i, 0, 1}); } } }
        for (int j = 0; j < n; j++) { int h = s.b[j];
            for (int i = E[j]; i <= F[j]; i++) if (i != h) for (int k : s.it[i]) if (s.L[i] - w[k] + w[j] <= C && !dest[k].empty() && arco(j, k) < 0 && arco(k, j) < 0) for (int x : dest[k]) if (x != h) add({0, j, -1, k, h, i, x, 2});
            for (int dir = 0; dir < 2; dir++) for (auto& p : dir ? suc[j] : pre[j]) { int k = p.first, i = s.b[k], e, l; if (i == h || s.L[i] - w[k] + w[j] > C) continue; ventana(s, k, e, l, j); for (int x = e; x <= l; x++) if (x != h && x != i) { Mov v{0, j, -1, k, h, i, x, 2}; if (factible(s, v)) add(v); } } }
#ifdef PRUEBA
        fuerza_bruta(s, S);
#endif
        if (S.empty()) return;
        sort(S.begin(), S.end(), [](const Mov& a, const Mov& b) { return a.g > b.g; }); bool mejora = false, fin = false;
        for (auto& v : S) if (factible(s, v)) { ll g = valor(s, v); if (g <= 0) continue; aplicar(s, v); mejora = true; if (g >= MUCHO / 2) { encoger(s, false); fin = true; break; } }   // al bajar H cambian los indices: se vuelve a explorar
        if (!mejora && !fin) return;
    }
}

bool reparar(Sol& s, const VI& R) {     // reinserta en el orden de retiro, en la primera posicion factible; si no hay, abre una
    for (int j : R) {
        int e = 1, l = s.H; for (int i = 0; i < n; i++) if (s.b[i]) { if (d(i, j) >= 0) e = max(e, s.b[i] + d(i, j)); if (d(j, i) >= 0) l = min(l, s.b[i] - d(j, i)); }
        int p = e; while (p <= l && s.L[p] + w[j] > C) p++;
        if (p <= l) { s.poner(j, p); continue; }
        bool ok = false;
        for (p = 1; p <= max(s.H + 1, e) && !ok; p++) {     // posicion nueva p; las que estan en p o despues se corren una
            ok = true; for (int i = 0; i < n && ok; i++) if (s.b[i]) { int q = s.b[i] + (s.b[i] >= p); if (d(i, j) >= 0 && q + d(i, j) > p) ok = false; if (d(j, i) >= 0 && p + d(j, i) > q) ok = false; }
            if (ok) { if (p > s.H + 1) { while (s.H < p) { s.H++; s.L.push_back(0); s.it.push_back({}); } } else { for (int i = 0; i < n; i++) if (s.b[i] >= p) s.b[i]++; s.L.insert(s.L.begin() + p, 0); s.it.insert(s.it.begin() + p, VI()); s.H++; } s.poner(j, p); break; }
        }
        if (!ok) return false;
    }
    return true;
}
void perturbar(Sol& x, int rho) {
    int r = rho; VI o(n); iota(o.begin(), o.end(), 0);
    while (!tiempo()) {
        Sol s = x; for (int a = 0; a < r; a++) swap(o[a], o[a + rng() % (n - a)]); VI R(o.begin(), o.begin() + r); for (int j : R) s.sacar(j);
        encoger(s, true); if (reparar(s, R)) { encoger(s, false); x = s; return; }
        r = r <= 1 ? rho : r - 1;
    }
}
void validar(const Sol& s) { VI L(s.H + 1, 0); for (int i = 0; i < n; i++) { if (s.b[i] < 1 || s.b[i] > s.H) { puts("ERROR rango"); exit(3); } L[s.b[i]] += w[i]; for (auto& e : suc[i]) if (s.b[e.first] - s.b[i] < e.second) { puts("ERROR desfase"); exit(3); } } for (int x : L) if (x > C) { puts("ERROR capacidad"); exit(3); } }

int main() {
    if (scanf("%d %d %d", &n, &C, &m) != 3) return 1; w.resize(n); for (int& x : w) if (scanf("%d", &x) != 1) return 1;
    suc.resize(n); pre.resize(n); T.assign((size_t)n * n, -1); for (int a = 0; a < m; a++) { int i, j, t; if (scanf("%d %d %d", &i, &j, &t) != 3) return 1; if (t > T[(size_t)i * n + j]) T[(size_t)i * n + j] = t; }
    for (int i = 0; i < n; i++) for (int j = 0; j < n; j++) if (arco(i, j) >= 0) { suc[i].push_back({j, arco(i, j)}); pre[j].push_back({i, arco(i, j)}); }
    int sem; if (scanf("%d %lf %d", &LB, &lim, &sem) != 3) return 1; rng.seed(sem); t0 = ahora();
    VI g(n); for (int i = 0; i < n; i++) g[i] = pre[i].size(); for (int i = 0; i < n; i++) if (!g[i]) topo.push_back(i); for (size_t a = 0; a < topo.size(); a++) for (auto& e : suc[topo[a]]) if (!--g[e.first]) topo.push_back(e.first);
    Sol x = primer_ajuste(), y; int H0; if (scanf("%d", &H0) == 1) { y.b.resize(n); for (int& p : y.b) if (scanf("%d", &p) != 1) return 1; y.armar(); if (y.H < x.H) x = y; }
    preproceso(); if (x.H > LB && voraz_llenado(y) && y.H < x.H) x = y;
    encoger(x, false); validar(x); Sol best = x; int Hi = x.H; double tb = ahora() - t0; vector<pair<double, int>> hist{{tb, x.H}}; ll it = 0; int Kmax = max(8, n / 15);
    while (best.H > LB && !tiempo()) {
        busqueda_local(x); if (x.H < best.H) { validar(x); best = x; tb = ahora() - t0; hist.push_back({tb, x.H}); } if (best.H <= LB) break;
        perturbar(x, 1 + rng() % Kmax); it++;
    }
    #ifdef PRUEBA
    fprintf(stderr, "%lld", comparados);
#endif
    validar(best); printf("%d %.3f %.3f %d %lld %lld\n", best.H, tb, ahora() - t0, Hi, it, itLS); for (int p : best.b) printf("%d ", p); puts(""); for (auto& h : hist) printf("%.3f:%d ", h.first, h.second); puts("");
}
