"""n4 : volutes de vapeur, une fois pour toutes. Petit calcul de fluide en 2D (flottabilité, vent, tourbillons), écrit dans lib/n4/vapeur.npy
   [fumée, image, hauteur, largeur] en octets ; case de 6,25 mm, 3,2 m de large (bouclé en largeur), 1,25 m de haut, 24 images par seconde.
   venv/bin/python plans/n4_vapeur.py"""
import os, sys, time, numpy as np, cv2
from scipy import fft as F
cv2.setNumThreads(1); B = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); NX, NZ, DX, BAS = 512, 256, 3.2/512, 28; N = 84; f4 = np.float32
kx = (2*np.pi*F.rfftfreq(NX, DX)).astype(f4)[None]; kz = (2*np.pi*F.fftfreq(NZ, DX)).astype(f4)[:, None]; k2 = kx*kx+kz*kz; k2[0, 0] = 1
Z = ((np.arange(NZ)-BAS+.5)*DX).astype(f4)[:, None]; X = ((np.arange(NX)+.5)*DX).astype(f4)[None]; gx, gz = np.meshgrid(np.arange(NX, dtype=f4), np.arange(NZ, dtype=f4))
def remap(a, x, z, m=cv2.INTER_LINEAR): return cv2.remap(a, x, z, m, borderMode=cv2.BORDER_WRAP)
def fumee(graine, chaleur, vent, tache, vie):
    """tache : nombre de foyers par mètre ; vie : durée de vie en secondes"""
    g = np.random.default_rng(graine); u, w, d, T = (np.zeros((NZ, NX), f4) for _ in range(4)); dt = 1/48; out = []
    m = np.arange(1, int(3.2*tache*2.2)); am = g.normal(size=(2, m.size))/np.sqrt(1+(m/(3.2*tache))**2); om = g.normal(0, 1.1, (2, m.size)); ph = g.uniform(0, 6.28, (2, m.size)); kk = 2*np.pi*m/3.2
    def foyer(t, i): return (am[i][None]*np.cos(kk[None]*X.T+om[i][None]*t+ph[i][None])).sum(1).astype(f4)
    eponge = np.clip((Z-1.05)/.30, 0, 1)
    for i in range(int((3.2+N/24)*48)):
        t = i*dt; e = foyer(t, 0)/np.sqrt((am[0]**2).sum()/2); e = np.clip(e-.15, 0, 2.2)[None]*np.exp(-(np.maximum(Z, 0)/.016)**2)*(Z > 0)
        d += dt*14*e; T += dt*14*e
        # petits tourbillons d'air, plus forts près du sol chaud
        if i % 2 == 0:
            for sg, fo in ((3.5, .10), (9., .11), (22., .10)):
                n_ = max(1, int(sg/3)); r = cv2.GaussianBlur(np.tile(g.normal(size=(NZ//n_+1, NX//n_+1)).astype(f4), (1, 1)), (0, 0), sg/n_, borderType=cv2.BORDER_WRAP if False else cv2.BORDER_REFLECT); r = cv2.resize(r, (NX, NZ), interpolation=cv2.INTER_CUBIC); r /= r.std(); fx = (np.roll(r, -1, 0)-np.roll(r, 1, 0))*sg/2; fz = (np.roll(r, 1, 1)-np.roll(r, -1, 1))*sg/2; b_ = np.clip(np.minimum(gx, NX-1-gx)/24, 0, 1); u += fo*b_*fx; w += fo*b_*fz
        w += dt*chaleur*T; u += dt*2.2*(vent*(1+.5*np.sin(2.1*t+graine))*np.clip(Z/.25, 0, 1)**.4-u)*.6
        rot = (np.roll(w, -1, 1)-np.roll(w, 1, 1)-np.roll(u, -1, 0)+np.roll(u, 1, 0))/(2*DX); a = np.abs(rot); nx = (np.roll(a, -1, 1)-np.roll(a, 1, 1)); nz = (np.roll(a, -1, 0)-np.roll(a, 1, 0)); q = np.sqrt(nx*nx+nz*nz)+1e-3; u += dt*.04*DX*10*(nz/q)*rot; w -= dt*.04*DX*10*(nx/q)*rot
        sol = np.clip(Z/.012, 0, 1); w *= sol; u *= .3+.7*sol; w *= 1-.10*eponge; u *= 1-.10*eponge
        U, W = F.rfft2(u), F.rfft2(w); dv = (kx*U+kz*W)/k2; u = F.irfft2(U-kx*dv, s=(NZ, NX)).astype(f4); w = F.irfft2(W-kz*dv, s=(NZ, NX)).astype(f4)
        x, z = gx-u*dt/DX, gz-w*dt/DX; u, w = remap(u, x, z), remap(w, x, z); d = np.maximum(remap(d, x, z, cv2.INTER_CUBIC), 0); T = np.maximum(remap(T, x, z), 0)
        d = cv2.GaussianBlur(d, (0, 0), .55, borderType=cv2.BORDER_REFLECT); d *= np.exp(-dt/vie)*(1-.2*eponge); T *= np.exp(-dt/.55); d[Z[:, 0] < 0] = 0
        if i % 2 == 1 and len(out) < N and i*dt >= 3.2: out.append(d[BAS:BAS+200].copy())
    out = np.array(out); h = np.percentile(out[:, 4:60], 97); print("fumee", graine, "vitesse", round(float(np.percentile(np.abs(w), 98)), 2), "m/s, echelle", round(float(h), 3), flush=True); return (np.clip(out/h*.6, 0, 1)**.8*255).astype(np.uint8)
if __name__ == "__main__":
    t0 = time.time(); S = np.stack([fumee(*a) for a in ((1, 2.6, .30, 4.0, .80), (2, 2.2, .22, 6.0, .70), (3, 3.2, .36, 3.0, .95), (4, 4.5, .12, 7.0, .42))]); np.save(B+"/lib/n4/vapeur.npy", S); print(S.shape, "%.0f s" % (time.time()-t0))
    if len(sys.argv) > 1: cv2.imwrite(sys.argv[1], np.vstack([np.hstack([S[k, i, ::-1] for i in (0, 20, 60)]) for k in range(4)]))
