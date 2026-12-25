/* n10b_mer.c : ressac sur une plage en pente (équations de Saint-Venant, volumes finis d'ordre 2, reconstruction hydrostatique, flux HLL)
   et écume en particules, portée par le courant et rassemblée en dentelle par de petites convergences de surface.
   Domaine : u périodique (NX cases), v de V0 vers la terre (NY cases), pas DX. Sortie : un fichier brut par grandeur.
   usage : mer <dossier> <images à sauter> <images à écrire> [amplitude] */
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#define NX 1200
#define NY 200
#define DX 0.20f
#define V0 -33.0f
#define G 9.81f
#define N (NX*NY)
#define ID(i, j) ((j)*NX+(i))
#define SEC 0.0015f
#define SEUIL 2.4f
#define DEBIT 110
typedef float f;
static f zb[N], h[N], hu[N], hv[N], h1[N], hu1[N], hv1[N], dh[N], dhu[N], dhv[N], w[N], u[N], v[N], sxw[N], sxh[N], sxu[N], sxv[N], syw[N], syh[N], syu[N], syv[N], Dx_[N], Dy_[N], Tx[N], Ty[N], gloss[N], conv[N];
static unsigned long long S = 88172645463325252ULL;
static inline f al(void) { S ^= S << 13; S ^= S >> 7; S ^= S << 17; return (f)((S >> 11) * (1.0 / 9007199254740992.0)); }
static f gauss(void) { return sqrtf(-2 * logf(al() + 1e-9f)) * cosf(6.2831853f * al()); }
static inline f mm(f a, f b) { return a * b <= 0 ? 0 : (fabsf(a) < fabsf(b) ? a : b); }
static inline f mx(f a, f b) { return a > b ? a : b; }
static inline f mn(f a, f b) { return a < b ? a : b; }
/* houle qui entre par le large */
#define NH 14
static f ha[NH], hk[NH], hkv[NH], hw[NH], hp[NH];
static f H0, AMP = 1;
static void houle(void) {
    f per[NH] = {5.6f, 5.2f, 6.3f, 5.0f, 5.9f, 4.6f, 6.8f, 5.4f, 3.9f, 5.1f, 4.8f, 5.7f, 4.3f, 6.1f}; int m[NH] = {0, 1, -1, 2, -2, 3, 1, -3, 4, -5, 6, -7, 8, -9}; f a[NH] = {.120f, .060f, .060f, .050f, .045f, .040f, .030f, .036f, .024f, .030f, .026f, .022f, .018f, .016f};
    for (int k = 0; k < NH; k++) { ha[k] = a[k] * AMP; hw[k] = 6.2831853f / per[k]; f kt = hw[k] / sqrtf(G * H0); hk[k] = 6.2831853f * m[k] / (NX * DX); hkv[k] = sqrtf(mx(kt * kt - hk[k] * hk[k], 1e-6f)); hp[k] = 6.2831853f * al(); }
}
static void flux(f hl, f ul, f vl, f hr, f ur, f vr, f *q) {              /* HLL + onde de contact pour la vitesse transverse */
    f cl = sqrtf(G * hl), cr = sqrtf(G * hr), sl, sr;
    if (hl < 1e-6f && hr < 1e-6f) { q[0] = q[1] = q[2] = 0; return; }
    if (hl < 1e-6f) { sl = ur - 2 * cr; sr = ur + cr; } else if (hr < 1e-6f) { sl = ul - cl; sr = ul + 2 * cl; } else { sl = mn(ul - cl, ur - cr); sr = mx(ul + cl, ur + cr); }
    f fl0 = hl * ul, fl1 = hl * ul * ul + .5f * G * hl * hl, fr0 = hr * ur, fr1 = hr * ur * ur + .5f * G * hr * hr;
    if (sl >= 0) { q[0] = fl0; q[1] = fl1; } else if (sr <= 0) { q[0] = fr0; q[1] = fr1; }
    else { f d = 1 / (sr - sl); q[0] = (sr * fl0 - sl * fr0 + sl * sr * (hr - hl)) * d; q[1] = (sr * fl1 - sl * fr1 + sl * sr * (hr * ur - hl * ul)) * d; }
    q[2] = q[0] > 0 ? q[0] * vl : q[0] * vr;
}
static void pente(void) {
    for (int k = 0; k < N; k++) { if (h[k] < SEC) { u[k] = v[k] = 0; } else { u[k] = hu[k] / h[k]; v[k] = hv[k] / h[k]; } w[k] = h[k] + zb[k]; }
    for (int j = 0; j < NY; j++) for (int i = 0; i < NX; i++) {
        int k = ID(i, j), a = ID(i ? i - 1 : NX - 1, j), b = ID(i < NX - 1 ? i + 1 : 0, j), c = j ? k - NX : k, d = j < NY - 1 ? k + NX : k;
        if (h[k] < 5 * SEC || h[a] < SEC || h[b] < SEC) sxw[k] = sxh[k] = sxu[k] = sxv[k] = 0; else { sxw[k] = mm(w[k] - w[a], w[b] - w[k]); sxh[k] = mm(h[k] - h[a], h[b] - h[k]); sxu[k] = mm(u[k] - u[a], u[b] - u[k]); sxv[k] = mm(v[k] - v[a], v[b] - v[k]); }
        if (h[k] < 5 * SEC || h[c] < SEC || h[d] < SEC) syw[k] = syh[k] = syu[k] = syv[k] = 0; else { syw[k] = mm(w[k] - w[c], w[d] - w[k]); syh[k] = mm(h[k] - h[c], h[d] - h[k]); syu[k] = mm(u[k] - u[c], u[d] - u[k]); syv[k] = mm(v[k] - v[c], v[d] - v[k]); }
    }
}
static void derive(void) {
    pente(); memset(dh, 0, sizeof dh); memset(dhu, 0, sizeof dhu); memset(dhv, 0, sizeof dhv); f r = 1 / DX, q[3];
    for (int j = 0; j < NY; j++) for (int i = 0; i < NX; i++) {
        int k = ID(i, j), b = ID(i < NX - 1 ? i + 1 : 0, j);
        if (h[k] > 0 || h[b] > 0) {
            f wl = w[k] + .5f * sxw[k], hl = mx(0, h[k] + .5f * sxh[k]), wr = w[b] - .5f * sxw[b], hr = mx(0, h[b] - .5f * sxh[b]), zs = mx(wl - hl, wr - hr), a = mx(0, wl - zs), c = mx(0, wr - zs);
            flux(a, u[k] + .5f * sxu[k], v[k] + .5f * sxv[k], c, u[b] - .5f * sxu[b], v[b] - .5f * sxv[b], q);
            dh[k] -= q[0] * r; dh[b] += q[0] * r; dhu[k] -= (q[1] + .5f * G * (hl * hl - a * a)) * r; dhu[b] += (q[1] + .5f * G * (hr * hr - c * c)) * r; dhv[k] -= q[2] * r; dhv[b] += q[2] * r;
        }
        if (j < NY - 1) {
            b = k + NX;
            if (h[k] > 0 || h[b] > 0) {
                f wl = w[k] + .5f * syw[k], hl = mx(0, h[k] + .5f * syh[k]), wr = w[b] - .5f * syw[b], hr = mx(0, h[b] - .5f * syh[b]), zs = mx(wl - hl, wr - hr), a = mx(0, wl - zs), c = mx(0, wr - zs);
                flux(a, v[k] + .5f * syv[k], u[k] + .5f * syu[k], c, v[b] - .5f * syv[b], u[b] - .5f * syu[b], q);
                dh[k] -= q[0] * r; dh[b] += q[0] * r; dhv[k] -= (q[1] + .5f * G * (hl * hl - a * a)) * r; dhv[b] += (q[1] + .5f * G * (hr * hr - c * c)) * r; dhu[k] -= q[2] * r; dhu[b] += q[2] * r;
            }
        } else dhv[k] -= .5f * G * h[k] * h[k] * r;
        if (j == 0) dhv[k] += .5f * G * h[k] * h[k] * r;
        /* pente du fond à l'intérieur de la case (ordre 2) */
        dhu[k] -= G * h[k] * (sxw[k] - sxh[k]) * r; dhv[k] -= G * h[k] * (syw[k] - syh[k]) * r;
    }
}
static double T = 0;
static void pas(f dt) {
    memcpy(h1, h, sizeof h); memcpy(hu1, hu, sizeof h); memcpy(hv1, hv, sizeof h);
    for (int e = 0; e < 2; e++) {
        derive();
        for (int k = 0; k < N; k++) {
            f a = h[k] + dt * dh[k], b = hu[k] + dt * dhu[k], c = hv[k] + dt * dhv[k];
            if (e) { a = .5f * (h1[k] + a); b = .5f * (hu1[k] + b); c = .5f * (hv1[k] + c); }
            if (a < SEC * .2f) { a = mx(a, 0); b = c = 0; } h[k] = a; hu[k] = b; hv[k] = c;
        }
    }
    T += dt;
    for (int j = 0; j < NY; j++) for (int i = 0; i < NX; i++) {
        int k = ID(i, j); if (h[k] < SEC) { hu[k] = hv[k] = 0; h[k] = mx(0, h[k] - dt * .0012f); continue; }
        f uu = hu[k] / h[k], vv = hv[k] / h[k], s = sqrtf(uu * uu + vv * vv), fr = 1 / (1 + dt * (.007f * s / h[k] + (h[k] < .03f ? 1.2f : 0))); if (s > 6) fr *= 6 / s; hu[k] *= fr; hv[k] *= fr;
        if (zb[k] > .02f && h[k] < .03f) { f p = mn(h[k], dt * .0022f); hu[k] *= 1 - p / h[k]; hv[k] *= 1 - p / h[k]; h[k] -= p; }        /* le sable boit */
    }
    for (int j = 0; j < 40; j++) { f vv = V0 + (j + .5f) * DX, r = 1 - j / 40.f; r = 1 - powf(1 - r * r * .30f, dt * 60);
        for (int i = 0; i < NX; i++) { int k = ID(i, j); f e = 0, qu = 0, qv = 0, x = (i + .5f) * DX; for (int m = 0; m < NH; m++) { f c = ha[m] * cosf(hk[m] * x + hkv[m] * (vv - V0) - hw[m] * (f)T + hp[m]), kt = sqrtf(hk[m] * hk[m] + hkv[m] * hkv[m]); e += c; qu += c * hk[m] / kt; qv += c * hkv[m] / kt; }
            f hh = e - zb[k], c0 = sqrtf(G * H0); h[k] += r * (hh - h[k]); hu[k] += r * (qu * c0 - hu[k]); hv[k] += r * (qv * c0 - hv[k]); } }
}
/* ---------- écume */
#define NM 2600000
static f px[NM], py[NM], pl[NM], pm[NM]; static int np_ = 0;
#define NT 512
static f gx1[NT * NT], gy1[NT * NT];
static void bruit(void) {                                                   /* potentiel périodique : somme d'ondes planes ; on garde son gradient */
    static f p[NT * NT]; memset(p, 0, sizeof p); int nk = 0; f var = 0;
    for (int m = 0; m < 260; m++) { int a = (int)floorf(gauss() * 9), b = (int)floorf(gauss() * 9); f k = sqrtf((f)(a * a + b * b)); if (k < 5 || k > 26) continue; f ph = 6.2831853f * al(), am = powf(k, -1.15f); nk++; var += .5f * am * am;
        for (int j = 0; j < NT; j++) { f s0 = 6.2831853f * b * j / NT + ph; for (int i = 0; i < NT; i++) p[j * NT + i] += am * cosf(6.2831853f * a * i / NT + s0); } }
    f s = 1 / sqrtf(var); double e = 0; for (int j = 0; j < NT; j++) for (int i = 0; i < NT; i++) { int k = j * NT + i; gx1[k] = s * (p[j * NT + (i + 1) % NT] - p[j * NT + (i + NT - 1) % NT]); gy1[k] = s * (p[((j + 1) % NT) * NT + i] - p[((j + NT - 1) % NT) * NT + i]); e += gx1[k] * gx1[k] + gy1[k] * gy1[k]; }
    s = 1 / sqrt(e / (NT * NT)); for (int k = 0; k < NT * NT; k++) gx1[k] *= s, gy1[k] *= s;
}
static inline void lireT(f x, f y, f L, f *a, f *b) { x = x / L * NT; y = y / L * NT; int i = (int)floorf(x), j = (int)floorf(y); f s = x - i, t = y - j; i &= NT - 1; j &= NT - 1; int i2 = (i + 1) & (NT - 1), j2 = (j + 1) & (NT - 1); f A = (1 - s) * (1 - t), B = s * (1 - t), C = (1 - s) * t, D = s * t;
    *a = A * gx1[j * NT + i] + B * gx1[j * NT + i2] + C * gx1[j2 * NT + i] + D * gx1[j2 * NT + i2]; *b = A * gy1[j * NT + i] + B * gy1[j * NT + i2] + C * gy1[j2 * NT + i] + D * gy1[j2 * NT + i2]; }
static inline f bil(const f *A, f x, f y) { x = x / DX - .5f; y = (y - V0) / DX - .5f; y = mn(mx(y, 0), NY - 1.001f); int i = (int)floorf(x), j = (int)y; f s = x - i, t = y - j; i = ((i % NX) + NX) % NX; int i2 = i < NX - 1 ? i + 1 : 0; return (A[j * NX + i] * (1 - s) + A[j * NX + i2] * s) * (1 - t) + (A[(j + 1) * NX + i] * (1 - s) + A[(j + 1) * NX + i2] * s) * t; }
#define EW 3000
#define EH 350
#define EP 0.08f
#define EV0 -22.0f
static f ec[EW * EH]; static unsigned char o8[EW * EH];
static void ecume(f dt) {
    /* repère qui suit l'eau : la dentelle voyage avec elle */
    for (int j = 0; j < NY; j++) for (int i = 0; i < NX; i++) { int k = ID(i, j); f x = (i + .5f) * DX - u[k] * dt, y = V0 + (j + .5f) * DX - v[k] * dt, r = expf(-dt / 14); Tx[k] = (bil(Dx_, x, y) + u[k] * dt) * r; Ty[k] = (bil(Dy_, x, y) + v[k] * dt) * r; }
    memcpy(Dx_, Tx, sizeof Tx); memcpy(Dy_, Ty, sizeof Ty);
    for (int j = 1; j < NY - 1; j++) for (int i = 0; i < NX; i++) { int k = ID(i, j), a = ID(i ? i - 1 : NX - 1, j), b = ID(i < NX - 1 ? i + 1 : 0, j); f c = h[k] > .02f && j > 44 ? -(u[b] - u[a] + v[k + NX] - v[k - NX]) / (2 * DX) : 0; conv[k] = c;
        f q = c - SEUIL; if (q > 0 && zb[k] < .75f) { q = mn(q, 4) * mn(1, h[k] / .06f); f n = q * dt * DEBIT; int m = (int)n + (al() < n - (int)n); while (m-- > 0 && np_ < NM) { px[np_] = (i + al()) * DX; py[np_] = V0 + (j + al()) * DX; pl[np_] = 0; pm[np_] = 2.2f + 5.5f * al() * al() * (1.2f + q); np_++; } } }
    int n = 0; f s = sqrtf(dt) * .043f;
    for (int i = 0; i < np_; i++) {
        f x = px[i], y = py[i], hh = bil(h, x, y), uu = bil(u, x, y), vv = bil(v, x, y); pl[i] += dt * (hh < .004f ? 4.0f : 1); if (pl[i] > pm[i] || y < V0 + 2 || y > V0 + NY * DX - .5f) continue;
        f X = x - bil(Dx_, x, y), Y = y - bil(Dy_, x, y), a, b, c, d, t = (f)T, am = mn(1, hh / .02f) * mn(1, pl[i] / .5f); lireT(X + .05f * t, Y - .03f * t, 19.0f, &a, &b); lireT(X * .8f + Y * .6f - .04f * t, Y * .8f - X * .6f + 3.1f, 8.6f, &c, &d);
        f wx = .105f * a + .105f * (c * .8f - d * .6f), wy = .105f * b + .105f * (d * .8f + c * .6f);
        x += dt * (1.12f * uu + am * wx) + am * s * gauss(); y += dt * (1.12f * vv + am * wy) + am * s * gauss(); if (x < 0) x += NX * DX; if (x >= NX * DX) x -= NX * DX;
        px[n] = x; py[n] = y; pl[n] = pl[i]; pm[n] = pm[i]; n++;
    }
    np_ = n;
    for (int k = 0; k < N; k++) gloss[k] = h[k] > .0016f ? 1 : gloss[k] * expf(-dt / 1.7f);
}
static void ecrire(FILE *fe, FILE *fh, FILE *fg, FILE *fu) {
    memset(ec, 0, sizeof ec);
    for (int i = 0; i < np_; i++) { f a = 1 - pl[i] / pm[i]; a = mn(1, a * 2.2f); f x = px[i] / EP - .5f, y = (py[i] - EV0) / EP - .5f; int p = (int)floorf(x), q = (int)floorf(y); f s = x - p, t = y - q; if (q < 0 || q >= EH - 1) continue; p = ((p % EW) + EW) % EW; int p2 = (p + 1) % EW; ec[q * EW + p] += a * (1 - s) * (1 - t); ec[q * EW + p2] += a * s * (1 - t); ec[(q + 1) * EW + p] += a * (1 - s) * t; ec[(q + 1) * EW + p2] += a * s * t; }
    for (int k = 0; k < EW * EH; k++) o8[k] = (unsigned char)(255 * (1 - expf(-ec[k] * .27f)) + .5f);
    fwrite(o8, 1, EW * EH, fe); fwrite(w, 4, N, fh); static unsigned char g8[N]; for (int k = 0; k < N; k++) g8[k] = (unsigned char)(255 * gloss[k] + .5f); fwrite(g8, 1, N, fg); fwrite(h, 4, N, fu);
}
int main(int ac, char **av) {
    int saut = atoi(av[2]), ni = atoi(av[3]); if (ac > 4) AMP = atof(av[4]); char p[600]; FILE *F[4]; const char *nm[4] = {"ecume.u8", "niveau.f32", "luisant.u8", "hauteur.f32"}; for (int k = 0; k < 4; k++) { snprintf(p, 600, "%s/%s", av[1], nm[k]); F[k] = fopen(p, "wb"); }
    snprintf(p, 600, "%s/fond.f32", av[1]); FILE *z = fopen(p, "rb"); if (!z || fread(zb, 4, N, z) != N) return 2; fclose(z); H0 = -zb[ID(0, 0)]; houle(); bruit();
    for (int k = 0; k < N; k++) h[k] = mx(0, -zb[k]);
    for (int im = 0; im < saut + ni; im++) {
        for (int e = 0; e < 2; e++) { double t1 = T + 1 / 48.0; while (T < t1 - 1e-7) { f m = 0; for (int k = 0; k < N; k++) if (h[k] > SEC) { f s = mx(fabsf(hu[k]), fabsf(hv[k])) / h[k] + sqrtf(G * h[k]); if (s > m) m = s; } f dt = mn(.42f * DX / mx(m, .1f), (f)(t1 - T)); pas(dt); } pente(); if (im * 2 + e > (saut - 330) * 2) ecume(1 / 48.f); }
        if (im >= saut) ecrire(F[0], F[1], F[2], F[3]);
        if (im % 24 == 0) { f a = 0; for (int k = 0; k < N; k++) if (h[k] > .003f && zb[k] > a) a = zb[k]; printf("image %d t=%.2f particules %d jet de rive max %.2f m\n", im, T, np_, a); fflush(stdout); }
    }
    return 0;
}
