"""n7_sol.py : peint la carte de la plateforme de latérite (144 x 72 m, 57 points par mètre) : passages d'engins, bandes de compacteur, zones humides, flaques, pas.
Sorties dans lib/n7/tex : sol_couleur.jpg (sRVB), sol_relief.png (16 bits, 0 à 1 = -8 à +8 cm), sol_masques.png (R humidité, V flaque, B végétation).
usage : venv/bin/python plans/n7_sol.py [échelle, 1 par défaut]"""
import sys, math, time, numpy as np, cv2
B3D = (os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); sys.path.insert(0, B3D + "/plans"); sys.dont_write_bytecode = True; import n7_commun as K
from scipy.spatial import cKDTree
from scipy.interpolate import splprep, splev
t0 = time.time(); E = float(sys.argv[1]) if len(sys.argv) > 1 else 1.; W, H = int(8192 * E), int(4096 * E); x0, x1, y0, y1 = K.SOL; PM = W / (x1 - x0); rng = np.random.default_rng(12); cv2.setNumThreads(2); f32 = np.float32
X = np.linspace(x0, x1, W, dtype=f32)[None]; Y = np.linspace(y1, y0, H, dtype=f32)[:, None]
def bruit(m, graine, oct_=5, rug=.55, ax=1.):
    """bruit fractal 0..1 ; m : taille de la plus grande tache en mètres ; ax : étirement en x"""
    r = np.random.default_rng(graine); out = np.zeros((H, W), f32); a = s = 0.
    for o in range(oct_):
        c = m / 2 ** o; w, h = max(2, int((x1 - x0) / c / ax) + 3), max(2, int((y1 - y0) / c) + 3)
        if c * PM < 2: break
        out += rug ** o * cv2.resize(r.random((h, w)).astype(f32), (W, H), interpolation=cv2.INTER_CUBIC); s += rug ** o
    out /= s; lo, hi = np.percentile(out[::16, ::16], (1, 99)); return np.clip((out - lo) / (hi - lo), 0, 1)
pas = lambda v, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
rel = np.zeros((H, W), f32); lum = np.ones((H, W), f32); neuf = np.zeros((H, W), f32)                           # relief (m), clarté, fraîcheur (terre remuée)
gros, moyen, fin = bruit(22, 1), bruit(6, 2), bruit(1.2, 3, 5, .6); print("bruits %.0f s" % (time.time() - t0))

# ------------------------------------------------ passages : chaque chemin est une courbe ; chaque roue y laisse une bande sculptée
def courbe(P, pas_m=.025):
    P = np.array(P, float); tck, _ = splprep(P.T, s=0, k=min(3, len(P) - 1)); u = np.linspace(0, 1, 4000); c = np.array(splev(u, tck)).T; L = np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))]; s = np.arange(0, L[-1], pas_m); return np.c_[np.interp(s, L, c[:, 0]), np.interp(s, L, c[:, 1])], s
def passage(P, roues, prof=.03, sculpture="chevron", clair=.86, force=1., graine=0):
    """roues : [(décalage, largeur)] ; prof : profondeur (m)"""
    C, s = courbe(P); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; N = np.c_[-T[:, 1], T[:, 0]]; r = np.random.default_rng(graine + 77); nk = int(s[-1] / 1.1) + 3; mou = np.interp(s, np.arange(nk) * 1.1, pas(np.convolve(r.random(nk + 4), np.ones(5) / 5, "valid"), .30, .62))      # sol plus ou moins tendre le long du chemin
    derive = np.interp(s, np.linspace(0, s[-1], 9), r.normal(0, .07, 9))
    for d0, w in roues:
        Q = C + N * (d0 + derive)[:, None]; px = np.round(np.c_[(Q[:, 0] - x0) * PM, (y1 - Q[:, 1]) * PM] * 16).astype(np.int32); m = np.zeros((H, W), np.uint8); cv2.polylines(m, [px[::8].copy()[:, None]], False, 255, max(1, int(w * 1.75 * PM)), shift=4); yy, xx = np.nonzero(m)
        if not len(yy): continue
        p = np.c_[x0 + (xx + .5) / PM, y1 - (yy + .5) / PM]; i = cKDTree(Q[::2]).query(p, workers=2)[1] * 2; d = ((p - Q[i]) * N[i]).sum(1); a = s[i] + ((p - Q[i]) * T[i]).sum(1); u = d / (w / 2); au = np.abs(u); k = mou[i] * force; bord = 1 - pas(au, .90, 1.04)
        if sculpture == "chevron": g = pas(np.sin(2 * math.pi * (a / .21 + .42 * au + .5 * (u > 0))), -.35, .35) * (au > .09)
        elif sculpture == "chenille": g = pas(np.cos(2 * math.pi * a / .19), .45, .85) * (au < .97)
        elif sculpture == "route": g = pas(np.cos(2 * math.pi * u * 2.6), -.2, .5) * (.7 + .3 * np.sign(np.sin(2 * math.pi * a / .07)))
        else: g = np.full(len(a), .5)
        bourrelet = np.exp(-((au - 1.16) / .14) ** 2) * .55; fond = -(1 - .55 * g) * bord; dz = prof * k * (fond + bourrelet)
        rel[yy, xx] = rel[yy, xx] * (1 - .85 * bord * np.clip(k, 0, 1)) + dz; lum[yy, xx] *= 1 + (clair * (.92 + .16 * g) - 1) * bord * np.clip(k, 0, 1) + .10 * bourrelet * k; neuf[yy, xx] = np.maximum(neuf[yy, xx], bourrelet * k)
JUM = [(-1.00, .58), (1.00, .58)]; PL = [(-1.05, .30), (1.05, .30)]; CHEN = [(-1.18, .60), (1.18, .60)]; PU = [(-.78, .25), (.78, .25)]; CHA = [(-1.05, .60), (1.05, .60)]
def decale(P, dx, dy, bruit_=.5): return [(x + dx + rng.normal(0, bruit_), y + dy + rng.normal(0, bruit_)) for x, y in P]
R1 = [(-76, -8), (-58, -9.5), (-49, -6), (-44, 2), (-45, 12), (-50, 22), (-56, 40)]                       # piste principale, à l'ouest
R2 = [(-76, -12), (-56, -13), (-42, -16), (-30, -22), (-12, -26), (8, -28), (28, -26), (46, -27), (64, -32)]            # par le sud
R3 = [(-46, 38), (-38, 26), (-26, 23), (-10, 27), (8, 28), (26, 25), (38, 17), (46, 9), (48, 0), (45, -11), (38, -20), (28, -30), (20, -40)]     # par le nord et l'est
VIEUX = [[(-76, 5), (-44, 8), (-16, 4), (8, 5.5), (36, 2), (62, 5)], [(-36, -40), (-20, -15), (-7, 1), (4, 17), (9, 40)], [(-76, -18), (-34, -7), (-2, -8.5), (24, -5), (50, 3)], [(-44, 32), (-14, 10), (12, 2), (34, -12), (40, -34)], [(-8, 40), (3, 13), (-5, -9), (-13, -38)], [(-60, -36), (-30, -14), (-20, 8), (-28, 30), (-36, 42)], [(14, 40), (24, 14), (22, -10), (30, -38)], [(-76, 14), (-30, 16), (10, 14), (40, 10), (62, 14)]]   # vieux passages, à demi effacés, sous la foule
for j, P in enumerate(VIEUX):
    for q in range(2): passage(decale(P, 0, 0, 1.1), JUM if q or j % 2 else PL, .015, "chevron", .92, .60, 300 + 7 * j + q)
for j, (P, n, e) in enumerate(((R1, 8, 1.7), (R2, 6, 1.3), (R3, 5, 1.2))):
    for q in range(n): passage(decale(P, 0, 0, e), [JUM, JUM, PL, CHA][q % 4], .040, "chevron", .80 if q % 3 else 1.06, 1., 100 * j + q)
passage([(-34, 23.6), (-20, 25), (-2, 27), (16, 26), (28, 23)], [(0, 2.12)], .012, "lisse", 1.10, 1., 41); passage([(-34, 23.6), (-41, 18), (-44, 6), (-43, -6)], [(0, 2.12)], .012, "lisse", 1.10, 1., 42)
passage([(-60.4, -5.5), (-58, -16), (-50, -17), (-68, -14)], PU, .022, "route", .84, 1., 43); passage([(-14, 25.4), (-24, 27), (-40, 34)], PU, .022, "route", .84, 1., 44); passage([(-46.2, -21.4), (-38, -24), (-28, -30), (-20, -40)], CHEN, .045, "chenille", .82, 1., 45); passage([(-46.2, -21.4), (-52, -18), (-60, -20), (-74, -30)], CHEN, .045, "chenille", .82, 1., 46)
passage([(38.5, 22), (33, 19), (36, 10), (44, 2), (44, -8)], CHA, .045, "chevron", .82, 1., 47); passage([(38.5, 22), (35, 26), (28, 28), (18, 38)], CHA, .045, "chevron", .82, 1., 48); passage([(39, -24.2), (28, -22), (12, -27), (-16, -34)], JUM, .040, "chevron", .80, 1., 49)
for (_, x, y, a), g in zip(K.ENGINS, range(20)):                                                                    # chaque engin est arrivé d'un côté
    if _ == "chargeuse": continue                                                                                  # (sa trace couperait les ombres du dernier cadre)
    c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a)); passage([(x + 3 * c, y + 3 * s_), (x - 4 * c, y - 4 * s_), (x - 13 * c + 1.5 * s_, y - 13 * s_ - 1.5 * c), (x - 26 * c + 7 * s_, y - 26 * s_ - 7 * c)], CHEN if "pelle" in _ else JUM if "camion" in _ else PU if "pickup" in _ else CHA, .034, "chenille" if "pelle" in _ else "chevron", .84, 1., 60 + g)
print("passages %.0f s" % (time.time() - t0))

# ------------------------------------------------ pas : la foule est venue à pied
S = np.load(B3D + "/lib/n7/semis.npz"); P = S["P"]; n = 7000 if E >= 1 else 1500; i = rng.integers(len(P), size=n); q = P[i] + rng.normal(0, .55, (n, 2)); D0 = np.array(K.CIBLE)
q = np.r_[q, D0 + rng.uniform(-1, 1, (2200, 2)) * [13, 7], np.c_[rng.uniform(-60, 58, 2500), rng.uniform(-30, 30, 2500)]]; ang = rng.normal(math.pi / 2, .9, len(q)); ls, ws = .30 * PM, .108 * PM; R_ = int(.22 * PM) + 2; gy, gx = np.mgrid[-R_:R_ + 1, -R_:R_ + 1].astype(f32); tamp = []
for a in np.arange(24) / 24 * 2 * math.pi:
    for cote in (-1, 1):
        u, v = gx * math.cos(a) - gy * math.sin(a), gx * math.sin(a) + gy * math.cos(a); t = u / (ls / 2); la = ws / 2 * (.86 + .20 * np.sin((t + .15) * 2.0) - .20 * np.exp(-((t + .12) / .26) ** 2)); d = np.maximum(np.abs(v - cote * .10 * ws * t) / la, np.abs(t)); m = 1 - pas(d, .84, 1.06); crampons = .62 + .38 * pas(np.sin(u * 2 * math.pi / (.028 * PM)), -.3, .3); tamp.append((cv2.GaussianBlur((-m * crampons + .45 * np.exp(-((d - 1.16) / .13) ** 2)).astype(f32), (0, 0), .8), cv2.GaussianBlur(m.astype(f32), (0, 0), .8)))
for k, ((x, y), a) in enumerate(zip(q, ang)):
    px, py = int((x - x0) * PM), int((y1 - y) * PM)
    if not (R_ < px < W - R_ - 1 and R_ < py < H - R_ - 1): continue
    z, m = tamp[int(a % (2 * math.pi) / (2 * math.pi) * 24) % 24 * 2 + (k & 1)]; f = rng.uniform(.25, 1.); sl = (slice(py - R_, py + R_ + 1), slice(px - R_, px + R_ + 1)); rel[sl] += (.0050 if k < n else .0085) * f * z; lum[sl] *= 1 - .09 * f * m
print("pas %.0f s" % (time.time() - t0))

# ------------------------------------------------ eau : zones humides et flaques (jamais sur la foule)
centre = np.exp(-((X / 15) ** 2 + (Y / 8) ** 2) ** 2)                                                            # sous les familles du dernier cadre, sol plus sec et plus uni : l'ombre doit s'y lire
hum = pas(gros * .55 + moyen * .35 + fin * .22, .64, .88) * (.66 - .36 * centre); fla = np.zeros((H, W), f32); w1 = (bruit(1.5, 5, 5, .62) - .5) * 1.35 + (bruit(.30, 6, 3, .6) - .5) * .45
for x, y, a, b, an in K.FLAQUES:
    c_, s_ = math.cos(math.radians(an)), math.sin(math.radians(an)); r = 2.0 * a; iy = slice(max(0, int((y1 - y - r) * PM)), min(H, int((y1 - y + r) * PM))); ix = slice(max(0, int((x - r - x0) * PM)), min(W, int((x + r - x0) * PM))); dx, dy = X[:, ix] - x, Y[iy] - y; u, v = (dx * c_ + dy * s_) / a, (-dx * s_ + dy * c_) / b; v = v + .35 * np.sin(u * 2.3 + x); d = np.sqrt(u * u + v * v) + w1[iy, ix] * .85; fla[iy, ix] = np.maximum(fla[iy, ix], np.clip(1.5 - d, 0, 1)); hum[iy, ix] = np.maximum(hum[iy, ix], .95 * (1 - pas(d, 1.0, 2.1)))
prof = fla.copy(); fla = pas(prof, .47, .56); rel = rel * (1 - fla); hum = np.clip(hum + .45 * pas(-rel, .012, .040) * pas(gros, .42, .75), 0, 1)
bordF = cv2.GaussianBlur(fla, (0, 0), .10 * PM)

# ------------------------------------------------ couleur : photographies de sol, à plusieurs échelles, ramenées à une latérite
def photo(aid, taille, ang, graine, lisse=0.):
    im = cv2.imread(B3D + "/lib/texture/%s/%s_diff_2k.jpg" % (aid, aid)).astype(f32) / 255; im = im / im.reshape(-1, 3).mean(0); s = im.shape[0] / taille; a = math.radians(ang)
    if lisse:                                                                                                          # on garde le grain, on enlève les grandes taches reconnaissables
        n = im.shape[0] // 16; pt = cv2.resize(im, (n, n), interpolation=cv2.INTER_AREA); b = n // 4; g = cv2.GaussianBlur(cv2.copyMakeBorder(pt, b, b, b, b, cv2.BORDER_WRAP), (0, 0), lisse * s / 16); g = cv2.resize(g, None, fx=16, fy=16, interpolation=cv2.INTER_CUBIC)[b * 16:-b * 16, b * 16:-b * 16]; im = im / np.maximum(g, .05) ** .82
    def bande(r0, r1): M = np.array([[s * math.cos(a) / PM, s * math.sin(a) / PM, graine * 131. + r0 * s * math.sin(a) / PM], [-s * math.sin(a) / PM, s * math.cos(a) / PM, graine * 57. + r0 * s * math.cos(a) / PM]]); return cv2.warpAffine(im, M, (W, r1 - r0), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_WRAP)
    return bande
phA, phA2, phB = photo("dirt_aerial_02", 20., 33, 3, .55), photo("dirt_aerial_02", 16.5, 158, 8, .5), photo("dirt_aerial_03", 25., -21, 5, 1.6); choix, ocre = bruit(11, 31, 3), bruit(9, 9); traine = bruit(5, 51, 6, .62, 2.6); gr = cv2.GaussianBlur(np.random.default_rng(5).normal(0, 1, (H, W)).astype(f32), (0, 0), .9); gr /= gr[::8, ::8].std()
sec, fonce, poudre, rouge = (np.array(c, f32) for c in ((.300, .116, .056), (.170, .060, .030), (.400, .176, .090), (.270, .086, .036))); veg = np.zeros((H, W), f32); img = np.zeros((H, W, 3), np.uint8)
for r0 in range(0, H, 512):                                                                                            # par bandes : la machine est partagée
    r1 = min(H, r0 + 512); z = slice(r0, r1); m = pas(choix[z], .44, .60)[..., None]; q = pas(choix[z], .10, .26)[..., None]; C = phA(r0, r1) * m + phA2(r0, r1) * (1 - m); C = np.clip(C * q + phB(r0, r1) * (1 - q), .3, 1.9) ** .72; L = C.mean(-1) * lum[z] * (.84 + .30 * gros[z]) * (.86 + .28 * traine[z]) * (.93 + .14 * fin[z])
    v = pas(L, .60, 1.50)[..., None]; col = fonce + (sec - fonce) * np.clip(v * 2, 0, 1) + (poudre - sec) * np.clip(v * 2 - 1, 0, 1); col = col + (rouge - col) * (.45 * pas(ocre[z], .45, .85))[..., None]; col = col + (np.array((.185, .066, .032), f32) - col) * (.55 * np.clip(neuf[z], 0, 1))[..., None]
    col *= (1 + .055 * gr[z])[..., None]; col *= (1 - .50 * hum[z])[..., None]; col = col + (np.array((.085, .042, .025), f32) - col) * fla[z][..., None]; col = col * (1 - .25 * np.clip(bordF[z] * (1 - fla[z]) * 2, 0, 1))[..., None]
    li = np.array([K.lisiere(float(y)) for y in Y[z, 0]], f32)[:, None]; veg[z] = pas((X - li) + (moyen[z] - .5) * 7 + (fin[z] - .5) * 3.5, -3.2, 1.6); herbe = np.array((.052, .062, .018), f32) * (.55 + .9 * fin[z][..., None]) + np.array((.03, .012, .004), f32) * moyen[z][..., None]; col = col + (herbe - col) * (veg[z] * .92)[..., None]
    s = np.where(col <= .0031308, col * 12.92, 1.055 * np.clip(col, 0, 1) ** (1 / 2.4) - .055); img[z] = np.clip(s[..., ::-1] * 255 + .5, 0, 255)
print("couleur %.0f s" % (time.time() - t0), flush=True)
fin_rel = (bruit(.5, 21, 4, .6) - .5) * .012 + (moyen - .5) * .05 + gr * .0011; rel = rel + fin_rel * (1 - fla)
O = B3D + "/lib/n7/tex/"
cv2.imwrite(O + "_c.jpg", img, [cv2.IMWRITE_JPEG_QUALITY, 95, cv2.IMWRITE_JPEG_SAMPLING_FACTOR, cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444]); cv2.imwrite(O + "_r.png", (np.clip(rel / .16 + .5, 0, 1) * 65535).astype(np.uint16)); cv2.imwrite(O + "_m.png", (np.clip(cv2.merge([q.astype(f32) for q in (veg, prof, hum)]), 0, 1) * 255).astype(np.uint8))
import os
for a, b in (("_c.jpg", "sol_couleur.jpg"), ("_r.png", "sol_relief.png"), ("_m.png", "sol_masques.png")): os.replace(O + a, O + b)
cv2.imwrite(B3D + "/epreuves/n7/sol.jpg", cv2.resize(img, (2000, 1000), interpolation=cv2.INTER_AREA))
j = lambda x, y, r=5.: (slice(int((y1 - y - r * .42) * PM), int((y1 - y + r * .42) * PM)), slice(int((x - r - x0) * PM), int((x + r - x0) * PM))); T_ = []
for q in ((*K.CIBLE, 10.), (-46, 2, 14.)): z = j(*q); g = np.gradient(rel[z], 1 / PM); omb = np.clip(1 + (g[1] * K.SUN[0] - g[0] * K.SUN[1]) * -1 / K.SUN[2], .2, 2)[..., None]; T_.append(cv2.resize((img[z] * np.sqrt(omb)).clip(0, 255), (1600, 672), interpolation=cv2.INTER_AREA))
cv2.imwrite(B3D + "/epreuves/n7/sol_details.jpg", np.vstack(T_)); print("fini %.0f s" % (time.time() - t0), W, H)
