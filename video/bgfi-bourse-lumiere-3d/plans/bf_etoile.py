"""L'étoile et ses faisceaux, en finition (lumière ajoutée, linéaire). Même dessin et même horloge dans tous les plans.
etoile(h, w, x, y, R, force)            : l'éclat vu de loin, silhouette exacte de l'étoile du logo ; x, y, R en pixels
faisceaux(cam, h, w, src, angle, D)     : les huit faisceaux dans la brume, vus de n'importe où ; D = distance (m) de ce qui est derrière chaque pixel (occultation)"""
import math, sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import bf_commun as K
from finish import cam_rays
f4 = np.float32
def _rayon(th):
    """rayon du polygone de l'étoile dans la direction th (0 = branche du haut, sens horaire)"""
    E = K.ETOILE; a = np.arctan2(E[:, 0], E[:, 1]) % (2 * math.pi); r = np.hypot(E[:, 0], E[:, 1]); o = np.argsort(a); a, r = a[o], r[o]; a, r = np.r_[a, a[0] + 2 * math.pi], np.r_[r, r[0]]; th = th % (2 * math.pi); i = np.clip(np.searchsorted(a, th, "right") - 1, 0, 15)
    a0, a1, r0, r1 = a[i], a[i + 1], r[i], r[i + 1]; return r0 * r1 * np.sin(a1 - a0) / (r0 * np.sin(th - a0) + r1 * np.sin(a1 - th))
_LUT = _rayon(np.arange(4096) / 4096 * 2 * math.pi).astype(f4)
def etoile(h, w, x, y, R, force=1.0, coul=None, rot=0.0, halo=.35, coeur=.045, net=1.6, larg=None):
    """R : longueur (px) des grandes branches. net : plus grand = branches qui s'éteignent plus vite. rot : radians. halo : lueur ronde autour. Rend (h, w, 3) à AJOUTER."""
    c = np.asarray(K.BLANC if coul is None else coul, f4); Y, X = np.mgrid[0:h, 0:w].astype(f4); dx, dy = X - f4(x), Y - f4(y); r = np.sqrt(dx * dx + dy * dy) + 1e-3; th = np.arctan2(dx, -dy) - rot; S = _LUT[((th / (2 * math.pi) * 4096).astype(int)) % 4096] * f4(R)
    corps = np.clip(1 - r / np.maximum(S, 1e-3), 0, 1) ** f4(net)                                              # silhouette du logo, qui s'éteint vers les pointes
    q = np.maximum(r / R, 1e-3); k4 = np.abs(np.cos(2 * th)); fil = np.exp(-(1 - k4 ** 2) * (r / (.010 * R + 1.2)) ** 2 * .25) * np.clip(1 - q / 1.18, 0, 1) ** 2 * .55 * np.where(np.cos(4 * th) > 0, 1, 0)      # fin trait d'optique au milieu des branches
    lueur = np.exp(-(r / (coeur * R)) ** 2) * 6 + halo * (.55 * np.exp(-(r / (.16 * R)) ** 2) + .18 * np.exp(-r / (.38 * R)) + .05 * np.exp(-r / (1.1 * R)))
    return ((corps * 2.2 + fil + lueur) * f4(force))[..., None] * c
def faisceaux(cam, h, w, src, angle, D=None, force=1.0, coul=None, r0=.55, div=.85, portee=1500., air=2600., g=.55, faible=.66, elev=0.0, mur=None, passe=False):
    """force : lumière diffusée (à régler à l'œil, ordre de grandeur 1). r0 : demi-largeur du faisceau au départ (m) ; div : demi-ouverture (degrés) ; portee : le faisceau s'épuise (m) ; air : la brume éteint ce qui est loin de nous (m).
    angle : K.angle(t) + cap de la caméra vu du phare (radians, 0 = nord, vers l'est). Rend (h, w, 3) à AJOUTER avant la courbe.
    passe : True pour un plan où un faisceau balaie la caméra ; ce qui est derrière elle s'éteint alors en douceur (sinon, une ligne nette coupe l'image pendant une ou deux images)."""
    c = np.asarray(K.BLANC if coul is None else coul, f4); d, o = cam_rays(cam, h, w); d = d.astype(np.float64); o = np.asarray(o, float); p = np.asarray(src, float); w0 = o - p; out = np.zeros((h, w)); D_ = np.full((h, w), 1e7) if D is None else np.where(np.isfinite(D) & (D > 0), D, 1e7)
    for k in range(8):
        a_ = angle + k * math.pi / 4; e = math.radians(elev); a = np.array([math.sin(a_) * math.cos(e), math.cos(a_) * math.cos(e), math.sin(e)]); P = 1.0 if k % 2 == 0 else faible ** 2; b = d @ a; d0 = d @ w0; e0 = float(a @ w0); den = np.maximum(1 - b * b, 1e-5)
        s = np.clip((e0 - b * d0) / den, 0, None); u0 = b * s - d0; u = np.maximum(u0, 0); q = w0 + (u0 if passe else u)[..., None] * d - s[..., None] * a; dist2 = (q * q).sum(-1); rho = r0 + s * math.tan(math.radians(div)); L = np.minimum(rho * math.sqrt(math.pi) / np.sqrt(den), 400.)
        hg = (1 - g * g) / (1 + g * g + 2 * g * b) ** 1.5; vis = np.clip((D_ - u) / np.maximum(rho, .5) * .5 + .5, 0, 1); out += P * np.exp(-dist2 / rho ** 2) / (math.pi * rho ** 2) * L * hg * np.exp(-s / portee - u / air) * (vis / (1 + np.exp(np.clip(-2.4 * u0 * np.sqrt(den) / rho, -40, 40))) if passe else vis)
    return (out * force)[..., None].astype(f4) * c
def bord(cam, src, h, w):
    """pixel (x, y) et distance d'un point du monde"""
    M = np.asarray(cam["matrix"], float); v = (np.asarray(src, float) - M[:3, 3]) @ M[:3, :3]; fx = cam["fx"]; sx, sy = cam.get("shift", (0, 0)); z = -v[2]; return ((v[0] / z * fx - sx + .5) * w, h / 2 - (v[1] / z * fx - sy) * w, z)
if __name__ == "__main__":
    import cv2, time; from finish import to_display
    h, w = 670, 1600; O = []
    im = np.zeros((h, w, 3), f4) + np.array((.004, .007, .016), f4); t0 = time.time(); im += etoile(h, w, 330, 330, 260, 1.0) + etoile(h, w, 800, 330, 90, 1.0) + etoile(h, w, 1040, 330, 30, 1.0) + etoile(h, w, 1330, 330, 220, 1.0, rot=.35); print("etoile %.2f s" % ((time.time() - t0) / 4)); O.append(im)
    def cam(p, c, foc, haut=(0, 0, 1)): p, c = np.array(p, float), np.array(c, float); f = (c - p) / np.linalg.norm(c - p); r = np.cross(f, haut); r /= np.linalg.norm(r); u = np.cross(r, f); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = r, u, -f, p; return {"matrix": M.tolist(), "fx": foc / 36, "shift": (0, 0)}
    for p, c, foc, ha, an in (((-38, -62, 3), (6, 0, 24), 28, (0, 0, 1), .35), ((0, 0, 320), (0, 0, 0), 24, (0, 1, 0), 0.0)):
        C = cam(p, c, foc, ha); t0 = time.time(); F = faisceaux(C, h, w, (0, 0, K.H_FEU), an, force=1.0); x, y, z = bord(C, (0, 0, K.H_FEU), h, w); print("faisceaux %.2f s, max %.3f" % (time.time() - t0, F.max()), "etoile a", x, y, z); im = np.zeros((h, w, 3), f4) + np.array((.004, .007, .016), f4) + F + etoile(h, w, x, y, 170 if ha[2] else 60, .8); O.append(im)
    cv2.imwrite(K.RACINE + "/bgfi/t.jpg", (np.concatenate([to_display(i, "AgX - Medium High Contrast", 0.) for i in O], 0)[..., ::-1] * 255).astype(np.uint8), [1, 88])
