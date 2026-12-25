/* n10_tissu.c : drapeau en tissu, petits pas (XPBD). Appelé par n10_tissu.py.
   Repère du drapeau : guindant en x = 0, battant vers +x ; z vers le haut ; y = travers.
   L'air : vent moyen, rafale et ondulation latérale portés du mât vers le battant (tau = t - x/Uc), plus une turbulence figée portée par le vent. */
#include <math.h>
#include <stdlib.h>
#include <string.h>
typedef float R;
#define ID(i,j) ((j)*W+(i))
typedef struct { int nx, nz, sub, iters, nf, ntau, nv, coll; R L, H, m, g, cn, ct, rho, uc, dtf, tau0, dtau, turb, tcell, kst, ksh, kb, visc, tilt, zmin, rk, x0k, damp, rc; } P;
static inline R lin(const R *a, int n, R u) { if (u < 0) u = 0; if (u > n-1.001f) u = n-1.001f; int k = (int)u; R f = u-k; return a[k]*(1-f)+a[k+1]*f; }
static inline void vol(const R *v, int n, R x, R y, R z, R *o) {
  R fx = floorf(x), fy = floorf(y), fz = floorf(z); int i = ((int)fx%n+n)%n, j = ((int)fy%n+n)%n, k = ((int)fz%n+n)%n; R a = x-fx, b = y-fy, c = z-fz; int i1 = (i+1)%n, j1 = (j+1)%n, k1 = (k+1)%n;
  for (int q = 0; q < 3; q++) {
#define V(A,B,C) v[(((A)*n+(B))*n+(C))*3+q]
    R x00 = V(i,j,k)*(1-a)+V(i1,j,k)*a, x10 = V(i,j1,k)*(1-a)+V(i1,j1,k)*a, x01 = V(i,j,k1)*(1-a)+V(i1,j,k1)*a, x11 = V(i,j1,k1)*(1-a)+V(i1,j1,k1)*a;
    o[q] = (x00*(1-b)+x10*b)*(1-c)+(x01*(1-b)+x11*b)*c; }
}
static inline void dist(R *x, const R *w, int a, int b, R l0, R al) {
  R wa = w[a], wb = w[b], s = wa+wb; if (s <= 0) return; R *p = x+3*a, *q = x+3*b, dx = p[0]-q[0], dy = p[1]-q[1], dz = p[2]-q[2], l = sqrtf(dx*dx+dy*dy+dz*dz)+1e-12f;
  R k = -(l-l0)/((s+al)*l); p[0] += k*wa*dx; p[1] += k*wa*dy; p[2] += k*wa*dz; q[0] -= k*wb*dx; q[1] -= k*wb*dy; q[2] -= k*wb*dz; }
static inline void flex(R *x, const R *w, int a, int b, int c, R al) {      /* courbure : a - 2b + c -> 0 */
  R wa = w[a], wb = w[b], wc = w[c], s = wa+4*wb+wc; if (s <= 0) return; R *p = x+3*a, *q = x+3*b, *r = x+3*c;
  for (int k = 0; k < 3; k++) { R e = p[k]-2*q[k]+r[k], l = -e/(s+al); p[k] += wa*l; q[k] -= 2*wb*l; r[k] += wc*l; } }
/* U, D : vitesse et direction (rad) du vent en fonction de tau ; Y : ondulation latérale relative ; lx, lz : longueurs au repos ; pin : 1 = attaché */
int simule(const P *p, const R *U, const R *D, const R *Y, const R *noise, int nn, const R *lx, const R *lz, const unsigned char *pin, R *x, R *v, R *out, int pre) {
  int W = p->nx+1, Hn = p->nz+1, N = W*Hn; R *w = malloc(N*sizeof(R)), *x0 = malloc(3*N*sizeof(R)), *f = malloc(3*N*sizeof(R)), *vs = malloc(3*N*sizeof(R)); R hx = p->L/p->nx, hz = p->H/p->nz, dt = p->dtf/p->sub;
  for (int j = 0; j < Hn; j++) for (int i = 0; i < W; i++) { R a = hx*hz*((i==0||i==W-1)?.5f:1)*((j==0||j==Hn-1)?.5f:1); if (i < 2) a *= 1.8f; if (i==W-1||j==0||j==Hn-1) a *= 1.5f; w[ID(i,j)] = pin[ID(i,j)] ? 0 : 1/(p->m*a); }
  R idt2 = 1/(dt*dt), ast = idt2/p->kst, ash = idt2/p->ksh, abx = idt2/(p->kb*hz/(hx*hx*hx)), abz = idt2/(p->kb*hx/(hz*hz*hz)), dg = sqrtf(hx*hx+hz*hz);
  R cell = p->rc; int HS = 1<<17; int *head = malloc(HS*sizeof(int)), *nxt = malloc(N*sizeof(int)); int *kx = malloc(3*N*sizeof(int)); long hits = 0;
  for (int fr = 0; fr < pre+p->nf; fr++) {
    for (int s = 0; s < p->sub; s++) {
      R t = (fr-pre+(R)s/p->sub)*p->dtf; memset(f, 0, 3*N*sizeof(R));
      for (int j = 0; j < p->nz; j++) for (int i = 0; i < p->nx; i++) {
        int a = ID(i,j), b = ID(i+1,j), c = ID(i+1,j+1), d = ID(i,j+1); R *A = x+3*a, *B = x+3*b, *C = x+3*c, *E = x+3*d; R e1[3], e2[3], cx[3], vc[3];
        for (int k = 0; k < 3; k++) { e1[k] = C[k]-A[k]; e2[k] = E[k]-B[k]; cx[k] = .25f*(A[k]+B[k]+C[k]+E[k]); vc[k] = .25f*(v[3*a+k]+v[3*b+k]+v[3*c+k]+v[3*d+k]); }
        R n[3] = { e1[1]*e2[2]-e1[2]*e2[1], e1[2]*e2[0]-e1[0]*e2[2], e1[0]*e2[1]-e1[1]*e2[0] }; R l = sqrtf(n[0]*n[0]+n[1]*n[1]+n[2]*n[2])+1e-12f, ar = .5f*l; for (int k = 0; k < 3; k++) n[k] /= l;
        R s_ = (i+.5f)*hx; R tau = (t - .55f*cx[0]/p->uc - .45f*s_/p->uc + p->tilt*cx[2] - p->tau0)/p->dtau; R u = lin(U, p->ntau, (t-p->x0k*(.55f*cx[0]+.45f*s_)/p->uc-p->tau0)/p->dtau), dd = lin(D, p->ntau, tau), yy = lin(Y, p->ntau, tau); R wv[3] = { u*cosf(dd), u*sinf(dd), 0 };
        wv[0] -= u*yy*sinf(dd); wv[1] += u*yy*cosf(dd);
        R tb[3]; vol(noise, nn, (cx[0]-p->uc*t)/p->tcell, cx[1]/p->tcell+3.3f+.05f*t, cx[2]/p->tcell+7.1f, tb); for (int k = 0; k < 3; k++) wv[k] += p->turb*u*tb[k];
        R r[3] = { wv[0]-vc[0], wv[1]-vc[1], wv[2]-vc[2] }; R V = sqrtf(r[0]*r[0]+r[1]*r[1]+r[2]*r[2]), vn = r[0]*n[0]+r[1]*n[1]+r[2]*n[2]; R kn = .5f*p->rho*p->cn*ar*V*vn, kt = .5f*p->rho*p->ct*ar*V;
        for (int k = 0; k < 3; k++) { R F = .25f*(kn*n[k]+kt*(r[k]-vn*n[k])); f[3*a+k] += F; f[3*b+k] += F; f[3*c+k] += F; f[3*d+k] += F; } }
      /* viscosité interne : les plis plus fins que quatre mailles s'éteignent */
      memcpy(vs, v, 3*N*sizeof(R)); for (int j = 1; j < Hn-1; j++) for (int i = 1; i < W-1; i++) { int a = ID(i,j); for (int k = 0; k < 3; k++) v[3*a+k] += p->visc*(.25f*(vs[3*(a-1)+k]+vs[3*(a+1)+k]+vs[3*(a-W)+k]+vs[3*(a+W)+k])-vs[3*a+k]); }
      for (int a = 0; a < N; a++) { for (int k = 0; k < 3; k++) x0[3*a+k] = x[3*a+k]; if (w[a] <= 0) { v[3*a] = v[3*a+1] = v[3*a+2] = 0; continue; }
        for (int k = 0; k < 3; k++) { v[3*a+k] += dt*w[a]*f[3*a+k]; v[3*a+k] *= 1-p->damp*dt; } v[3*a+2] -= dt*p->g; for (int k = 0; k < 3; k++) x[3*a+k] += dt*v[3*a+k]; }
      for (int it = 0; it < p->iters; it++) {
        int back = (s+it)&1;
        for (int q = 0; q < Hn; q++) { int j = back ? Hn-1-q : q; for (int i = 0; i < W-1; i++) dist(x, w, ID(i,j), ID(i+1,j), lx[ID(i,j)], ast); }
        for (int q = 0; q < W; q++) for (int r_ = 0; r_ < Hn-1; r_++) { int j = back ? Hn-2-r_ : r_; dist(x, w, ID(q,j), ID(q,j+1), lz[ID(q,j)], ast); }
        for (int j = 0; j < Hn-1; j++) for (int i = 0; i < W-1; i++) { dist(x, w, ID(i,j), ID(i+1,j+1), dg, ash); dist(x, w, ID(i+1,j), ID(i,j+1), dg, ash); }
        for (int j = 0; j < Hn; j++) for (int i = 1; i < W-1; i++) flex(x, w, ID(i-1,j), ID(i,j), ID(i+1,j), abx);
        for (int i = 0; i < W; i++) for (int j = 1; j < Hn-1; j++) flex(x, w, ID(i,j-1), ID(i,j), ID(i,j+1), abz); }
      if (p->coll && s%p->coll == 0) {                      /* le tissu ne se traverse pas */
        memset(head, -1, HS*sizeof(int)); for (int a = 0; a < N; a++) { for (int k = 0; k < 3; k++) kx[3*a+k] = (int)floorf(x[3*a+k]/cell); unsigned h = (unsigned)(kx[3*a]*73856093)^(unsigned)(kx[3*a+1]*19349663)^(unsigned)(kx[3*a+2]*83492791); h &= HS-1; nxt[a] = head[h]; head[h] = a; }
        for (int a = 0; a < N; a++) { int ia = a%W, ja = a/W; for (int dx = -1; dx <= 1; dx++) for (int dy = -1; dy <= 1; dy++) for (int dz = -1; dz <= 1; dz++) { int X = kx[3*a]+dx, Y_ = kx[3*a+1]+dy, Z = kx[3*a+2]+dz;
              unsigned h = ((unsigned)(X*73856093)^(unsigned)(Y_*19349663)^(unsigned)(Z*83492791))&(HS-1);
              for (int b = head[h]; b >= 0; b = nxt[b]) { if (b <= a || kx[3*b] != X || kx[3*b+1] != Y_ || kx[3*b+2] != Z) continue; int ib = b%W, jb = b/W; if (abs(ia-ib)+abs(ja-jb) < 4) continue;
                R d0 = x[3*a]-x[3*b], d1 = x[3*a+1]-x[3*b+1], d2 = x[3*a+2]-x[3*b+2], q = d0*d0+d1*d1+d2*d2; if (q > cell*cell || q < 1e-10f) continue; R l = sqrtf(q), S = w[a]+w[b]; if (S <= 0) continue; R k = (cell-l)/(l*S); hits++;
                x[3*a] += k*w[a]*d0; x[3*a+1] += k*w[a]*d1; x[3*a+2] += k*w[a]*d2; x[3*b] -= k*w[b]*d0; x[3*b+1] -= k*w[b]*d1; x[3*b+2] -= k*w[b]*d2;
                for (int c = 0; c < 3; c++) { R va = x[3*a+c]-x0[3*a+c], vb = x[3*b+c]-x0[3*b+c], mu = .15f*(va-vb); x[3*a+c] -= mu*w[a]/S; x[3*b+c] += mu*w[b]/S; } } } } }
      for (int a = 0; a < N; a++) { if (w[a] <= 0) continue; R *q = x+3*a; if (q[2] < p->zmin) { q[2] = p->zmin; q[0] = x0[3*a]+.5f*(q[0]-x0[3*a]); q[1] = x0[3*a+1]+.5f*(q[1]-x0[3*a+1]); } for (int k = 0; k < 3; k++) v[3*a+k] = (q[k]-x0[3*a+k])/dt; }
    }
    if (fr >= pre) memcpy(out+(size_t)(fr-pre)*3*N, x, 3*N*sizeof(R));
  }
  free(w); free(x0); free(f); free(vs); free(head); free(nxt); free(kx); return (int)(hits/1000);
}
