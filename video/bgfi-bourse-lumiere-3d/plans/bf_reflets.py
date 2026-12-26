"""Reflets exacts des petites lampes et de l'étoile sur la mer de bf_mer.py, en finition : aucun bruit, chaque lampe a sa force à elle à chaque image.
    E_ = Eau(cam, h, w, t, eau, force=…, vent=…)          # les MÊMES force, vent, z, calme que mer(...) ; eau : masque (h, w) des pixels de mer (couverture 0..1), t en secondes du film
    im += E_.lampes(P, I)                                 # P (n, 3) positions (m), I (n, 3) intensités = watts Blender x couleur / (4 pi)
points(cam, h, w, P, I, D, r) dessine les lampes elles-mêmes (occultées par la scène). Tout est linéaire, à AJOUTER avant le halo et la courbe."""
import math, os, sys
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
from finish import cam_rays
import bf_vagues as V
f4 = np.float32
def _pas(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
class Eau:
    def __init__(s, cam, h, w, t, eau, z=0.0, vent=.6, force=1.0, rug=.06, calme=True):
        eau = np.asarray(eau, f4); R, o = cam_rays(cam, h, w); o = np.asarray(o, float); s.h, s.w, s.o = h, w, o; eau = eau * (R[..., 2] < -1e-4); li = np.where((eau > .01).any(1))[0]; s.vide = not len(li)
        if s.vide: return
        s.y0, s.y1 = y0, y1 = li[0], li[-1] + 1; R = R[y0:y1]; s.eau = eau = eau[y0:y1]; dz = np.minimum(R[..., 2], -1e-4); d = (z - o[2]) / dz; X, Y = (o[0] + R[..., 0] * d).astype(f4), (o[1] + R[..., 1] * d).astype(f4); dh = np.sqrt(R[..., 0] ** 2 + R[..., 1] ** 2) + 1e-6; r = dh * d; s.X, s.Y, s.r, s.z = X, Y, r, z; s.cx, s.cy = -R[..., 0] / dh, -R[..., 1] / dh; s.st, s.ct = -dz, dh; s.az = np.arctan2(R[..., 0], R[..., 1])
        zc = max(o[2] - z, .05); kp = cam["fx"] * w; ok = eau > .01; d0, d1 = max(float(d[ok].min()), .3), min(float(d[ok].max()), 2e4); nb = max(2, int(math.ceil(math.log(d1 / d0) / .36)) + 1); B = np.exp(np.linspace(math.log(d0), math.log(d1), nb)); lb = np.clip(np.interp(np.log(d), np.log(B), np.arange(nb)), 0, nb - 1); a0, a1 = float(s.az[ok].min()), float(s.az[ok].max())
        if a1 - a0 > math.pi: s.az = np.where(s.az < 0, s.az + 2 * math.pi, s.az); a0, a1 = float(s.az[ok].min()), float(s.az[ok].max())
        ns = max(2, int(math.ceil((a1 - a0) / .26)) + 1); A = np.linspace(a0, a1, ns); sc = np.interp(s.az, A, np.arange(ns)); hh = y1 - y0; su, sv, vu, vv = (np.zeros((hh, w), f4) for _ in range(4)); sp = V.spectres(vent); Q = [((X * math.cos(q) - Y * math.sin(q)), (X * math.sin(q) + Y * math.cos(q))) for q in V.ROT]; mini = (rug ** 2) ** 2 / 2 + 2e-5; tot = force * sum(n[3] for n in V.NAPPES)
        for b, D in enumerate(B):
            kb = np.maximum(0, 1 - np.abs(lb - b)); l = np.where((kb * ok).max(1) > 0)[0]
            if not len(l): continue
            pa = D / kp * .62; pl = pa * D / zc                                                    # taille du pixel sur l'eau : en travers, en long
            for j, a in enumerate(A):
                kj = np.maximum(0, 1 - np.abs(sc - j)); c = np.where((kb * kj * ok).max(0) > 0)[0]
                if not len(c): continue
                z_ = np.s_[l[0]:l[-1] + 1, c[0]:c[-1] + 1]; kk = (kb * kj)[z_].astype(f4); ux, uy = -math.sin(a), -math.cos(a); ru, rv = 0.0, 0.0
                for i, ((L, *_), (Am, kx, ky, om, wt)) in enumerate(zip(V.NAPPES, sp)):
                    q = V.ROT[i]; uqx, uqy = ux * math.cos(q) - uy * math.sin(q), ux * math.sin(q) + uy * math.cos(q); ku, kv = kx * uqx + ky * uqy, -kx * uqy + ky * uqx; F = np.exp(-.5 * ((ku * pl) ** 2 + (kv * pa) ** 2)); P = np.exp(-1j * om * t) * Am * F * math.sqrt(force); e = np.abs(Am * F) ** 2 * wt * force; ru += float((e * ku ** 2).sum()); rv += float((e * kv ** 2).sum())
                    if float((e * (ku ** 2 + kv ** 2)).sum()) < 1e-8: continue
                    im = np.fft.irfft2(np.stack([1j * ku * P, 1j * kv * P]), s=(V.N, V.N), norm="forward"); im = np.pad(np.moveaxis(im, 0, -1).astype(f4), ((0, 2), (0, 2), (0, 0)), "wrap"); g = cv2.remap(im, np.mod(Q[i][0][z_] / L * V.N - .5, V.N).astype(f4), np.mod(Q[i][1][z_] / L * V.N - .5, V.N).astype(f4), cv2.INTER_LINEAR); su[z_] += kk * g[..., 0]; sv[z_] += kk * g[..., 1]
                vu[z_] += kk * max(tot * .5 - ru, 0); vv[z_] += kk * max(tot * .5 - rv, 0)
        if calme: m = cv2.remap(np.pad(V.risees(vent), ((0, 2), (0, 2)), "wrap"), np.mod(X / V.RISEES * 256 - .5, 256).astype(f4), np.mod(Y / V.RISEES * 256 - .5, 256).astype(f4), cv2.INTER_LINEAR); su *= m; sv *= m; vu *= m * m; vv *= m * m
        s.su, s.sv, s.vu, s.vv, s.tot = su, sv, vu + f4(mini), vv + f4(mini), tot
    def lampes(s, P, I, gros=None, portee=None, reflet=1.0):
        """gros : rayon (m) de chaque lampe (élargit le reflet près de nous) ; portee : (n,) distance horizontale au-delà de laquelle l'eau ne voit plus la lampe (cachée par un quai)"""
        S = np.zeros((s.h, s.w, 3), f4)
        if s.vide or not len(P): return S
        P, I = np.atleast_2d(np.asarray(P, float)), np.atleast_2d(np.asarray(I, float)); T = np.zeros((s.y1 - s.y0, s.w, 3), f4); phi = lambda x: np.exp(-.5 * x * x) / 2.5066; cdf = lambda x: .5 * (1 + np.tanh(x * (.8 + .055 * np.abs(x)))); sg = np.sqrt(s.vu); q = (s.st + s.su) / sg; Wv = np.maximum((s.st + s.su) * cdf(q) + sg * phi(q), .004); stot = math.sqrt(s.tot / 2); F0 = lambda c: .02 + .98 * (1 - np.minimum(c, 1)) ** 5
        for k in range(len(P)):
            if I[k].max() <= 0: continue
            dx, dy = P[k, 0] - s.o[0], P[k, 1] - s.o[1]; al = math.atan2(dx, dy); e = np.abs(np.angle(np.exp(1j * (s.az - al)))) if abs(al) > 2.2 else np.abs(s.az - al); D = math.hypot(dx, dy); el = np.maximum(s.st, (P[k, 2] - s.z) / np.maximum(D, 1)); M = (e < 7.0 * stot * (el + 1.6 * stot) * np.maximum(1, D / np.maximum(np.abs(D - s.r), 1) * .2) + .004) & (s.eau > .01); col = np.where(M.any(0))[0]
            if not len(col): continue
            lg = np.where(M[:, col[0]:col[-1] + 1].any(1))[0]; z_ = np.s_[lg[0]:lg[-1] + 1, col[0]:col[-1] + 1]; Lx, Ly, Lz = f4(P[k, 0]) - s.X[z_], f4(P[k, 1]) - s.Y[z_], f4(P[k, 2] - s.z); d2 = Lx * Lx + Ly * Ly + Lz * Lz; di = np.sqrt(d2); cx, cy, ct, st = s.cx[z_], s.cy[z_], s.ct[z_], s.st[z_]; vx, vy, vz = cx * ct, cy * ct, st; Hx, Hy, Hz = vx + Lx / di, vy + Ly / di, vz + Lz / di; nn = np.sqrt(Hx * Hx + Hy * Hy + Hz * Hz); ch = (vx * Hx + vy * Hy + vz * Hz) / nn
            pu, pv = -(Hx * cx + Hy * cy) / Hz, -(-Hx * cy + Hy * cx) / Hz; g2 = 0 if gros is None else (.5 * float(np.broadcast_to(gros, len(P))[k]) / di) ** 2; a, b = s.vu[z_] + g2, s.vv[z_] + g2; eu, ev = (pu - s.su[z_]) ** 2, (pv - s.sv[z_]) ** 2; p = (.82 * np.exp(-.5 * (eu / a + ev / b)) + .18 * np.exp(-.5 * (eu / a + ev / b) / 3.0) / 3.0) / np.sqrt(a * b) / (2 * math.pi); sl = Lz / di; x1 = sl / stot; g1 = sl / (sl * cdf(x1) + stot * phi(x1)); Hn = Hz / nn; v = F0(ch) * p * g1 / (4 * Wv[z_] * Hn ** 4) / d2 * s.eau[z_]
            if portee is not None: lh = np.sqrt(Lx * Lx + Ly * Ly); pm = float(np.broadcast_to(portee, len(P))[k]); v = v * _pas(lh, pm * .94, pm * 1.06 + 2)
            T[z_] += v[..., None] * (reflet * I[k]).astype(f4)
        S[s.y0:s.y1] = T; return S
def distance(E, cam):
    """(h, w) distance de la scène à la caméra ; le ciel (rien touché) est à l'infini"""
    P = E["pos"]; return np.where((E["alpha"] > .5) & (np.abs(P).sum(-1) > 1e-6), np.linalg.norm(P - np.asarray(cam["matrix"], f4)[:3, 3], axis=-1), f4(1e7))
def masque_eau(E, z=0.0, tol=.02):
    """(h, w) pixels de mer (altitude z)"""
    return ((E["alpha"] > .5) & (np.abs(E["pos"]).sum(-1) > 1e-6) & (np.abs(E["pos"][..., 2] - z) < tol)).astype(f4)
def points(cam, h, w, P, I, D=None, r=.12, tol=1.5, doux=1.0, maxi=60.0):
    """les lampes elles-mêmes : taches rondes de la bonne taille (rayon r en m, jamais moins d'un pixel et demi), énergie juste puis bornée ; D (h, w) distance de la scène pour cacher celles qui sont derrière."""
    P, I = np.atleast_2d(np.asarray(P, float)), np.atleast_2d(np.asarray(I, float)); M = np.asarray(cam["matrix"], float); v = (P - M[:3, 3]) @ M[:3, :3]; kp = cam["fx"] * w; sx, sy = cam.get("shift", (0, 0)); L = np.zeros((h, w, 3), f4); r = np.broadcast_to(r, len(P))
    for k in np.argsort(v[:, 2]):
        z = -v[k, 2]
        if z < .2 or I[k].max() <= 0: continue
        x, y = v[k, 0] / z * kp + (.5 - sx) * w, h / 2 - (v[k, 1] / z * kp - sy * w); q = math.hypot(r[k] / z * kp, .75 * doux * w / 1600); R = int(math.ceil(3 * q)) + 1; x0, x1, y0, y1 = max(0, int(x) - R), min(w, int(x) + R + 2), max(0, int(y) - R), min(h, int(y) + R + 2)
        if x0 >= x1 or y0 >= y1: continue
        Y, X = np.mgrid[y0:y1, x0:x1]; g = np.exp(-(((X + .5 - x) ** 2 + (Y + .5 - y) ** 2) / (q * q)) ** 1.4); d = float(np.linalg.norm(P[k] - M[:3, 3])); e = I[k] / d ** 2 * kp ** 2 / (math.pi * q * q); m = e.max(); e = e * min(1, maxi / m); vis = 1.0 if D is None else (D[y0:y1, x0:x1] > d - tol); L[y0:y1, x0:x1] += (g * vis)[..., None] * e.astype(f4)
    return L
