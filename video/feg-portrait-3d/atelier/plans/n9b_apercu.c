/* n9b_apercu.c : tracé de contrôle (tampon de profondeur, une lampe), pour vérifier le mouvement des feuilles sans Blender.
   gcc -O3 -march=native -shared -fPIC -o lib/n9b/apercu.so plans/n9b_apercu.c -lm */
#include <math.h>
#include <stdint.h>
/* V : n sommets (x px, y px, z) ; F : m triangles ; UV : m*3*2 ; T : numéro de texture par triangle (-1 : uni) ; C : couleur m*3 ; L : m*2 lumière (recto, verso) */
void trace(const float *V, const int *F, int m, const float *UV, const int *T, const float *C, const float *L, const float *sens, const uint8_t **tex, const int *tw, const int *th, float *img, float *zb, int w, int h) {
    for (int i = 0; i < m; i++) {
        const float *a = V + 3 * F[3 * i], *b = V + 3 * F[3 * i + 1], *c = V + 3 * F[3 * i + 2];
        float ar = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]); if (fabsf(ar) < 1e-9f || a[2] < .05f || b[2] < .05f || c[2] < .05f) continue;
        float x0 = fminf(a[0], fminf(b[0], c[0])), x1 = fmaxf(a[0], fmaxf(b[0], c[0])), y0 = fminf(a[1], fminf(b[1], c[1])), y1 = fmaxf(a[1], fmaxf(b[1], c[1]));
        int ix0 = x0 < 0 ? 0 : (int)x0, ix1 = x1 > w - 1 ? w - 1 : (int)x1 + 1, iy0 = y0 < 0 ? 0 : (int)y0, iy1 = y1 > h - 1 ? h - 1 : (int)y1 + 1; if (ix1 > w - 1) ix1 = w - 1; if (iy1 > h - 1) iy1 = h - 1;
        int recto = sens[i] > 0; float l = L[2 * i + (recto ? 0 : 1)]; const float *uv = UV + 6 * i; int t = T[i];
        for (int y = iy0; y <= iy1; y++) for (int x = ix0; x <= ix1; x++) {
            float px = x + .5f, py = y + .5f, u = ((b[0] - px) * (c[1] - py) - (b[1] - py) * (c[0] - px)) / ar, v = ((c[0] - px) * (a[1] - py) - (c[1] - py) * (a[0] - px)) / ar, s = 1 - u - v;
            if (u < 0 || v < 0 || s < 0) continue; float iz = u / a[2] + v / b[2] + s / c[2]; int k = y * w + x; if (iz <= zb[k]) continue; zb[k] = iz;
            float r = C[3 * i], g = C[3 * i + 1], q = C[3 * i + 2];
            if (t >= 0 && recto) { float U = (u * uv[0] / a[2] + v * uv[2] / b[2] + s * uv[4] / c[2]) / iz, W = (u * uv[1] / a[2] + v * uv[3] / b[2] + s * uv[5] / c[2]) / iz; int X = (int)(U * tw[t]), Y = (int)((1 - W) * th[t]); if (X < 0) X = 0; if (Y < 0) Y = 0; if (X >= tw[t]) X = tw[t] - 1; if (Y >= th[t]) Y = th[t] - 1; float e = 1 - tex[t][Y * tw[t] + X] / 255.f; r *= e; g *= e; q *= e; }
            img[3 * k] = r * l; img[3 * k + 1] = g * l; img[3 * k + 2] = q * l;
        }
    }
}
