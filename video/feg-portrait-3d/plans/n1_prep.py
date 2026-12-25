"""n1_prep.py : taille la muraille du plan n1 (à lancer une fois : venv/bin/python plans/n1_prep.py [dalle,pres,loin,contrefort,passage]).

Chaque morceau de mur est un champ de hauteur vrai (pierres appareillées, joints, bossages, usure, lettres creusées en V) avec sa couleur, calculés
à partir de pierres photographiées (Poly Haven, CC0) : sandstone_blocks_05, large_sandstone_blocks_01, sandstone_blocks_04.
Sortie, dans lib/n1/ : <nom>_h.npy (hauteur en m, pas de maillage), <nom>_coul.png (couleur), <nom>_nor.png (détail fin des normales : R = x, V = z), <nom>.json."""
import os, sys, json, math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import n1_commun as G
cv2.setNumThreads(3)
B3D = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); L = B3D + "/lib/n1"; T = B3D + "/lib/texture"
f32 = np.float32


# ================================================================ bruit en coordonnées du monde (le même quel que soit le pas)
def lisse(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


class Zone:
    """fenêtre rectangulaire du mur : x0..x1, z0..z1, au pas p (m). Ligne 0 = haut."""
    def __init__(s, x0, x1, z0, z1, p):
        s.p = p; s.W, s.H = int(round((x1 - x0) / p)), int(round((z1 - z0) / p)); s.x0, s.x1, s.z0, s.z1 = x0, x0 + s.W * p, z1 - s.H * p, z1
        s.x = (s.x0 + (np.arange(s.W) + .5) * p).astype(f32); s.z = (s.z1 - (np.arange(s.H) + .5) * p).astype(f32)
    def XZ(s): return np.broadcast_to(s.x[None], (s.H, s.W)), np.broadcast_to(s.z[:, None], (s.H, s.W))


def bruit(Z, cx, cz, graine, o=1, gain=.5):
    """bruit lisse 0..1 (valeur, cubique), cellules de cx x cz mètres, o octaves"""
    out = np.zeros((Z.H, Z.W), f32); a, tot = 1.0, 0.0
    for k in range(o):
        ux, uz = cx / 2**k, cz / 2**k
        if ux < Z.p * 1.5 and uz < Z.p * 1.5: break
        nx, nz = int(40 / ux) + 8, int(24 / uz) + 8; r = np.random.default_rng(graine * 100 + k).random((nz, nx)).astype(f32)
        gx = (Z.x + 18) / ux + 3 + .37 * k; gz = (Z.z + 3) / uz + 3 + .61 * k; i0, i1 = int(gx[0]) - 2, int(gx[-1]) + 4; j0, j1 = int(gz[-1]) - 2, int(gz[0]) + 4
        s = r[max(0, j0):j1, max(0, i0):i1]; mx, mz = np.meshgrid((gx - max(0, i0)).astype(f32), (gz - max(0, j0)).astype(f32))
        out += a * cv2.remap(s, mx, mz, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT); tot += a; a *= gain
    v = out / tot; return np.clip((v - .5) * (1.0 + .25 * (o - 1)) + .5, 0, 1)


# ================================================================ pierres photographiées
class Photo:
    def __init__(s, nom, larg, relief, rects, teinte=(1, 1, 1)):
        d = "%s/%s/%s_" % (T, nom, nom); s.larg, s.relief, s.rects = larg, relief, np.array(rects, float); s.niv = []
        c = (cv2.imread(d + "diff_2k.jpg")[..., ::-1].astype(f32) / 255) ** 2.2 * np.array(teinte, f32); h = cv2.GaussianBlur(cv2.imread(d + "disp_2k.jpg", 0).astype(f32) / 255, (0, 0), 1.2) * relief; n = cv2.imread(d + "nor_gl_2k.jpg")[..., ::-1].astype(f32) / 127.5 - 1
        im = np.concatenate([c, h[..., None], n[..., :2]], -1)
        while im.shape[0] >= 256: s.niv.append(im); im = cv2.resize(im, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)
    def lire(s, u, v, p):
        """u, v : coordonnées 0..1 de la photo (v vers le bas), p : pas voulu en m → couleur 3, hauteur 1, normale 2"""
        k = int(np.clip(round(math.log2(max(1e-6, p / (s.larg / s.niv[0].shape[0])))), 0, len(s.niv) - 1)); im = s.niv[k]; n = im.shape[0]
        return cv2.remap(im[..., :3], (u * n - .5).astype(f32), (v * n - .5).astype(f32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP), cv2.remap(im[..., 3:], (u * n - .5).astype(f32), (v * n - .5).astype(f32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)


SB5 = [(.026, .018, .228, .160), (.234, .018, .409, .160), (.415, .018, .641, .160), (.647, .018, .849, .160), (.300, .171, .760, .314), (.773, .172, .972, .314), (.004, .172, .292, .314), (.139, .325, .314, .469), (.320, .325, .495, .469), (.501, .325, .668, .469), (.674, .325, .918, .469),
       (.131, .481, .348, .624), (.434, .481, .623, .624), (.629, .481, .900, .624), (.018, .633, .194, .741), (.202, .633, .405, .741), (.413, .633, .572, .741), (.579, .633, .735, .741), (.741, .633, .998, .741), (.124, .751, .342, .854), (.419, .751, .809, .854), (.816, .751, .998, .854), (.004, .865, .170, .996), (.176, .865, .498, .996), (.505, .865, .723, .996), (.729, .865, .895, .996)]
LS1 = [(.004, .074, .256, .308), (.264, .074, .574, .308), (.582, .074, .889, .308), (.004, .318, .197, .560), (.207, .318, .500, .560), (.510, .318, .836, .560), (.004, .578, .286, .818), (.440, .578, .921, .818), (.135, .830, .513, 1.060), (.523, .830, .718, 1.060), (.727, .830, .996, 1.060)]
_ph = {}
def photo(k):
    if k not in _ph: _ph[k] = {"A": lambda: Photo("sandstone_blocks_05", 3.0, .072, SB5, (.93, .94, .97)), "B": lambda: Photo("large_sandstone_blocks_01", 3.0, .060, LS1, (1.22, 1.17, 1.20)), "C": lambda: Photo("sandstone_blocks_04", 3.0, .024, [(.32, .59, .76, .845)], (.80, .86, .96))}[k]()
    return _ph[k]


# ================================================================ appareil : rangs et pierres
def rangs(z0, z1, h=(.37, .50), graine=1):
    r = np.random.default_rng(graine); z = [z0]
    while z[-1] < z1 - .001: z.append(z[-1] + r.uniform(*h))
    k = (z1 - z0) / (z[-1] - z0); return [z0 + (q - z0) * k for q in z]


def pierres(zs, x0, x1, l=(.55, 1.22), graine=2):
    """[(xa, xb, za, zb)] : joints montants décalés d'un rang à l'autre"""
    r = np.random.default_rng(graine); out, avant = [], []
    for za, zb in zip(zs, zs[1:]):
        for _ in range(12):
            x = [x0 - r.uniform(0, .5)]
            while x[-1] < x1: x.append(x[-1] + r.uniform(*l))
            j = x[1:-1]
            if not avant or not j or min(abs(a - b) for a in j for b in avant) > .07: break
        avant = j; out += [(a, b, za, zb) for a, b in zip(x, x[1:])]
    return out


def arete(e, n, r0=.012, r1=.030):
    """profil d'une arête usée : 0 au bord du bloc (e = 0), 1 à l'intérieur ; e en mètres, n : bruit d'usure 0..1"""
    r = r0 + (r1 - r0) * n ** 2; t = np.clip(e / r, 0, 1); return np.sqrt(np.clip(1 - (1 - t) ** 2, 0, 1))


class Mur:
    """champ composé : hauteur h (m, vers nous), couleur c (linéaire), normale fine n, joint j (0..1), par bloc"""
    def __init__(s, Z, fond=-.034):
        s.Z = Z; s.h = np.full((Z.H, Z.W), fond, f32); s.c = np.empty((Z.H, Z.W, 3), f32); s.c[:] = (.105, .086, .066); s.n = np.zeros((Z.H, Z.W, 2), f32); s.j = np.ones((Z.H, Z.W), f32)
        g = bruit(Z, .02, .02, 77, 2); s.h += (g - .5) * .012; s.c *= (.75 + .5 * g)[..., None]; s.us = bruit(Z, .11, .11, 31, 3); s.gros = bruit(Z, .035, .035, 32, 2)
    def bloc(s, r, xa, xb, za, zb, ph, saillie, tilt=(0, 0), relief=1.0, joint=.0075, ton=1.0, prof=.034, arr=(.010, .030), pas=None):
        Z = s.Z; i0, i1 = max(0, int((xa - Z.x0) / Z.p) - 1), min(Z.W, int((xb - Z.x0) / Z.p) + 2); j0, j1 = max(0, int((Z.z1 - zb) / Z.p) - 1), min(Z.H, int((Z.z1 - za) / Z.p) + 2)
        if i1 <= i0 or j1 <= j0: return
        X, Y = np.meshgrid(Z.x[i0:i1], Z.z[j0:j1]); w, hh = xb - xa, zb - za; P = photo(ph); R_ = P.rects; dim = (R_[:, 2:] - R_[:, :2]) * P.larg
        cout = np.abs(np.log(dim[:, 0] / dim[:, 1]) - math.log(w / hh)) + .35 * np.abs(np.log(dim[:, 1] / hh)) + r.random(len(R_)) * .55; q = R_[cout.argmin()]
        a, b = (X - xa) / w, (zb - Y) / hh; mi = r.random() < .5; a_ = 1 - a if mi else a; m = .012
        u, v = q[0] + (m + a_ * (1 - 2 * m)) * (q[2] - q[0]), q[1] + (m + b * (1 - 2 * m)) * (q[3] - q[1])
        c, d = P.lire(u, v, pas or Z.p); hp = d[..., 0]; ref = np.median(hp); hp = (hp - ref) * relief; nn = d[..., 1:].copy()
        if mi: nn[..., 0] *= -1
        us, gr = s.us[j0:j1, i0:i1], s.gros[j0:j1, i0:i1]; ond = (us - .5) * .018 + (gr - .5) * .007                       # bord du bloc irrégulier
        e = np.minimum(np.minimum(X - xa, xb - X), np.minimum(Y - za, zb - Y)) - joint + ond * .55; coin = np.minimum(np.minimum(X - xa, xb - X), 9) + np.minimum(Y - za, zb - Y); e = np.minimum(e, (coin - .012 - .05 * us ** 3) * .72)          # coins abattus
        k = arete(e, us, *arr); k[e <= 0] = 0; H = saillie + (a - .5) * w * tilt[0] + (b - .5) * hh * tilt[1] + hp
        new = np.where(e > 0, -prof + (H + prof) * k, -9); dedans = (e > -.001) & (new > s.h[j0:j1, i0:i1]); g = dedans[..., None]
        s.h[j0:j1, i0:i1] = np.where(dedans, new, s.h[j0:j1, i0:i1]); sale = (.55 + .45 * lisse(e, 0, .022))[..., None]
        s.c[j0:j1, i0:i1] = np.where(g, c * ton * sale, s.c[j0:j1, i0:i1]); s.n[j0:j1, i0:i1] = np.where(g, nn, s.n[j0:j1, i0:i1]); s.j[j0:j1, i0:i1] = np.where(dedans, 1 - lisse(e, 0, .016), s.j[j0:j1, i0:i1])
    def appareil(s, B, graine=5, vieux=.24, saillie=.0, relief=1.0, var=.17, ph=None, **kw):
        r = np.random.default_rng(graine)
        for xa, xb, za, zb in B:
            t = (r.random() < vieux); q = r.random(9); rr = np.random.default_rng(int(q[0] * 1e9))
            s.bloc(rr, xa, xb, za, zb, ph or ("B" if t else "A"), saillie + (q[1] - .5) * .026, ((q[2] - .5) * .022, (q[3] - .5) * .03), relief, ton=np.array([1, 1 + (q[4] - .5) * .05, 1 + (q[4] - .5) * .12], f32) * (1 + (q[5] - .5) * 2 * var), **kw)
    def tordre(s, amp=.010):
        """les rangs ondulent : rien n'est tiré au cordeau"""
        Z = s.Z; X, Y = np.meshgrid(np.arange(Z.W, dtype=f32), np.arange(Z.H, dtype=f32)); X += (bruit(Z, .9, .7, 11, 2) - .5) * 2 * amp / Z.p + (bruit(Z, .16, .16, 13, 1) - .5) * .6 * amp / Z.p; Y += (bruit(Z, 1.3, .8, 12, 2) - .5) * 2.4 * amp / Z.p + (bruit(Z, .14, .14, 14, 1) - .5) * .6 * amp / Z.p
        g = lambda q: cv2.remap(q, X, Y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); s.h, s.c, s.n, s.j = g(s.h), g(s.c), g(s.n), g(s.j)
    def poser(s, M, m):
        """superpose un autre Mur de même fenêtre là où m > .5"""
        g = m > .5; s.h[g], s.c[g], s.n[g], s.j[g] = M.h[g], M.c[g], M.n[g], M.j[g]


# ================================================================ temps qui passe : coulures, mousse, lichens, poussière
def vieillir(M, graine=1, base=True, sources=(), mousse=1.0, coul=1.0, bas=0.0, lichen=1.0, patine=1.0):
    """sources : [(z du départ, longueur, force)] : lignes d'où l'eau coule (corniche, haut de la pierre gravée)"""
    Z = M.Z; X, Y = Z.XZ(); g = graine * 10; c = M.c
    cav = M.h - cv2.GaussianBlur(M.h, (0, 0), .030 / Z.p); cav = np.clip(cav / .012, -1, 1); c *= (1 + .18 * np.clip(cav, 0, 1) - .46 * np.clip(-cav, 0, 1))[..., None]                         # arêtes frottées, creux encrassés
    # patine : grandes plages gris-brun où la pierre a perdu sa couleur, plages ocre
    t1 = bruit(Z, 2.6, 1.9, g + 1, 5, .55); t2 = bruit(Z, 1.5, 1.1, g + 2, 4); fin = bruit(Z, .030, .030, g + 11, 3, .6); pa = lisse(t1 + .22 * (fin - .5), .36, .66) * patine; gris = (c @ np.array([.30, .50, .20], f32))[..., None] * np.array([1.06, 1.0, .88], f32)
    c += (gris * .74 - c) * (pa * .72)[..., None]; k = lisse(t2 + .12 * (fin - .5), .56, .74)[..., None] * .5; c *= 1 - k * (1 - np.array([.95, .80, .60], f32))
    # coulures noires : chaque filet a sa longueur
    f1 = bruit(Z, .34, 6.0, g + 3, 3, .6); f2 = bruit(Z, .060, 3.0, g + 4, 2); fil = lisse(.66 * f1 + .34 * f2 + .06 * (fin - .5), .47, .68); lgx = .35 + 1.5 * bruit(Z, .24, 90, g + 7, 2) ** 1.5; eau = np.full_like(X, .26) * lisse(bruit(Z, 3.2, 4.0, g + 5, 2), .45, .70)
    for z, lon, fo in sources: d = z - Y; eau = np.maximum(eau, np.where(d > -.02, fo * np.exp(-(np.maximum(d, 0) / (lon * lgx)) ** 1.5), 0) * (.25 + .75 * lisse(bruit(Z, 1.1, 50, g + 6 + int(z * 7) % 50, 2), .30, .62)))
    co = np.clip(fil * eau * 1.45 * coul * (.72 + .56 * fin), 0, .90)[..., None]; c *= 1 - co * (1 - np.array([.17, .160, .148], f32))
    # lichens : taches rondes, claires ou orangées, par colonies
    if lichen:
        l1 = bruit(Z, .085, .085, g + 8, 4, .62); col = lisse(bruit(Z, .85, .70, g + 12, 3), .50, .72); li = lisse(l1 + .26 * col, .80, .86) * (1 - .8 * co[..., 0]) * lichen; te = (bruit(Z, 1.9, 1.6, g + 13, 2) > .60)[..., None]; teinte = np.where(te, np.array([.36, .215, .060], f32), np.array([.36, .355, .29], f32)) * (.75 + .5 * fin)[..., None]; c += (teinte - c) * (li * .62)[..., None]
    # mousse : dans les joints et sur les lèvres des pierres, en coussins ; presque jamais au milieu d'une face
    hum = np.clip(.10 + .9 * np.exp(-np.maximum(Y - bas, 0) / 1.0) * base + .7 * eau, 0, 1); mo = bruit(Z, .55, .42, g + 9, 5, .62); gr = bruit(Z, .016, .016, g + 10, 2); jj = np.maximum(M.j, lisse(-cav, .35, 1) * .7); mj = lisse(mo + .50 * jj + .16 * hum + .16 * (gr - .5), .93, 1.10) * mousse
    vert = (np.array([.060, .066, .022], f32) + np.array([.035, .030, .004], f32) * lisse(t2, .4, .7)[..., None]) * (.35 + 1.25 * gr)[..., None]; c += (vert - c) * (mj * .88)[..., None]; M.h += mj * (.003 + .009 * gr) * (Z.p < .02)
    if base: p = np.exp(-np.maximum(Y - bas, 0) / .55) * (.55 + .7 * mo); c *= 1 - np.clip(p, 0, .75)[..., None] * (1 - np.array([.40, .36, .30], f32))                                           # pied de mur noirci par la terre
    if base:                                                                                                                  # latérite : la pluie éclabousse le premier mètre du mur
        d = np.maximum(Y - max(bas, G.ZP), 0); e1 = bruit(Z, .50, .30, g + 14, 4, .6); e2 = bruit(Z, .040, .034, g + 15, 3, .6); e3 = bruit(Z, 1.9, .9, g + 16, 2)
        la = np.clip(np.exp(-(d / (.26 + .40 * e3)) ** 1.5) * (.30 + 1.0 * e1), 0, 1); ec = lisse(e2 + .50 * np.exp(-d / .45) - .22 * (1 - e1), .74, .88) * (1 - lisse(d, .9, 1.35)); k = np.clip(.74 * la * (.6 + .6 * fin) + .58 * ec, 0, .86)[..., None]; c += (np.array([.275, .098, .040], f32) * (.65 + .7 * fin)[..., None] - c) * k
    M.mousse = mj; return M


def sauver(nom, M, pas, k=1.0):
    """maillage au pas `pas` ; ce qui est plus fin que lui passe dans la carte de normales"""
    Z = M.Z; q = int(round(pas / Z.p)); nx, nz = Z.W // q + 1, Z.H // q + 1
    pad = cv2.copyMakeBorder(cv2.GaussianBlur(M.h, (0, 0), .42 * q) if q > 1 else M.h, q, q, q, q, cv2.BORDER_REPLICATE)
    gx, gz = np.meshgrid(np.arange(nx) * q - .5 + q, np.arange(nz) * q - .5 + q); h = cv2.remap(pad, gx.astype(f32), gz.astype(f32), cv2.INTER_LINEAR)                                        # sommets aux coins des cases
    ecrire = lambda suf, im: (cv2.imwrite("%s/%s_%s_.png" % (L, nom, suf), im), os.replace("%s/%s_%s_.png" % (L, nom, suf), "%s/%s_%s.png" % (L, nom, suf)))
    np.save("%s/%s_h_.npy" % (L, nom), h.astype(f32)); os.replace("%s/%s_h_.npy" % (L, nom), "%s/%s_h.npy" % (L, nom)); up = cv2.remap(h, *(m.astype(f32) for m in np.meshgrid((np.arange(Z.W) + .5) / q, (np.arange(Z.H) + .5) / q)), cv2.INTER_LINEAR); res = cv2.GaussianBlur(M.h - up, (0, 0), .7)
    dx = cv2.Sobel(res, cv2.CV_32F, 1, 0, scale=1 / 8) / Z.p; dz = -cv2.Sobel(res, cv2.CV_32F, 0, 1, scale=1 / 8) / Z.p; s = max(1.0, .9 * q); f = lambda a: a - cv2.GaussianBlur(a, (0, 0), s * 1.6)
    N = np.stack([-dx * .8 + f(M.n[..., 0]) * k, -dz * .8 + f(M.n[..., 1]) * k], -1); N = np.clip(N, -.9, .9)
    ecrire("nor", np.dstack([(np.sqrt(np.clip(1 - (N ** 2).sum(-1), .02, 1)) * 127 + 128).astype(np.uint8), (N[..., 1] * 127 + 128).astype(np.uint8), (N[..., 0] * 127 + 128).astype(np.uint8)]))
    ecrire("coul", (np.clip(M.c, 0, 1) ** (1 / 2.2) * 255 + .5).astype(np.uint8)[..., ::-1])
    json.dump(dict(x0=Z.x0, x1=Z.x1, z0=Z.z0, z1=Z.z1, pas=pas, nx=nx, nz=nz), open("%s/%s.json" % (L, nom), "w")); print(nom, "image", Z.W, Z.H, "maillage", nx, nz, "hauteur %.3f..%.3f" % (h.min(), h.max()), "couleur", np.round(M.c.reshape(-1, 3)[::97].mean(0), 3), flush=True)


# ================================================================ la muraille
R, ZS = G.R, G.ZS
DX0, DX1, DZ0, DZ1 = G.DALLE
RANGS = rangs(0, DZ0, (.45, .60), 3) + rangs(DZ0, DZ1, (.46, .56), 4)[1:] + rangs(DZ1, G.HAUT, (.42, .56), 6)[1:]


def muraille(Z):
    M = Mur(Z); M.appareil(pierres(RANGS, -16.2, 16.2, (.72, 1.60), graine=21), graine=22); M.tordre()
    X, Y = Z.XZ(); rr = np.hypot(X, Y - ZS)
    # montants : longues et courtes en alternance
    if Z.z0 < ZS:
        J = Mur(Z); zj = [z for z in RANGS if z < ZS - .15] + [ZS]; rj = np.random.default_rng(41)
        for i, (a, b) in enumerate(zip(zj, zj[1:])):
            for s in (-1, 1): w = (.58, .92)[(i + (s > 0)) % 2] + rj.uniform(-.05, .05); xa, xb = (R, R + w) if s > 0 else (-R - w, -R); J.appareil([(xa - (.02 if s > 0 else 0), xb + (.02 if s < 0 else 0), a, b)], graine=500 + i * 2 + s, vieux=.15, saillie=.030, relief=.62, ph="A", arr=(.012, .034)); M.poser(J, ((X > xa) & (X < xb) & (Y > a) & (Y < b)).astype(f32) * (np.abs(X) > R))
    # anneau de claveaux : bande droite dépliée, puis enroulée
    if Z.z1 > ZS and Z.z0 < ZS + R + 1:
        N, rm = 21, R + G.ANN / 2; U = Zone(0, math.pi * rm, -.02, G.ANN + .02, Z.p); A = Mur(U); r = np.random.default_rng(43); w = r.uniform(.90, 1.10, N); w[N // 2] = 1.12; e = np.r_[0, np.cumsum(w)] / w.sum() * math.pi * rm
        A.appareil([(a, b, -.02, G.ANN) for a, b in zip(e, e[1:])], graine=44, vieux=.12, saillie=.034, relief=.60, ph="A", arr=(.012, .036)); an = np.arctan2(Y - ZS, -X); u = ((an * rm - U.x0) / U.p - .5).astype(f32); v = ((U.z1 - (rr - R)) / U.p - .5).astype(f32); g = lambda q: cv2.remap(q, u, v, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        A2 = Mur(Z); A2.h, A2.c, A2.j = g(A.h), g(A.c), g(A.j); n = g(A.n); ca, sa = np.sin(an), np.cos(an); A2.n = np.stack([n[..., 0] * ca - n[..., 1] * sa, n[..., 0] * sa + n[..., 1] * ca], -1).astype(f32); M.poser(A2, ((rr < R + G.ANN) & (rr > R - .03) & (Y > ZS)).astype(f32))
    d = np.where(Y > ZS, rr - R, np.abs(X) - R); M.h -= (.055 * np.clip(1 - d / (.020 + .030 * M.us), 0, 1) ** 2).astype(f32) * (d > -.05)                                                    # arête de l'ouverture, usée
    return M


def sources(): return [(G.CORDON[0], 1.9, 1.0), (DZ0, 1.3, .80), (5.2, 2.6, .45)]


def zone_mur(nom, x0, x1, z0, z1, p, pas):
    M = muraille(Zone(x0, x1, z0, z1, p)); X, Y = M.Z.XZ(); trou = ((X > DX0) & (X < DX1) & (Y > DZ0) & (Y < DZ1)); M.h[trou] = -.05
    vieillir(M, 1, True, sources(), bas=0.0); sauver(nom, M, pas)


# ================================================================ la pierre gravée
def lettres(txt, cap, long_, graisse, p, prof=.20):
    """capitales d'inscription espacées à l'œil : même blanc entre deux lettres voisines. → masque lissé (1 = creux), positions [(lettre, x0, x1)]"""
    s = 4; em = 1000; F = ImageFont.truetype(L + "/police/cinzel.ttf", em); F.set_variation_by_axes([graisse]); hb = F.getbbox("H", anchor="ls"); ch = -hb[1]; k = cap / ch                         # hauteur d'un H = cap
    G_ = []
    for c in txt:
        if c == " ": G_.append(None); continue
        b = F.getbbox(c, anchor="ls"); im = Image.new("L", (b[2] - b[0] + 4, int(1.4 * ch)), 0); ImageDraw.Draw(im).text((2 - b[0], int(1.2 * ch)), c, font=F, fill=255, anchor="ls"); a = np.asarray(im, f32) / 255; G_.append(a)
    def profil(a, cote):
        q = a[int(.2 * ch):int(1.2 * ch)] > .5; idx = np.argmax(q if cote < 0 else q[:, ::-1], 1).astype(float); idx[~q.any(1)] = 1e9; return np.minimum(idx - 2, prof * ch)
    pos, blanc = [], []; x = 0.0
    for i, a in enumerate(G_):                                                                                                # blanc optique : aire moyenne entre les deux contours, plafonnée
        if a is None: pos.append(None); continue
        j = i - 1
        if j >= 0 and G_[j] is not None: blanc.append((i, .5 * (profil(G_[j], 1) + profil(a, -1)).mean() * 1.35))
        pos.append(a.shape[1] - 4)
    larg = sum(q for q in pos if q); nb = len(blanc); aire = sum(q for _, q in blanc); mot = txt.count(" "); obj = long_ / k; air = (obj - larg + aire) / (nb + 2.35 * mot); X = []; x = 0.0; bl = dict(blanc)
    for i, a in enumerate(G_):
        if a is None: x += 2.35 * air; continue
        if i in bl: x += max(air - bl[i], .05 * ch)
        X.append((txt[i], x, a)); x += a.shape[1] - 4
    W = x; out = []
    for c, q, a in X: out.append((c, (q - W / 2) * k, a, k))
    return out, W * k, air / ch


def dalle(p=.0015, pas=.0045):
    Z = Zone(DX0, DX1, DZ0, DZ1, p); M = Mur(Z, -.036); X, Y = Z.XZ(); r = np.random.default_rng(71)
    # --- tracé des lettres
    T_ = np.zeros((Z.H, Z.W), f32); infos = {}
    for lig, (txt, (z, cap), lon, gr) in enumerate((("COLAS GABON", G.LIG1, G.LARG1, 640),)):
        P, w, air = lettres(txt, cap, lon, gr, p); print("  %s : %.2f m, blanc %.2f capitale" % (txt, w, air)); infos[txt] = [(c, x0, x0 + (a.shape[1] - 4) * k) for c, x0, a, k in P]
        for c, x0, a, k in P:
            ch = a.shape[0] / 1.4; dy, dx, rot = r.normal(0, .0022), r.normal(0, .0020), r.normal(0, .0016); xm = x0 + a.shape[1] * k / 2                                                            # la main du graveur
            u = ((X - x0 - dx + (Y - z) * rot) / k + 2 - .5).astype(f32); v = (1.2 * ch - (Y - z - dy - (X - xm) * rot) / k - .5).astype(f32); b = cv2.GaussianBlur(a, (0, 0), .35 * p / k) if p / k > 1 else a
            T_ = np.maximum(T_, cv2.remap(b, u, v, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0))
    # --- joint entre les deux pierres : dans le blanc entre les mots
    A = infos["COLAS GABON"]; k = [c for c, _, _ in A].index("S"); g0, g1 = A[k][2], A[k + 1][1]; xj = g0 + (g1 - g0) * .54; print("  joint x = %.3f (blanc %.3f..%.3f)" % (xj, g0, g1))
    json.dump(dict(lettres=infos, joint=xj), open(L + "/inscription.json", "w"))
    # --- la pierre elle-même : photo recousue par plaques aux contours irréguliers
    P = photo("C"); q = P.rects[0]; e = 1.22; cw, chh = (q[2] - q[0]) * P.larg * e, (q[3] - q[1]) * P.larg * e; col = np.zeros((Z.H, Z.W, 3), f32); hau = np.zeros((Z.H, Z.W), f32); nor = np.zeros((Z.H, Z.W, 2), f32); poids = np.full((Z.H, Z.W), -9.0, f32); k = 0; bq = bruit(Z, .22, .22, 300, 3)
    for cx in np.arange(DX0 - .1, DX1 + .5, .52):
        for cz in np.arange(DZ0 + .05, DZ1 + .3, .37):
            k += 1; ox, oz = cx + r.uniform(-.12, .12), cz + r.uniform(-.1, .1); fx, fz = r.random() < .5, r.random() < .5; ton = 1 + r.normal(0, .05); i0, i1 = max(0, int((ox - cw / 2 - Z.x0) / p)), min(Z.W, int((ox + cw / 2 - Z.x0) / p)); j0, j1 = max(0, int((Z.z1 - oz - chh / 2) / p)), min(Z.H, int((Z.z1 - oz + chh / 2) / p))
            if i1 - i0 < 4 or j1 - j0 < 4: continue
            F_ = (slice(j0, j1), slice(i0, i1)); Xf, Yf = X[F_], Y[F_]; m = np.maximum(np.abs(Xf - ox) / (cw / 2), np.abs(Yf - oz) / (chh / 2)); w = 1 - m - 1.6 * lisse(m, .72, .985) + (np.roll(bq, (k * 97 % 700, k * 211 % 3000), (0, 1))[F_] - .5) * .8; a, b = (Xf - ox) / cw + .5, .5 - (Yf - oz) / chh; a = 1 - a if fx else a; b = 1 - b if fz else b
            c, d = P.lire(q[0] + a * (q[2] - q[0]), q[1] + b * (q[3] - q[1]), p); d = d.copy(); d[..., 1] *= -1 if fx else 1; d[..., 2] *= -1 if fz else 1; t = (lisse(w - poids[F_], -.05, .05) * (m < .985)).astype(f32); t_ = t[..., None]
            col[F_] += (c * ton - col[F_]) * t_; hau[F_] += ((d[..., 0] - np.median(d[..., 0])) - hau[F_]) * t; nor[F_] += (d[..., 1:] - nor[F_]) * t_; poids[F_] = np.maximum(poids[F_], np.where(m < .985, w, -9))
    tail = np.sin((X * .80 + Y * .60 + (bruit(Z, .9, .7, 81, 1) - .5) * .06) * 2 * math.pi / .019 + 2.2 * bruit(Z, .10, .10, 79, 2)) * .00034 * lisse(bruit(Z, .42, .30, 82, 3), .52, .70)                                              # traces du ciseau
    hs = .022 + hau * .85 + (bruit(Z, .9, .5, 83, 3) - .5) * .012 + tail
    # --- lettres creusées en V, arêtes adoucies, éclats
    n1, n2 = bruit(Z, .045, .045, 84, 3), bruit(Z, .16, .12, 85, 3); D = cv2.distanceTransform((T_ > .5).astype(np.uint8), cv2.DIST_L2, 5) * p - cv2.distanceTransform((T_ <= .5).astype(np.uint8), cv2.DIST_L2, 5) * p; D = cv2.GaussianBlur(D, (0, 0), 1.0) + (n1 - .5) * .0045 + (n2 - .5) * .003
    V = np.minimum(np.maximum(D, 0) * 1.02, .046); bord = .0035 * np.exp(-(D / .006) ** 2)                                # arête de la gravure adoucie
    V = V + bord; V -= lisse(n2, .55, .75) * .010 * lisse(V, .018, .036)                                                      # terre et mousse au fond
    ecl = np.zeros_like(hs); by, bx = np.nonzero(np.abs(D) < p); sel = r.choice(len(by), 170, replace=False)
    def eclat(i, j, ra, pr):
        k = int(ra / p * 1.6) + 2; a0, a1, b0, b1 = max(0, j - k), min(Z.H, j + k), max(0, i - k), min(Z.W, i + k); xx, yy = np.meshgrid(np.arange(b0, b1) - i, np.arange(a0, a1) - j); an = r.uniform(0, 6.3); u, v = (xx * math.cos(an) + yy * math.sin(an)) * p / ra, (yy * math.cos(an) - xx * math.sin(an)) * p / ra / r.uniform(.45, .9)
        s = np.sqrt(u * u + v * v) + (n1[a0:a1, b0:b1] - .5) * .9; ecl[a0:a1, b0:b1] = np.maximum(ecl[a0:a1, b0:b1], pr * np.clip(1 - s, 0, 1) ** .6 * (1 + .5 * u))
    for i in sel: ra = math.exp(r.uniform(math.log(.007), math.log(.030))); eclat(bx[i], by[i], ra, ra * r.uniform(.16, .34))
    for n_, fx, fz, ra in ((2, .10, .02, .060), (6, .93, .03, .052), (7, .86, .30, .070), (4, .12, .22, .046)):              # arêtes ébréchées : pied du L, pied du A, panse du B, S
        x_, z_ = A[n_][1] + (A[n_][2] - A[n_][1]) * fx, G.LIG1[0] + G.LIG1[1] * fz; q_ = np.argmin(np.hypot(bx - (x_ - Z.x0) / p, by - (Z.z1 - z_) / p)); eclat(bx[q_], by[q_], ra, ra * .30); eclat(bx[q_] + int(ra * .7 / p), by[q_] - int(ra * .3 / p), ra * .55, ra * .16)
    for _ in range(150): eclat(int(r.integers(0, Z.W)), int(r.integers(0, Z.H)), math.exp(r.uniform(math.log(.006), math.log(.030))), r.uniform(.001, .005))
    h = hs - V - ecl * (1 - .7 * lisse(V, .01, .03))
    # --- bords : deux pierres, arêtes écornées
    us = bruit(Z, .12, .12, 86, 3); ond = (us - .5) * .020 + (n1 - .5) * .008; ee = np.minimum(np.minimum(X - DX0, DX1 - X), np.minimum(Y - DZ0, DZ1 - Y)) - .008 + ond; ej = np.abs(X - xj + (bruit(Z, .02, .3, 87, 2) - .5) * .008) - .0028 + (n1 - .5) * .004; e_ = np.minimum(ee, ej * 1.0)
    for _ in range(15):                                                                                                       # gros éclats sur les arêtes
        cote = r.integers(0, 4); x_, z_ = (r.uniform(DX0, DX1), (DZ0, DZ1)[cote]) if cote < 2 else ((DX0, DX1)[cote - 2], r.uniform(DZ0, DZ1)); ra = r.uniform(.025, .075); i, j, k = int((x_ - Z.x0) / p), int((Z.z1 - z_) / p), int(ra * 2.6 / p); F_ = (slice(max(0, j - k), min(Z.H, j + k)), slice(max(0, i - k), min(Z.W, i + k)))
        d = np.hypot(X[F_] - x_, (Y[F_] - z_) * r.uniform(1.4, 2.6)) + (n2[F_] - .5) * .14 + (n1[F_] - .5) * .05; e_[F_] = np.minimum(e_[F_], np.where(d < ra * 2, (d - ra) * .8, 9))
    kk = arete(e_, us, .010, .024); kk[e_ <= 0] = 0; h = -.036 + (h + .036) * kk + (1 - (e_ > 0)) * 0; M.h = h.astype(f32); M.n = nor * (1 - .6 * lisse(V, .004, .02))[..., None]; M.j = (1 - lisse(ee, 0, .014)).astype(f32); M.c = col
    M.c *= (.60 + .40 * lisse(e_, 0, .02))[..., None]; frais = np.clip(ecl / .004, 0, 1) * lisse(n2, .35, .6); M.c *= (1 + .16 * frais)[..., None]
    # --- lichens et noirs empruntés à une vieille pierre photographiée, surtout en haut et aux bouts
    B2 = photo("B"); c2, d2 = B2.lire(.21 + (X - DX0) / 3.0 * .9 % 1.0, .10 + (DZ1 - Y) / 3.0 * .9, p); m = lisse(bruit(Z, .75, .5, 88, 5, .6) + .16 * lisse(Y, DZ1 - .45, DZ1) + .10 * lisse(np.abs(X), 3.9, 4.8) - .10 * lisse(np.abs(D), .10, .0), .62, .78) * .62; M.c += (c2 * .95 - M.c) * m[..., None]
    # --- crasse dans les lettres, coulures sous les lettres et sous le bord haut
    fond = lisse(V, .004, .030); M.c *= (1 - fond * (.46 + .22 * n2))[..., None] * (1 - fond[..., None] * (1 - np.array([1.0, .97, .90], f32))); ins = (D > .004).astype(f32); dr = np.zeros_like(ins); a = np.zeros(Z.W, f32); de = math.exp(-p / .16); bas = np.clip(ins - np.roll(ins, -1, 0), 0, 1)
    for j in range(Z.H): a = np.maximum(a * de, bas[j]); dr[j] = a
    f1 = bruit(Z, .035, 1.2, 89, 3, .6); f0 = bruit(Z, .16, 1.6, 90, 2); dr = cv2.GaussianBlur(dr, (0, 0), 2.0) * lisse(.6 * f1 + .4 * f0, .47, .66) * (1 - ins); M.c *= 1 - np.clip(dr * .62, 0, .62)[..., None] * (1 - np.array([.30, .27, .23], f32))
    M.fond = fond; vieillir(M, 1, False, [(DZ1 + .03, .78, .95)], mousse=.55, coul=1.0, lichen=.75, patine=1.0)
    mv = lisse(bruit(Z, .10, .08, 91, 4) + .30 * lisse(V, .012, .034), .70, .84) * lisse(V, .006, .02) * (lisse(bruit(Z, 1.1, .5, 92, 2), .35, .62)); M.c += (np.array([.052, .066, .020], f32) * (.6 + .8 * n1)[..., None] - M.c) * (mv * .75)[..., None]; M.h += (mv * .003).astype(f32)
    sauver("dalle", M, pas, k=1.0)


# ================================================================ contreforts (développé : flanc gauche, face, flanc droit) et ébrasement
def contrefort(nom, graine):
    w = G.CF_P + G.CF_L + G.CF_P; Z = Zone(0, w, 0, 7.6, .005); M = Mur(Z); zr = rangs(0, 7.6, (.40, .54), graine); r = np.random.default_rng(graine); B = []
    for i, (a, b) in enumerate(zip(zr, zr[1:])):                                                                              # chaînes d'angle : une pierre tourne chaque coin, alternée
        c1, c2 = G.CF_P, G.CF_P + G.CF_L; l, s = (.62, .40) if i % 2 else (.38, .66); x = [0 - .1, r.uniform(.25, .6), c1 - l, c1 + s] + [c1 + s + (G.CF_L - s - s) * r.uniform(.38, .62)] + [c2 - s, c2 + l, w - r.uniform(.25, .6), w + .1]; x = [q for k, q in enumerate(x) if k == 0 or q - x[k - 1] > .14]; B += [(p, q, a, b) for p, q in zip(x, x[1:])]
    M.appareil(B, graine=graine + 1, vieux=.20, relief=.9, arr=(.012, .036)); M.tordre(.008); vieillir(M, graine % 7 + 2, True, [(7.0, 2.2, .85)], bas=0.0); sauver(nom, M, .015)


def passage():
    """piédroits et intrados, dépliés : s le long du contour (de gauche à droite), profondeur en z (0 = dehors)"""
    l = 2 * (ZS - G.ZP) + math.pi * R; Z = Zone(0, l, 0, -G.YW + .05, .005); M = Mur(Z); r = np.random.default_rng(97); zj = [G.ZP] + [z for z in RANGS if G.ZP + .15 < z < ZS - .15] + [ZS]; e = [z - G.ZP for z in zj]; N = 21; e = e[:-1] + list(ZS - G.ZP + np.arange(N + 1) / N * math.pi * R) + [ZS - G.ZP + math.pi * R + ZS - z for z in zj[:-1][::-1]]; B = []
    for i, (a, b) in enumerate(zip(e, e[1:])): q = r.uniform(.42, .72) if i % 2 else r.uniform(.50, .85); B += [(a, b, 0, q), (a, b, q, -G.YW + .06)]
    M.appareil(B, graine=98, vieux=.1, relief=.6, ph="A", saillie=0, arr=(.012, .034)); vieillir(M, 9, False, [], mousse=.8, coul=.6); sauver("passage", M, .015)


if __name__ == "__main__":
    quoi = (sys.argv[1] if len(sys.argv) > 1 else "dalle,pres,loin,contrefort,passage").split(",")
    json.dump(dict(rangs=RANGS, pierres=pierres(RANGS, -16.2, 16.2, (.72, 1.60), graine=21)), open(L + "/joints.json", "w"))
    if "dalle" in quoi: dalle()
    if "pres" in quoi: zone_mur("pres", -7.2, 7.2, 6.24, 12.60, .0025, .0075)
    if "loin" in quoi: zone_mur("loin", -14.4, 14.4, 0.0, 12.6, .005, .015)
    if "contrefort" in quoi: contrefort("cf_g", 201); contrefort("cf_d", 303)
    if "passage" in quoi: passage()
