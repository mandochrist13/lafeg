"""L'Afrique centrale vue de l'orbite, la nuit (lancer de rayons sur la sphère, sans Blender). Données : NASA (Black Marble 2016, Blue Marble, nuages, carte du ciel), Natural Earth. Domaine public."""
import sys, os, json, math
sys.path.insert(0, "/tmp/claude-0/s/484716051818/scratchpad/b3d/tools"); sys.path.insert(0, "/tmp/claude-0/s/484716051818/scratchpad/b3d/plans")
from finish import *
T = "/tmp/claude-0/s/484716051818/scratchpad/b3d/lib/nasa/terre/"; R = 6371.0
lin = lambda a: np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4).astype(np.float32)
lire = lambda f: lin(cv2.imread(T + f, cv2.IMREAD_COLOR)[..., ::-1].astype(np.float32) / 255)
L0, L1, B0, B1 = -2., 34., -14., 26.                       # emprise de la mosaïque fine


def ll2xyz(lon, lat, r=R):
    a, b = np.radians(lon), np.radians(lat); return np.stack([r * np.cos(b) * np.cos(a), r * np.cos(b) * np.sin(a), r * np.sin(b)], -1).astype(np.float64)


class Terre:
    def __init__(s):
        s.nuit, s.jour, s.mn, s.mj = lire("nuit.png"), lire("jour.png"), lire("monde_nuit.png"), lire("monde_jour.jpg")
        c = [[cv2.imread(T + f"../nuages/n_{i}{j}.jpg") for i in (0, 1)] for j in (1, 0)]; c = np.concatenate([np.concatenate(r, 1) for r in c], 0).astype(np.float32) / 255
        k = c.min(2) - 1.3 * (c.max(2) - c.min(2)); s.nu = np.clip((k - .20) / .62, 0, 1) ** 1.2                                  # nuages : clairs et sans couleur (le sable, lui, est coloré)
        base = cv2.GaussianBlur(s.nuit, (0, 0), 14); v = np.clip(s.nuit[..., 0] - np.maximum(base[..., 0] * 1.4, .020), 0, 1)     # canal rouge : le fond de la carte est bleu, les lampes ne le sont pas
        g = np.random.default_rng(3); q = g.random(v.shape).astype(np.float32); q = np.clip((cv2.GaussianBlur(q, (0, 0), .8) - .5) * 5 + .55, .10, 1.9); gros = cv2.GaussianBlur((v > .55).astype(np.float32), (0, 0), 3.5)     # quartiers : le cœur des grandes villes n'est pas un aplat
        s.vil = np.dstack([v ** 1.25 * (1 - gros) + gros * v * (.30 + .95 * q), np.clip(v * 1.2, 0, 1) * (.35 + .65 * gros)]).astype(np.float32)
        s.mer = ((s.jour[..., 2] > s.jour[..., 0] * 1.5) & (s.jour.max(2) < .05)).astype(np.float32); s.mer = cv2.GaussianBlur(s.mer, (0, 0), 1.2)
    def fin(s, im, lon, lat):
        h, w = im.shape[:2]; return cv2.remap(im, ((lon - L0) / (L1 - L0) * w - .5).astype(np.float32), ((B1 - lat) / (B1 - B0) * h - .5).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    def fin_doux(s, im, lon, lat, sig=.60, px=(-.8, 0., .8), py=9):
        """lecture de la carte sur toute la surface du pixel (filtre gaussien, sig pixel) et non en un seul point : vue de biais, la carte a jusqu'à huit points par pixel en hauteur, et les petites villes s'éteignaient et se rallumaient plusieurs fois par seconde"""
        gx, gy = ([np.clip(np.gradient(a, axis=k), -.5, .5) for a in (lon, lat)] for k in (1, 0)); o, n = 0., 0.
        for y in np.linspace(-1., 1., py):
            for x in px: p = math.exp(-(x * x + y * y) / (2 * sig * sig)); o = o + p * s.fin(im, lon + gx[0] * x + gy[0] * y, lat + gx[1] * x + gy[1] * y); n += p
        return o / n
    def nuages(s, lon, lat):
        h, w = s.nu.shape; v = cv2.remap(s.nu, ((lon + 10) / 52 * w - .5).astype(np.float32), ((32 - lat) / 52 * h - .5).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        e = np.minimum(np.minimum(lon + 10, 42 - lon), np.minimum(lat + 20, 32 - lat)); return v * np.clip(e / 3, 0, 1).astype(np.float32)
    def monde(s, im, lon, lat):
        h, w = im.shape[:2]; return cv2.remap(im, (((lon + 180) % 360) / 360 * w - .5).astype(np.float32), ((90 - lat) / 180 * h - .5).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)


def vue(cam, cible, haut, fov, W, H, roulis=0.):
    f = cible - cam; f /= np.linalg.norm(f); r = np.cross(f, haut); r /= np.linalg.norm(r); u = np.cross(r, f)
    c, s_ = math.cos(roulis), math.sin(roulis); r, u = r * c + u * s_, u * c - r * s_
    k = math.tan(math.radians(fov) / 2); x = ((np.arange(W) + .5) / W * 2 - 1) * k; y = -((np.arange(H) + .5) - H / 2) / (W / 2) * k
    d = f + x[None, :, None] * r + y[:, None, None] * u; return d / np.linalg.norm(d, axis=-1, keepdims=True), (f, r, u, k)


def projette(P, cam, base, W, H):
    f, r, u, k = base; v = P - cam; z = v @ f; x = v @ r / z / k; y = v @ u / z / k
    vis = (P * (cam - P)).sum(-1) > 0; return (x + 1) * W / 2, H / 2 - y * W / 2, vis & (z > 0)


def ciel(d, expo=1.):
    global _et
    try: _et
    except NameError: _et = np.load("/tmp/claude-0/s/484716051818/scratchpad/b3d/lib/nasa/etoiles/starmap_2020_4k.npy").astype(np.float32)
    h, w = _et.shape[:2]; ra = np.arctan2(d[..., 1], d[..., 0]); de = np.arcsin(d[..., 2].clip(-1, 1))
    return cv2.remap(_et, ((.5 - ra / (2 * math.pi)) % 1 * w - .5).astype(np.float32), ((.5 - de / math.pi) * h - .5).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP) * expo


def etoiles(base, W, H, psf=.60):
    """étoiles du catalogue, vues de l'orbite (repère terrestre pris comme repère céleste, décalé pour avoir un beau champ)"""
    global _bs
    try: _bs
    except NameError:
        from bl_ciel import Ciel
        _bs = Ciel(fond=False)
    f, r, u, k = base; L = np.zeros((H, W, 3), np.float32)
    for ra, de, fl, co, g in ((_bs.et[:, 0], _bs.et[:, 1], _bs.fl, _bs.co, 9.), (*_bs.fa, 7.)):
        a, b = np.radians(ra + 40.), np.radians(de); v = np.stack([np.cos(b) * np.cos(a), np.cos(b) * np.sin(a), np.sin(b)], -1); z = v @ f; ok = z > .1; v, z = v[ok], z[ok]; x = ((v @ r) / z / k + 1) * W / 2 - .5; y = H / 2 - (v @ u) / z / k * W / 2 - .5; c = co[ok] * (np.minimum(fl[ok], .6) * g)[:, None]
        q = (x > 3) & (x < W - 4) & (y > 3) & (y < H - 4); x, y, c = x[q], y[q], c[q]; ix, iy = np.floor(x).astype(int), np.floor(y).astype(int)
        for j in range(-2, 4):
            for i in range(-2, 4): p = np.exp(-((ix + i - x) ** 2 + (iy + j - y) ** 2) / (2 * psf * psf)) / (2 * math.pi * psf * psf); np.add.at(L, (iy + j, ix + i), c * p[:, None])
    return L


VILLES, LUNE, AIR = 2.6, 1., 1.


def image(t, cam, cible, haut, fov, W=1600, H=670, lune=(-.35, -.55, .75), epargne=None, doux=0.):
    d, base = vue(cam, cible, haut, fov, W, H); b = (d @ cam); c = cam @ cam - R * R; disc = b * b - c; hit = (disc > 0) & (b < 0); s_ = np.where(hit, -b - np.sqrt(np.maximum(disc, 0)), 0)
    P = cam + d * s_[..., None]; n = P / R; lon = np.degrees(np.arctan2(n[..., 1], n[..., 0])); lat = np.degrees(np.arcsin(n[..., 2].clip(-1, 1)))
    e = np.minimum(np.minimum(lon - L0, L1 - lon), np.minimum(lat - B0, B1 - lat)); w = np.clip(e / 1.5, 0, 1)[..., None].astype(np.float32)
    jour = t.fin(t.jour, lon, lat) * w + t.monde(t.mj, lon, lat) * (1 - w); v2 = t.fin(t.vil, lon, lat); mn = t.monde(t.mn, lon, lat); vil = v2[..., :1] * w + np.clip(mn[..., :1] - .05, 0, 1) * (1 - w); ch = v2[..., 1:]
    cv = np.array([1, .52, .20], np.float32) * (1 - ch) + np.array([1, .80, .55], np.float32) * ch
    if doux:                                                                            # villes lues sur toute la surface du pixel ; doux : leur force (la moyenne les affaiblit)
        if getattr(t, "_v3", (0,))[0] is not t.vil: q = t.vil[..., 1:]; t._v3 = (t.vil, cv2.GaussianBlur((t.vil[..., :1] * (np.array([1, .52, .20], np.float32) * (1 - q) + np.array([1, .80, .55], np.float32) * q)).astype(np.float32), (0, 0), .9))
        vil = t.fin_doux(t._v3[1], lon, lat) * w * doux + vil * cv * (w < 1) * (1 - w); cv = 1.
    mer = t.fin(t.mer, lon, lat)[..., None] * w; lu = np.asarray(lune, np.float64); lu /= np.linalg.norm(lu); nl = np.clip(n @ lu, 0, 1)[..., None].astype(np.float32)
    sol = jour * np.array([.40, .62, 1.0], np.float32) * (.006 + .030 * nl) * LUNE
    hv = lu - d; hv /= np.linalg.norm(hv, axis=-1, keepdims=True); sp = np.clip((n * hv).sum(-1), 0, 1)[..., None]; sol = sol + mer * (sp ** 260 * .10 + sp ** 40 * .012) * np.array([.62, .80, 1.0], np.float32)
    nu = t.nuages(lon, lat)[..., None]; mu = np.clip(-(d * n).sum(-1), .02, 1)[..., None]
    im = sol * (1 - .85 * nu) + nu * np.array([.42, .60, 1.0], np.float32) * (.005 + .034 * nl) * LUNE + vil * cv * VILLES * (1 - .72 * nu)
    if epargne is not None: im = im + epargne
    # air : épaisseur traversée, bleu sur le bord ; mince ligne au-dessus de l'horizon
    im = im * np.exp(-.10 / mu) + np.array([.006, .021, .070], np.float32) * (1 - np.exp(-.050 / mu)) * AIR
    im = np.where(hit[..., None], im, 0); tc = -b; pm = np.sqrt(np.maximum((cam @ cam) - tc * tc, 0)); alt = pm - R                       # altitude minimale du rayon qui passe à côté de la Terre
    a = np.where(hit, 0, 1)[..., None] * np.clip(alt, 0, None)[..., None]
    halo = np.where(hit[..., None], 0, np.exp(-a / 9.) * np.array([.050, .135, .34]) * .5 * AIR + np.exp(-((a - 90) / 13.) ** 2) * np.array([.0085, .0135, .0080]) + np.exp(-a / 34.) * np.array([.006, .018, .060]) * AIR)
    et = etoiles(base, W, H) * np.where(hit, 0, 1)[..., None] * np.clip((a - 12) / 70, 0, 1)
    return (im + halo + et).astype(np.float32), base, hit


if __name__ == "__main__":
    t = Terre(); W, H = 1600, 670; K = float
    a = [K(x) for x in os.environ.get("CAM", "9,-20,2300").split(",")]; c = [K(x) for x in os.environ.get("CIB", "14,8.5").split(",")]; cam = ll2xyz(a[0], a[1], R + a[2]); cib = ll2xyz(*c)
    im, base, hit = image(t, cam, cib, cam / np.linalg.norm(cam), K(os.environ.get("FOV", "46")), W, H)
    im = bloom(im, .10, (3, 10, 32, 90), 30); im = vignette(im, .18); o = frame_1080(to_display(im, "AgX - Medium High Contrast", K(os.environ.get("EXPO", "2.6"))), 1, .012); cv2.imwrite(os.environ.get("SORTIE", "/tmp/claude-0/s/484716051818/scratchpad/b3d/bgfi/vue7.jpg"), (o[138:942, :, ::-1] * 255).astype(np.uint8), [1, 90])
    for nom, lo, la in (("Douala", 9.70, 4.05), ("Libreville", 9.45, .39), ("N'Djamena", 15.04, 12.13), ("Bangui", 18.56, 4.36), ("Brazzaville", 15.27, -4.27), ("Malabo", 8.78, 3.75), ("Yaoundé", 11.52, 3.87)): x, y, v = projette(ll2xyz(np.array([lo]), np.array([la])), cam, base, W, H); print(nom, round(x[0]), round(y[0]), v[0], end=" | ")
    print()
