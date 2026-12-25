/* n9b_feuilles.c : feuilles d'un livre qui tournent, vues en coupe (plan perpendiculaire au dos). Compilé et appelé par n9b_pages.py.
   Chaque feuille est une chaîne inextensible tenue au dos, avec raideur de flexion, poids, air (vent tournant autour du dos, matelas d'air entre voisines)
   et contact ordonné : la feuille k+1 reste toujours du même côté de la feuille k. Rien ne se traverse.
   Repère : x vers la droite, z vers le haut (perpendiculaire au plateau). Feuille à plat à droite : direction +x ; tournée à gauche : direction -x. */
#include <math.h>
#include <stdlib.h>
#include <string.h>
typedef double R;
typedef struct {
    int M, n, sub, nf, out;            /* feuilles simulées, segments, pas par image, images, positions écrites par image */
    R L, t, D, rhoS, madd, g, rhoA, Cd, tauD, le, h0, x0, dtf, amort;
} Par;
#define P(k, j, c) p[((k) * (n + 1) + (j)) * 2 + (c)]
#define V(k, j, c) v[((k) * (n + 1) + (j)) * 2 + (c)]
#define Q(k, j, c) q[((k) * (n + 1) + (j)) * 2 + (c)]
static R sm(R x) { x = x < 0 ? 0 : x > 1 ? 1 : x; return x * x * (3 - 2 * x); }

/* p : positions initiales (M+2 feuilles : 0 = dessus de la pile de gauche, fixe ; 1..M simulées ; M+1 = plateau de droite, fixe)
   T : instant de lâcher (images) ; F : force relative du vent ; TF : instant où le vent quitte la feuille ; Om : vitesse de rotation de l'air (rad/s) à chaque pas ; k0 : courbure propre
   S : positions écrites (nf*out+1, M+2, n+1, 2) */
int simule(const Par *a, R *p, const R *T, const R *F, const R *TF, const R *Om, const R *k0, const R *droite, float *S, R f0) {
    int M = a->M, n = a->n, N = (M + 2) * (n + 1); R h = a->L / n, dt = a->dtf / a->sub, m = a->rhoS + a->madd;
    R *v = calloc(N * 2, sizeof(R)), *q = malloc(N * 2 * sizeof(R)), *f = malloc((n + 1) * 2 * sizeof(R)), *gap = calloc(N, sizeof(R)); int *near = malloc(N * sizeof(int));
    int w = 0, contacts = 0;
    for (int s = 0; s <= a->nf * a->sub; s++) {
        R img = f0 + (R)s / a->sub;
        if (s % (a->sub / a->out) == 0) { for (int i = 0; i < N * 2; i++) S[(size_t)w * N * 2 + i] = (float)p[i]; w++; }
        memcpy(q, p, N * 2 * sizeof(R)); R om = Om[s];
        /* nombre de feuilles déjà posées au-dessus de chacune, à gauche : leur poids la presse */
        int libre = 0; for (int k = 1; k <= M; k++) if (img >= T[k] - .001 || k == 1) libre = k;             /* dernière feuille lâchée */
        R dessus = 0;
        for (int k = M; k >= 1; k--) {
            int active = k <= libre + 1; R act = sm((img - T[k]) / 1.2), vent = act * (1 - sm((img - TF[k]) / 2.));
            R tip = atan2(P(k, n, 1), P(k, n, 0) - a->x0), posee = sm((tip - 2.75) / .3), charge = 1 + .85 * (dessus > 25 ? 25 : dessus); dessus += posee * (P(k, n, 0) < 0);
            if (!active) { for (int j = 0; j <= n; j++) { P(k, j, 0) = droite[((k) * (n + 1) + j) * 2]; P(k, j, 1) = droite[((k) * (n + 1) + j) * 2 + 1]; V(k, j, 0) = V(k, j, 1) = 0; } continue; }
            memset(f, 0, (n + 1) * 2 * sizeof(R));
            for (int j = 1; j < n; j++) {                                      /* flexion : moment D(kappa - k0) + amorti */
                R ax = P(k, j, 0) - P(k, j - 1, 0), az = P(k, j, 1) - P(k, j - 1, 1), bx = P(k, j + 1, 0) - P(k, j, 0), bz = P(k, j + 1, 1) - P(k, j, 1), la = ax * ax + az * az, lb = bx * bx + bz * bz;
                R phi = atan2(ax * bz - az * bx, ax * bx + az * bz), g0x = -az / la, g0z = ax / la, g2x = -bz / lb, g2z = bx / lb;
                R dphi = g0x * V(k, j - 1, 0) + g0z * V(k, j - 1, 1) - (g0x + g2x) * V(k, j, 0) - (g0z + g2z) * V(k, j, 1) + g2x * V(k, j + 1, 0) + g2z * V(k, j + 1, 1);
                R mo = -a->D / h * (phi - k0[k] * h + a->tauD * dphi);
                f[2 * j - 2] += mo * g0x; f[2 * j - 1] += mo * g0z; f[2 * j] -= mo * (g0x + g2x); f[2 * j + 1] -= mo * (g0z + g2z); f[2 * j + 2] += mo * g2x; f[2 * j + 3] += mo * g2z;
            }
            for (int j = 0; j < n; j++) {                                      /* air : pression normale, vent qui tourne autour du dos */
                R tx = P(k, j + 1, 0) - P(k, j, 0), tz = P(k, j + 1, 1) - P(k, j, 1), l = sqrt(tx * tx + tz * tz) + 1e-12, nx = -tz / l, nz = tx / l;
                R cx = .5 * (P(k, j, 0) + P(k, j + 1, 0)) - a->x0, cz = .5 * (P(k, j, 1) + P(k, j + 1, 1)), th = atan2(cz, cx), o = om * vent * F[k] * sm((2.95 - th) / .8);
                R wx = -o * cz - .5 * (V(k, j, 0) + V(k, j + 1, 0)), wz = o * cx - .5 * (V(k, j, 1) + V(k, j + 1, 1)), wn = wx * nx + wz * nz, c = .5 * a->rhoA * a->Cd * fabs(wn), pr = c * wn / (1 + c * dt / m) * h * .5;
                f[2 * j] += pr * nx; f[2 * j + 1] += pr * nz; f[2 * j + 2] += pr * nx; f[2 * j + 3] += pr * nz;
            }
            for (int j = 1; j <= n; j++) {
                R mj = m * h * (j == n ? .5 : 1), gj = a->rhoS * a->g * h * (j == n ? .5 : 1) * charge;
                V(k, j, 0) += dt * f[2 * j] / mj; V(k, j, 1) += dt * (f[2 * j + 1] - gj) / mj; V(k, j, 0) *= 1 - a->amort * dt; V(k, j, 1) *= 1 - a->amort * dt;
            }
        }
        /* matelas d'air : la vitesse d'écartement de deux voisines est freinée quand l'intervalle est mince (écrasement ou succion) */
        for (int k = 0; k <= M; k++) {
            int a0 = k >= 1 && k <= libre + 1, a1 = k + 1 <= M && k + 1 <= libre + 1; if (!a0 && !a1) continue;
            for (int j = 2; j <= n; j++) {
                int i = near[(k + 1) * (n + 1) + j]; if (s == 0 || i < 0) continue; if (i >= n) i = n - 1;
                R tx = P(k, i + 1, 0) - P(k, i, 0), tz = P(k, i + 1, 1) - P(k, i, 1), l = sqrt(tx * tx + tz * tz) + 1e-12, nx = -tz / l, nz = tx / l, gp = gap[(k + 1) * (n + 1) + j]; if (gp > .05) continue; if (gp < 0) gp = 0;
                R vr = -((V(k + 1, j, 0) - V(k, i, 0)) * nx + (V(k + 1, j, 1) - V(k, i, 1)) * nz);              /* > 0 : s'écartent */
                R le = 1 / (1 / (a->L - j * h + .006) + 1 / a->le), c = .5 * a->rhoA * (le / (gp + a->h0)) * (le / (gp + a->h0)) * fabs(vr), im = (a0 ? 1 / m : 0) + (a1 ? 1 / m : 0), dv = vr * (1 - 1 / (1 + dt * im * c)) / im;
                if (vr > 0) dv *= .55;                                         /* la succion est plus faible que le coussin */
                if (a1) { V(k + 1, j, 0) += dv / m * nx; V(k + 1, j, 1) += dv / m * nz; }
                if (a0) { V(k, i, 0) -= dv / m * nx; V(k, i, 1) -= dv / m * nz; }
            }
        }
        for (int k = 1; k <= M && k <= libre + 1; k++) for (int j = 1; j <= n; j++) { P(k, j, 0) += dt * V(k, j, 0); P(k, j, 1) += dt * V(k, j, 1); }
        /* contraintes : longueurs puis contacts, deux balayages (de la pile de gauche vers la droite, puis l'inverse) */
        for (int it = 0; it < 3; it++) {
            for (int k = 1; k <= M && k <= libre + 1; k++) for (int r = 0; r < 2; r++) for (int j0 = 0; j0 < n; j0++) {
                int j = r ? n - 1 - j0 : j0; R dx = P(k, j + 1, 0) - P(k, j, 0), dz = P(k, j + 1, 1) - P(k, j, 1), l = sqrt(dx * dx + dz * dz), wa = j ? 1 : 0, wb = j + 1 == n ? 2 : 1, e = (l - h) / (l * (wa + wb));
                P(k, j, 0) += wa * e * dx; P(k, j, 1) += wa * e * dz; P(k, j + 1, 0) -= wb * e * dx; P(k, j + 1, 1) -= wb * e * dz;
            }
            for (int sens = 0; sens < 2; sens++) for (int k_ = 0; k_ <= M; k_++) {
                int k = sens ? M - k_ : k_; int a0 = k >= 1 && k <= libre + 1, a1 = k + 1 <= M && k + 1 <= libre + 1; if (!a0 && !a1) continue;
                for (int j = 1; j <= n; j++) {
                    int id = (k + 1) * (n + 1) + j; R x = P(k + 1, j, 0), z = P(k + 1, j, 1), best = 1e9, bu = 0; int bi = j < n ? j : n - 1;
                    int lo, hi; if (it == 0 && sens == 0) { lo = j - 9; hi = j + 9; } else { lo = near[id] - 2; hi = near[id] + 2; } if (lo < 0) lo = 0; if (hi > n - 1) hi = n - 1;
                    for (int i = lo; i <= hi; i++) { R tx = P(k, i + 1, 0) - P(k, i, 0), tz = P(k, i + 1, 1) - P(k, i, 1), u = ((x - P(k, i, 0)) * tx + (z - P(k, i, 1)) * tz) / (tx * tx + tz * tz); u = u < 0 ? 0 : u > 1 ? 1 : u;
                        R ex = x - P(k, i, 0) - u * tx, ez = z - P(k, i, 1) - u * tz, d = ex * ex + ez * ez; if (d < best) { best = d; bi = i; bu = u; } }
                    near[id] = bi; R tx = P(k, bi + 1, 0) - P(k, bi, 0), tz = P(k, bi + 1, 1) - P(k, bi, 1), l = sqrt(tx * tx + tz * tz) + 1e-12, nx = -tz / l, nz = tx / l;
                    R dn = (x - P(k, bi, 0) - bu * tx) * nx + (z - P(k, bi, 1) - bu * tz) * nz, g = -dn - a->t; if ((bu >= 1 && bi == n - 1) || (bu <= 0 && bi == 0 && dn > 0)) { gap[id] = g > 0 ? g : 1e-4; if (bi == n - 1) continue; }
                    gap[id] = g; if (g >= 0) continue; contacts++;
                    R th = atan2(tz, tx); if (th < -1.6) th += 2 * M_PI; R u1 = sm(th / M_PI), u0 = 1 - u1;       /* à gauche la feuille du dessus (k+1) cède ; à droite, la feuille k */
                    if (sens == 0) { u1 = .5 + .5 * u1; u0 *= .5; } else { u0 = .5 + .5 * u0; u1 *= .5; }
                    if (!a0) u0 = 0; if (!a1) u1 = 0; R su = u0 + u1; if (su < 1e-9) continue; u0 /= su; u1 /= su;
                    P(k + 1, j, 0) += g * u1 * nx; P(k + 1, j, 1) += g * u1 * nz;
                    if (a0) { if (bi) { P(k, bi, 0) -= g * u0 * (1 - bu) * nx; P(k, bi, 1) -= g * u0 * (1 - bu) * nz; } P(k, bi + 1, 0) -= g * u0 * bu * nx; P(k, bi + 1, 1) -= g * u0 * bu * nz; }
                }
            }
        }
        for (int k = 1; k <= M && k <= libre + 1; k++) for (int j = 1; j <= n; j++) for (int c = 0; c < 2; c++) { R nv = (P(k, j, c) - Q(k, j, c)) / dt; V(k, j, c) = nv > 12 ? 12 : nv < -12 ? -12 : nv; }
    }
    free(v); free(q); free(f); free(near); free(gap); return contacts;
}
