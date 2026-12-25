/* n9b_vol.c : une seule feuille de papier tenue au dos, vue en coupe : flexion, poids, air (vent qui tourne autour du dos, matelas d'air contre les surfaces), longueur constante, contact avec un profil de sol.
   Compilé et appelé par n9b_pages.py. x vers la droite, z vers le haut. */
#include <math.h>
#include <stdlib.h>
#include <string.h>
typedef double R;
typedef struct { int n, sub, nf, out, ng; R L, D, rhoS, madd, g, rhoA, Cd, tauD, le, h0, x0, dtf, amort, gx0, gdx, x_dos, z_dos, k0, th0, raideur; } Par;
static R sm(R x) { x = x < 0 ? 0 : x > 1 ? 1 : x; return x * x * (3 - 2 * x); }
/* sol : hauteur du sol en gx0 + i*gdx (ng valeurs). om : rotation de l'air à chaque pas (rad/s) ; pousse : pression verticale (Pa) à chaque pas (succion de la feuille qui part) */
void vol(const Par *a, R *p, const R *sol, const R *om, const R *pousse, float *S) {
    int n = a->n, w = 0; R h = a->L / n, dt = a->dtf / a->sub, m = a->rhoS + a->madd, *v = calloc(2 * (n + 1), sizeof(R)), *q = malloc(2 * (n + 1) * sizeof(R)), *f = malloc(2 * (n + 1) * sizeof(R));
    #define SOL(X) ({ R u_ = ((X) - a->gx0) / a->gdx; int i_ = (int)floor(u_); i_ = i_ < 0 ? 0 : i_ > a->ng - 2 ? a->ng - 2 : i_; u_ -= i_; u_ = u_ < 0 ? 0 : u_ > 1 ? 1 : u_; sol[i_] * (1 - u_) + sol[i_ + 1] * u_; })
    for (int s = 0; s <= a->nf * a->sub; s++) {
        if (s % (a->sub / a->out) == 0) { for (int i = 0; i < 2 * (n + 1); i++) S[(size_t)w * 2 * (n + 1) + i] = (float)p[i]; w++; }
        memset(f, 0, 2 * (n + 1) * sizeof(R));
        for (int j = 0; j < n; j++) {                                          /* flexion ; j = 0 : charnière du dos, ressort doux vers th0 */
            R ax = j ? p[2 * j] - p[2 * j - 2] : h * cos(a->th0), az = j ? p[2 * j + 1] - p[2 * j - 1] : h * sin(a->th0), bx = p[2 * j + 2] - p[2 * j], bz = p[2 * j + 3] - p[2 * j + 1], la = ax * ax + az * az, lb = bx * bx + bz * bz;
            R phi = atan2(ax * bz - az * bx, ax * bx + az * bz), g0x = -az / la, g0z = ax / la, g2x = -bz / lb, g2z = bx / lb, D = j ? a->D : a->D * a->raideur;
            R dphi = (j ? g0x * v[2 * j - 2] + g0z * v[2 * j - 1] : 0) - (g0x + g2x) * v[2 * j] - (g0z + g2z) * v[2 * j + 1] + g2x * v[2 * j + 2] + g2z * v[2 * j + 3], mo = -D / h * (phi - (j ? a->k0 * h : 0) + a->tauD * dphi);
            if (j) { f[2 * j - 2] += mo * g0x; f[2 * j - 1] += mo * g0z; f[2 * j] -= mo * (g0x + g2x); f[2 * j + 1] -= mo * (g0z + g2z); }
            f[2 * j + 2] += mo * g2x; f[2 * j + 3] += mo * g2z;
        }
        for (int j = 0; j < n; j++) {                                          /* vent, freinage par l'air, poussée */
            R tx = p[2 * j + 2] - p[2 * j], tz = p[2 * j + 3] - p[2 * j + 1], l = sqrt(tx * tx + tz * tz) + 1e-12, nx = -tz / l, nz = tx / l, cx = .5 * (p[2 * j] + p[2 * j + 2]) - a->x0, cz = .5 * (p[2 * j + 1] + p[2 * j + 3]), th = atan2(cz, cx), o = om[s] * sm((3.0 - th) / 1.0);
            R wx = -o * cz - .5 * (v[2 * j] + v[2 * j + 2]), wz = o * cx - .5 * (v[2 * j + 1] + v[2 * j + 3]), wn = wx * nx + wz * nz, c = .5 * a->rhoA * a->Cd * fabs(wn), pr = (c * wn / (1 + c * dt / m) + pousse[s] * sm((j + .5) / n * 1.6)) * h * .5;
            f[2 * j] += pr * nx; f[2 * j + 1] += pr * nz; f[2 * j + 2] += pr * nx; f[2 * j + 3] += pr * nz;
        }
        memcpy(q, p, 2 * (n + 1) * sizeof(R));
        for (int j = 1; j <= n; j++) {
            R mj = m * h * (j == n ? .5 : 1); v[2 * j] += dt * f[2 * j] / mj; v[2 * j + 1] += dt * (f[2 * j + 1] / mj - a->rhoS * a->g / m); v[2 * j] *= 1 - a->amort * dt; v[2 * j + 1] *= 1 - a->amort * dt;
            R gp = p[2 * j + 1] - SOL(p[2 * j]); if (gp < 0) gp = 0;             /* matelas d'air : l'air chassé par les bords freine la pose, la succion freine le départ */
            R le = 1 / (1 / (a->L - j * h + .008) + 1 / a->le), k = le / (gp + a->h0), c = .5 * a->rhoA * k * k * fabs(v[2 * j + 1]); if (v[2 * j + 1] > 0) c *= .4; v[2 * j + 1] /= 1 + dt * c / m;
        }
        for (int j = 1; j <= n; j++) { p[2 * j] += dt * v[2 * j]; p[2 * j + 1] += dt * v[2 * j + 1]; }
        for (int it = 0; it < 30; it++) {
            R e_ = 0;
            for (int j = 0; j < n; j++) { R dx = p[2 * j + 2] - p[2 * j], dz = p[2 * j + 3] - p[2 * j + 1], l = sqrt(dx * dx + dz * dz), wa = j ? 1 : 0, wb = j + 1 == n ? 2 : 1, e = (l - h) / (l * (wa + wb)); e_ = fmax(e_, fabs(l / h - 1));
                p[2 * j] += wa * e * dx; p[2 * j + 1] += wa * e * dz; p[2 * j + 2] -= wb * e * dx; p[2 * j + 3] -= wb * e * dz; }
            for (int j = 1; j <= n; j++) { R z = SOL(p[2 * j]); if (p[2 * j + 1] < z) p[2 * j + 1] = z; }
            if (e_ < 1e-5) break;
        }
        for (int j = 1; j <= n; j++) for (int c = 0; c < 2; c++) v[2 * j + c] = (p[2 * j + c] - q[2 * j + c]) / dt;
    }
    free(v); free(q); free(f);
}
