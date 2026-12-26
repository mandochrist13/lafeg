"""A04 « Six files, un port » (19,50 → 26,00 s), sans Blender. L'Afrique centrale vraie, la nuit, vue de 1 700 km ; six files de lampes partent des six pays de la CEMAC et se rejoignent à Douala, sous l'étoile.
Données : NASA Black Marble, Blue Marble, nuages GIBS, Natural Earth (domaine public). Les textes sont « peints » sur la Terre pour la caméra de référence : ils bougent avec elle."""
import sys, os, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bl_terre as T_
from bl_terre import *
from PIL import Image, ImageDraw, ImageFont
import bf_commun as K
from bf_etoile import etoile
from bf_nuage import nuee
GRAIN = .009; FOV = math.degrees(2 * math.atan(18 / 35)); D = (9.70, 4.05); f4 = np.float32
SIX = ("CMR", "CAF", "COG", "GAB", "GNQ", "TCD")
FIL = {"Gabon": [(9.40, .42), (8.55, .30), (8.55, 2.2), D], "Congo": [(11.80, -4.80), (9.9, -4.45), (7.25, -1.1), (7.75, 2.6), D], "Guinée équatoriale": [(9.76, 1.87), (9.1, 2.2), (9.1, 3.2), D], "Tchad": [(15.04, 12.11), (14.6, 10.3), (13.9, 8.4), (11.6, 6.4), D], "Centrafrique": [(18.56, 4.39), (16.4, 5.0), (13.6, 3.5), D], "Cameroun": [(11.15, 2.90), (10.75, 2.75), (10.3, 3.5), D]}
NOMS = {"Cameroun": (876, 199), "Centrafrique": (1131, 137), "Tchad": (850, 80), "Congo": (1209, 360), "Gabon": (1047, 452), "Guinée équatoriale": (508, 414)}      # centre de chaque nom dans la vue de référence (1600 x 670)
T0 = 19.5; TREF = 22.6; _m = {}
def s5(t): t = min(max(t, 0.), 1.); return t * t * t * (t * (6 * t - 15) + 10)
def pas_(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def camera(t):
    """position (km), cible, verticale, champ"""
    u = (t - T0) / 6.5; lent = u + .0; ch = s5((t - 25.18) / 1.12) ** 1.4; lo, la, al = 2.0 + .55 * (lent - .477), -10.0 + 1.1 * (lent - .477), 1700 - 150 * (lent - .477); a = ll2xyz(np.array(lo), np.array(la), R + al); c = ll2xyz(np.array(10.0), np.array(2.5)); d = ll2xyz(np.array(D[0]), np.array(D[1])); a = a + (d * 1.004 - a) * ch * .93; c = c + (d - c) * s5((t - 25.12) / .85); h = a / np.linalg.norm(a); return a, c, h, FOV
def terre():
    if "t" not in _m:
        t = Terre(); t.nu = t.nu * .38; h, w = t.jour.shape[:2]; m = np.zeros((h, w), np.uint8); p = next(q for q in sorted(os.listdir(T_.T)) if q.endswith(".geojson") and "countries" in q); F = json.load(open(T_.T + p))["features"]
        for f in F:
            q = f["properties"]; a3 = q.get("ADM0_A3") or q.get("adm0_a3")
            if a3 not in SIX: continue
            g = f["geometry"]; P = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
            for pol in P: a = np.array(pol[0]); cv2.fillPoly(m, [np.round(np.stack([(a[:, 0] - L0) / (L1 - L0) * w, (B1 - a[:, 1]) / (B1 - B0) * h], -1) * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
        s = cv2.GaussianBlur(m.astype(f4) / 255, (0, 0), 3.0); _m["t"], _m["six"] = t, s; d = json.load(open(T_.T + p))
    return _m["t"], _m["six"]
def trace(p, n=900):
    """tracé lissé, points à pas égal, et longueur en km"""
    q = np.array(p, float)
    for _ in range(6): q = np.vstack([q[:1], np.stack([.75 * q[:-1] + .25 * q[1:], .25 * q[:-1] + .75 * q[1:]], 1).reshape(-1, 2), q[-1:]])      # coins arrondis (Chaikin)
    o = q
    X = ll2xyz(o[:, 0], o[:, 1]); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))]; s = np.linspace(0, l[-1], n); X = np.stack([np.interp(s, l, X[:, k]) for k in range(3)], -1); return X / np.linalg.norm(X, axis=1, keepdims=True) * (R + 2), l[-1]
SS = 2
def textes():
    """calques (couverture) dessinés dans la vue de référence, au double"""
    if "x" in _m: return _m["x"]
    W, H = 1600 * SS, 670 * SS; P = lambda f, s: ImageFont.truetype(f, int(s * SS)); O = {}
    def cal(L):
        im = Image.new("L", (W, H)); d = ImageDraw.Draw(im)
        for tx, f, x, y, an, esp in L:
            if esp: 
                w = sum(d.textlength(c, font=f) + esp * SS for c in tx) - esp * SS; X = x * SS - (w / 2 if an[0] == "m" else 0)
                for c in tx: d.text((X, y * SS), c, font=f, fill=255, anchor="l" + an[1]); X += d.textlength(c, font=f) + esp * SS
            else: d.text((x * SS, y * SS), tx, font=f, fill=255, anchor=an)
        return np.asarray(im, f4) / 255
    for n, (x, y) in NOMS.items(): O[n] = cal([(n, P(K.LATO_G, 37), x, y, "ms", 0)])
    O["titre"] = cal([("BVMAC", P(K.TENOR, 112), 168, 530, "ls", 3), ("Bourse des valeurs mobilières", P(K.LATO, 40), 175, 582, "ls", 0), ("de l’Afrique centrale", P(K.LATO, 40), 175, 630, "ls", 0)]); O["douala"] = cal([("Douala", P(K.LATO_G, 39), 566, 262, "ms", 0)]); _m["x"] = O; return O
def cap(X):
    """cap (radians, 0 = nord, vers l'est) et distance (km) depuis Douala, de points de la Terre"""
    d = ll2xyz(np.array(D[0]), np.array(D[1])); n = d / R; e = np.array([-n[1], n[0], 0]); e /= np.linalg.norm(e); no = np.cross(n, e); v = X - d; return np.arctan2(v @ e, v @ no), np.linalg.norm(v, axis=-1)
def rayons(b, dist, t):
    """éclairement des huit rayons de l'étoile balayant la carte"""
    a = K.angle(t); o = 0
    for k in range(8): x = np.angle(np.exp(1j * (b - a - k * math.pi / 4))); l = .055 if k % 2 == 0 else .040; o = o + (1.0 if k % 2 == 0 else .42) * np.exp(-(x / l) ** 2)
    return o * np.exp(-dist / 1050) * pas_(dist, 20, 120) * .72
def allume(n):
    """instant où le premier rayon de l'étoile passe sur le nom, à partir de 21,3 s"""
    if ("a", n) not in _m:
        c, ci, h, fov = camera(TREF); d, base = vue(c, ci, h, fov, 1600, 670); x, y = NOMS[n]; q = d[min(y - 12, 669), x]; b_ = q @ c; s_ = -b_ - math.sqrt(max(b_ * b_ - (c @ c - R * R), 0)); b, _ = cap((c + q * s_)[None]); T = np.arange(21.30, 22.9, .01); a = np.array([min(abs(np.angle(np.exp(1j * (b[0] - K.angle(t) - k * math.pi / 4)))) for k in range(8)) for t in T]); _m[("a", n)] = float(T[int(np.argmax(a < .06))]) if (a < .06).any() else 22.2
    return _m[("a", n)]
def nuage(W, H, t):
    """voile de nuage qui s'ouvre : bruit doux, plus épais aux bords"""
    if "n" not in _m:
        r = np.random.default_rng(12); o = np.zeros((420, 1000), f4)
        for s, a in ((90, 1.0), (40, .6), (17, .35), (7, .18), (3, .08)): n = cv2.GaussianBlur(r.normal(size=(420, 1000)).astype(f4), (0, 0), s, borderType=cv2.BORDER_REFLECT); o += a * n / n.std()
        _m["n"] = (o - o.mean()) / o.std()
    z = 1 + 1.3 * (t - T0); n = _m["n"]; x, y = np.meshgrid((np.arange(W) / W - .5) / z * 800 + 500, (np.arange(H) / H - .5) / z * 335 + 210); v = cv2.remap(n, x.astype(f4), y.astype(f4), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT); rr = np.hypot((np.arange(W) / W - .52)[None] * 1.5, (np.arange(H) / H - .5)[:, None] * 1.0); return np.clip(pas_(v * .55 + rr * 1.9 + 1.55 - 3.1 * (t - T0) / 1.05, 0, 1.5), 0, 1), v
def pur(f, W, H):
    t = K.temps("a04", f); te, six = terre(); cam, cib, haut, fov = camera(t); d, base = vue(cam, cib, haut, fov, W, H); s = W / 1600
    b = d @ cam; disc = b * b - (cam @ cam - R * R); hit = (disc > 0) & (b < 0); X = cam + d * np.where(hit, -b - np.sqrt(np.maximum(disc, 0)), 0)[..., None]; n = X / R; lon, lat = np.degrees(np.arctan2(n[..., 1], n[..., 0])), np.degrees(np.arcsin(n[..., 2].clip(-1, 1))); S6 = te.fin(six, lon, lat) * hit; cp, dk = cap(X); ra = rayons(cp, dk, t) * hit
    v0, l0 = te.vil, te.jour; g = (.35 + .85 * _g(six))[..., None]
    if "vil6" not in _m: _m["vil6"] = np.concatenate([te.vil[..., :1] * (.28 + .92 * six[..., None]), te.vil[..., 1:]], -1).astype(f4); _efface(_m["vil6"]); _m["jour6"] = ((te.jour * (1.5 + 2.6 * six[..., None]) + (six[..., None] * np.array([.34, .40, .40], f4) + np.array([.030, .038, .046], f4))) * (1 - te.mer[..., None]) + te.jour * te.mer[..., None] * .55).astype(f4)
    te.vil, te.jour = _m["vil6"], _m["jour6"]; T_.LUNE = 1.7
    # textes peints sur la Terre et lumière des lampes : ajoutés à la surface, donc sous l'air et les nuages
    L = textes(); cr, ci, h, fv = camera(TREF); _, br = vue(cr, ci, h, fv, 8, 4); x, y, vis = projette(X, cr, br, 1600, 670); mx, my = (x * SS - .5).astype(f4), (y * SS - .5).astype(f4); lire_ = lambda k: cv2.remap(L[k], mx, my, cv2.INTER_AREA if W < 1600 else cv2.INTER_LINEAR, borderValue=0) * (vis & hit); C = np.zeros((H, W), f4); fond = np.zeros((H, W), f4); nu = 1 - .86 * s5((t - 23.05) / .5); fin = 1 - s5((t - 25.22) / .34)
    for k in NOMS: a = allume(k); u = t - a; q = lire_(k); C += q * (s5(u / .22) * (1 + 1.5 * math.exp(-max(u, 0) / .25)) * nu if u > 0 else 0) * fin; fond = np.maximum(fond, q)
    if t > 23.0: C += lire_("titre") * s5((t - 23.08) / .30) * (1 + 1.2 * math.exp(-max(t - 23.26, 0) / .3)) * fin * 1.15; C += lire_("douala") * s5((t - 24.02) / .25) * (1 + 1.0 * math.exp(-max(t - 24.2, 0) / .3)) * fin * 1.1
    halo_t = cv2.GaussianBlur(C, (0, 0), 7 * s) * .30 + cv2.GaussianBlur(C, (0, 0), 24 * s) * .22
    ep = (C * .60)[..., None] * np.array([.90, .96, 1.0], f4) + halo_t[..., None] * np.array([.20, .34, .60], f4) * .22 + (ra * (.020 + .075 * (1 - te.fin(te.mer, lon, lat)) * (.5 + .9 * S6)))[..., None] * K.BLANC.astype(f4)
    im, base, hit = image(te, cam, cib, haut, fov, W, H, lune=(.10, -.75, .55), epargne=ep.astype(f4), doux=VILLES6)
    # les six files
    G = np.zeros((H, W, 3), f4)
    for i, (k, p) in enumerate(FIL.items()):
        if ("f", k) not in _m: _m[("f", k)] = trace(p)
        Y, lg = _m[("f", k)]; tour = lg + 27.0; N = max(6, int(round(tour / 27.0))); dep = 19.75 + .13 * i; tete = (t - dep) / 2.55; av = s5(min(tete, 1)) * lg if tete < 1 else lg; r = np.random.default_rng(50 + i); q = (np.arange(N) * (tour / N) + 62 * (t - dep)) % tour; ok = (q < av) & (q > 0) & (q < lg); j = q[ok] / lg * (len(Y) - 1); P = np.stack([np.interp(j, np.arange(len(Y)), Y[:, c]) for c in range(3)], -1); e = (.7 + .6 * r.random(N))[ok] * pas_(lg - q[ok], 0, 60) * pas_(q[ok], 0, 50); xx, yy, v = projette(P, cam, base, W, H); z = np.linalg.norm(P - cam, axis=1)
        for x_, y_, e_, v_, z_ in zip(xx, yy, e, v, z):
            if not v_ or not (-30 < x_ < W + 30 and -30 < y_ < H + 30): continue
            sg = max(1.15 * s, 1.75 * s * 1900 / z_); Rr = int(9 * sg) + 2; x0, x1, y0, y1 = max(0, int(x_) - Rr), min(W, int(x_) + Rr + 1), max(0, int(y_) - Rr), min(H, int(y_) + Rr + 1)
            if x0 >= x1 or y0 >= y1: continue
            r2 = (np.arange(x0, x1) + .5 - x_)[None] ** 2 + (np.arange(y0, y1) + .5 - y_)[:, None] ** 2; G[y0:y1, x0:x1] += ((np.exp(-r2 / (sg * sg)) * 2.6 + np.exp(-r2 / (3.4 * sg) ** 2) * .10) * e_)[..., None] * np.array([1.0, .62, .28], f4)
    ci_ = cv2.GaussianBlur(hit.astype(f4), (0, 0), 1.0 * s); lis = (4 * ci_ * (1 - ci_))[..., None]; im = im * (1 - lis) + cv2.GaussianBlur(im, (0, 0), .85 * s) * lis        # le bord de la Terre, sans marches d'escalier
    im = im + G * fin
    # l'étoile, à Douala
    xd, yd, _ = projette(ll2xyz(np.array([D[0]]), np.array([D[1]])), cam, base, W, H); fo, fa = K.eclat(t); mont = s5((t - 19.7) / 1.0); ch = s5((t - 25.05) / .95); im = im + etoile(H, W, float(xd[0]), float(yd[0]), (66 + 62 * fo + 26 * fa + 900 * ch ** 2.2) * s * (.4 + .6 * mont), (.62 + .75 * fo + .25 * fa) * mont + 1.6 * ch, halo=.30 + .5 * ch)
    u = t - T0
    if u < 1.15:
        a, l = nuee(W, H, 0, 60 * u, 1.0 + 1.25 * u * (1 + u), 2.6 - 6.2 * s5(u / 1.12) ** .8, file=(0, 60 * .5 / 24, 1.25 * (1 + 2 * u) / (1 + 1.25 * u * (1 + u)) * .5 / 24)); im = im * (1 - a[..., None]) + a[..., None] * NUEE(l)
    im = bloom(im, .11, (2, 7, 24, 70), 30); im = vignette(im, .18); im = im + (max(0., (t - 25.72) / .26) ** 2.2 * np.array([.55, .62, .70], f4)); return to_display(im, "AgX - Medium High Contrast", 2.45)
VILLES6 = float(os.environ.get("VILLES6", "1.8"))
def _efface(v):
    """quatre lumières qui se lisaient avec les noms : Oyo, posée juste après « Congo » comme une virgule ; un point sur le « g » ; et deux torchères en pleine mer, sous le « é » et au-dessus du « o » de « équatoriale »"""
    h, w = v.shape[:2]
    for lo, la, ra in ((15.94, -1.18, .24), (15.34, -1.03, .12), (5.54, 3.45, .30), (6.82, 3.14, .20)): x, y = (lo - L0) / (L1 - L0) * w, (B1 - la) / (B1 - B0) * h; r = int(ra / (L1 - L0) * w); q = v[int(y) - r:int(y) + r, int(x) - r:int(x) + r, 0]; q *= 0
def NUEE(l): return ((.35 + 1.5 * l) ** 1.6)[..., None].astype(f4) * np.array([.0150, .0235, .0420], f4)
def _g(x): return cv2.GaussianBlur(x, (0, 0), 2)
