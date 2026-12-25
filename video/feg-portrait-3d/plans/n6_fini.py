"""Finition du plan n6 : poussière qui saute des rails à chaque choc (grains placés en 3D, freinés par l'air, pris dans le soleil), halo léger, coins un peu plus sombres, étalonnage chaud/froid."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from finish import *
from reproj import project
import math, numpy as np, cv2, n6_commun as C6
GRAIN = .010
E_ = lambda k, d: float(os.environ.get(k, d))
def _semis():
    """grains de poussière : instant de départ, position, élan, frein, taille, éclat ; semis fixe, donc le même pour toutes les images."""
    r = np.random.default_rng(66); G = []
    for k, tk in enumerate(C6.IMPACTS):
        n, fort = (70, 1.) if k < 8 else (210, 1.5); larg = C6.LARG if k < 8 else C6.T_LARG; h = C6.HAUT if k < 8 else C6.T_HAUT
        for i in range(n):
            s = r.choice([-1, 1]); rail = r.random() < .72
            x = s*(C6.RAIL_INT+r.normal(0, .004)) if rail else r.uniform(-larg/2, larg/2); z = C6.Z[k]+(r.uniform(0, h) if rail else r.normal(0, .002)); y = C6.LEVRE-r.uniform(.001, .006)
            v = np.array([(s*r.normal(.03, .16) if rail else r.normal(0, .12)), -abs(r.normal(.10, .16)), r.normal(.10, .17)])*fort
            G.append([tk+r.uniform(0, .012), x, y, z, *v, r.uniform(.07, .19), r.uniform(.5, 1.15), r.lognormal(-.35, .6), r.uniform(.55, 1.5), r.uniform(0, 6.28)])
    return np.array(G, np.float64)
SEMIS = _semis()
def _place(t):
    """positions des grains à l'instant t et force (0 avant le départ, s'éteint ensuite)."""
    g = SEMIS; s = np.maximum(t-g[:, 0], 0); q = g[:, 7]; d = q*(1-np.exp(-s/q)); P = g[:, 1:4]+g[:, 4:7]*d[:, None]
    P[:, 0] += .010*s+.0035*np.sin(3.1*s+g[:, 11])*np.minimum(s*3, 1); P[:, 2] += -.018*s+.0035*np.sin(2.3*s+2*g[:, 11])*np.minimum(s*3, 1); P[:, 1] -= .006*s
    return P, np.where(t > g[:, 0], np.exp(-(s/g[:, 10])**2)*np.minimum(1, .35+s*8), 0)
def poussiere(rgb, cam, f, force):
    h, w = rgb.shape[:2]; k = w/1600; out = np.zeros((h, w), np.float32); t = C6.sec(f); A, fa = _place(t-.25/C6.IPS); B, fb = _place(t+.25/C6.IPS); on = np.maximum(fa, fb) > .02
    if not on.any(): return rgb
    xa, ya, za = project(A[on].astype(np.float32), cam, h, w); xb, yb, _ = project(B[on].astype(np.float32), cam, h, w); fo = np.maximum(fa, fb)[on]*SEMIS[on, 9]; ta = SEMIS[on, 8]
    for x0, y0, x1, y1, a, s_ in zip(xa, ya, xb, yb, fo, ta):
        if not (-9 < x0 < w+9 and -9 < y0 < h+9): continue
        n = int(min(24, max(1, math.hypot(x1-x0, y1-y0)/(.8*k)))); sg = max(.95*k, .75, s_*1.15*k); R = int(3*sg+1.5)                        # traînée du temps de pose, énergie conservée
        for j in range(n):
            u = (j+.5)/n; cx, cy = x0+(x1-x0)*u, y0+(y1-y0)*u; ix, iy = int(cx), int(cy); X0, X1, Y0, Y1 = max(0, ix-R), min(w, ix+R+1), max(0, iy-R), min(h, iy+R+1)
            if X0 < X1 and Y0 < Y1: gx = np.exp(-(np.arange(X0, X1)-cx)**2/(2*sg*sg)); gy = np.exp(-(np.arange(Y0, Y1)-cy)**2/(2*sg*sg)); out[Y0:Y1, X0:X1] += (a/n*gy[:, None]*gx[None]).astype(np.float32)
    voile = cv2.GaussianBlur(out, (0, 0), 16*k); return rgb+force*(E_("GRAINS", .28)*out+4.*voile)[..., None]*np.float32([1., .86, .66])               # grains, et le nuage fin qui les accompagne
def lettres(rgb, pos, f):
    """les lettres blanches prises dans l'ombre d'une palme passaient au gris au milieu d'un mot : on relève un peu ces gris (l'ombre reste devinable), dans l'emprise des plaques seulement, quand le tableau est posé"""
    k = float(np.clip((f-112)/12., 0, 1)); k = k*k*(3-2*k)*E_("LETTRES", .55)
    if pos is None or k <= 0: return rgb
    x, z = pos[..., 0], pos[..., 2]; m = (np.abs(x) < C6.T_LARG/2-.012) & (z > min(C6.Z)-.002) & (z < max(C6.Z)+C6.T_HAUT-.004) & (pos[..., 1] < C6.LEVRE+.02); L = rgb @ np.float32([.2126, .7152, .0722]); s = rgb.max(-1)/np.maximum(rgb.min(-1), 1e-4)
    m = m & (s < 1.9); g = np.clip((L-.10)/.10, 0, 1)*np.clip((E_("BLANC", .95)-L)/.45, 0, 1)*cv2.GaussianBlur(m.astype(np.float32), (0, 0), .6); return (rgb*(1+k*g)[..., None]).astype(np.float32)
def fini(E, cam, f, d):
    r = poussiere(lettres(E["rgb"], E.get("pos"), f), cam, f, E_("POUSSIERE", .15)); r = bloom(r, .055); r = aberration(vignette(r, .27), .2)
    return to_display(r, exposure=E_("EXPO", -.95))
