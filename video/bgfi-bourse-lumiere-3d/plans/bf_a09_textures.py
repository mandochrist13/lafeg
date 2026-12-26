"""bf_a09_textures.py : les tissus des jetons (A09), dessins originaux, calculés une fois : venv/bin/python plans/bf_a09_textures.py → lib/bf/a09_tissus/t00.png … et une planche.
Chaque image est une bande de coton : u (horizontal) le long du ruban, une répétition = 2 largeurs ; v (vertical) = la largeur, d'un bord à l'autre. Couleurs de teinture : ocre, curcuma, rouge brique, vert feuille, violet, rose, turquoise, noir, écru."""
import os, math, sys, numpy as np, cv2
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import bf_commun as K
OUT = K.LIB + "/bf/a09_tissus"; os.makedirs(OUT, exist_ok=True)
S, W, HH = 3, 1024, 512; w, h = W * S, HH * S; y, x = np.mgrid[0:h, 0:w].astype(np.float32); u, v = x / h, y / h; del x, y                      # u de 0 à 2, v de 0 à 1
ECRU, NOIR, OCRE, CURC, BRIQ, FEUI, VIOL, ROSE, TURQ, ORAN, NUIT, BLANC, SAUG, CACA, BORD = (238, 226, 198), (24, 22, 24), (196, 120, 38), (236, 176, 34), (170, 44, 28), (24, 106, 62), (92, 38, 116), (206, 44, 104), (16, 134, 142), (224, 96, 26), (20, 34, 84), (246, 242, 232), (150, 168, 112), (92, 50, 28), (110, 20, 40)
fr = lambda t: t - np.floor(t); tri = lambda t: np.abs(fr(t) - .5) * 2                      # tri : 1 aux entiers, 0 au milieu
def peint(fond, *couches):
    """couches : (masque booléen ou 0..1, couleur)"""
    im = np.empty((h, w, 3), np.float32); im[:] = fond
    for m, c in couches: m = np.asarray(m, np.float32)[..., None]; im = im * (1 - m) + np.float32(c) * m
    return im
def cercle(cu, cv, r): return np.hypot(fr(u / cu[1] - cu[0] + .5) - .5, 0 * v) * 0 + np.hypot((fr(u / cu[1] - cu[0] + .5) - .5) * cu[1], v - cv) < r
def semis(p, q, dec, f):
    """dessin f(du, dv) répété en quinconce, pas p (long) x q (large)"""
    m = np.zeros_like(u, bool)
    for k in (0, 1): a = (fr(u / p + .5 * k * dec) - .5) * p; j = v / q + .5 * k; b = (fr(j) - .5) * q; m |= f(a, b)
    return m
los = lambda a, b: (lambda du, dv: np.abs(du) / a + np.abs(dv) / b < 1); rond = lambda r: (lambda du, dv: np.hypot(du, dv) < r)
anneau = lambda r, e: (lambda du, dv: np.abs(np.hypot(du, dv) - r) < e)
def feuille(L, l, a):
    c, s = math.cos(a), math.sin(a); return lambda du, dv: (lambda p, q: (np.abs(p) < L) & (np.abs(q) < l * np.clip(1 - (p / L) ** 2, 0, 1)) & (np.abs(q) > .006))(du * c + dv * s, -du * s + dv * c)
def etoffes():
    raie = lambda a, b, t=v: (t > a) & (t < b)
    yield "raies_long", peint(BRIQ, (raie(.10, .22) | raie(.78, .90), CURC), (raie(.34, .40) | raie(.60, .66), ECRU), (raie(.46, .54), NOIR))
    yield "raies_travers", peint(CURC, (tri(u * 2) > .55, BRIQ), (np.abs(tri(u * 2) - .55) < .05, ECRU), (tri(u * 2) < .10, NOIR))
    yield "carreaux", peint(ECRU, (.55 * (tri(u * 3) > .5), FEUI), (.55 * (tri(v * 3) > .5), FEUI), (tri(u * 3) < .05, CURC), (tri(v * 3) < .05, CURC))
    yield "pois", peint(ROSE, (semis(.25, .25, 1, rond(.058)), BLANC))
    yield "losanges", peint(ORAN, (semis(.5, 1., 1, los(.24, .46)), NUIT), (semis(.5, 1., 1, los(.17, .33)), CURC), (semis(.5, 1., 1, los(.09, .17)), NUIT))
    yield "chevrons", peint(TURQ, (tri(u * 2 + tri(v) * .9) > .62, BLANC), (np.abs(tri(u * 2 + tri(v) * .9) - .30) < .06, NUIT))
    yield "cibles", peint(CURC, (semis(.5, .5, 1, rond(.20)), BORD), (semis(.5, .5, 1, rond(.145)), ECRU), (semis(.5, .5, 1, rond(.095)), TURQ), (semis(.5, .5, 1, rond(.045)), CURC))
    yield "feuilles", peint(FEUI, (semis(.5, .5, 1, feuille(.20, .085, .6)), CURC), (semis(.125, .125, 1, rond(.010)), SAUG))
    yield "triangles", peint(NOIR, (tri(u * 3) > np.abs(v - .5) * 2 * 1.02 + .02, OCRE), (tri(u * 3 + .5) > (1 - np.abs(v - .5) * 2) * 1.05 + .45, ECRU), (np.abs(v - .5) < .018, BRIQ))
    ec = np.zeros_like(u, bool)
    for j in range(-1, 7): c = (fr(u / .25 + .5 * (j % 2)) - .5) * .25; d = np.hypot(c, v - j * .17); vis = (v > j * .17 - .17) & (d < .150); ec = np.where(vis & (v <= j * .17 + .02), (np.abs(d - .128) < .012) | (np.abs(d - .082) < .012) | (d < .036), ec)
    yield "ecailles", peint(NUIT, (ec, (150, 190, 226)))
    yield "terre", peint(CACA, (np.abs(tri(u * 1.0) - .5 + .28 * (tri(v * 2) - .5)) < .035, ECRU), (semis(.5, .5, 1, los(.05, .05)), ECRU), (raie(.02, .06) | raie(.94, .98), ECRU))
    yield "croix", peint(VIOL, (semis(.25, .25, 1, lambda a, b: ((np.abs(a) < .055) & (np.abs(b) < .016)) | ((np.abs(b) < .055) & (np.abs(a) < .016))), CURC))
    g = np.random.default_rng(4); q = np.zeros((h // 4, w // 4), np.float32)
    for k in range(9): cv2.ellipse(q, (int((k % 3 + .5 * (k // 3 % 2)) * w / 12 * 1.333) , int((k // 3 + .5) * h / 12)), (int(h / 4 * .13), int(h / 4 * .10)), float(g.uniform(0, 180)), 0, 360, 1., int(h / 4 * .045), cv2.LINE_AA)
    q = cv2.resize(cv2.GaussianBlur(q, (0, 0), 7), (w, h)); yield "noue", peint((22, 48, 118), (np.clip(q * 1.35, 0, 1) * (.72 + .28 * np.sin(np.arctan2(v - .5, u - 1) * 40)), (214, 226, 238)))
    yield "raphia", peint((206, 172, 112), (.35 * (tri(u * 14) > .6), (150, 108, 60)), (raie(.18, .25) | raie(.75, .82), CACA), (raie(.30, .33) | raie(.67, .70), BRIQ))
    yield "fleurs", peint(BORD, (semis(.5, .5, 1, lambda a, b: np.hypot(a, b) < .115 + .065 * np.cos(5 * np.arctan2(b, a))), (240, 150, 160)), (semis(.5, .5, 1, rond(.045)), CURC), (semis(.125, .125, 1, rond(.009)), (240, 150, 160)))
    yield "vagues", peint((236, 214, 170), (np.abs(fr(v * 4 + .22 * np.sin(u * math.tau * 2)) - .5) < .20, TURQ), (np.abs(fr(v * 4 + .22 * np.sin(u * math.tau * 2)) - .5) < .05, ORAN))
    yield "damier", peint(BLANC, ((fr(u * 2.5) < .5) ^ (fr(v * 2.5) < .5), NOIR), (raie(-.1, .06) | raie(.94, 1.1), BRIQ))
    yield "madras", peint((230, 120, 40), (.6 * (tri(u * 2) > .45), BORD), (.6 * (tri(v * 2 + .5) > .45), CURC), (tri(u * 2) > .93, FEUI), (tri(v * 2 + .5) > .93, FEUI), (np.abs(tri(u * 2) - .3) < .03, ECRU))
    yield "vert_uni", peint((58, 124, 74), (raie(.04, .09) | raie(.91, .96), CURC), (raie(.115, .135) | raie(.865, .885), CURC))
    yield "rose_uni", peint((214, 86, 92), (raie(.05, .13) | raie(.87, .95), BLANC))
    yield "jaune_noir", peint(CURC, (semis(.333333, .5, 1, los(.10, .16)), NOIR), (semis(.333333, .5, 1, los(.045, .075)), CURC), (raie(.0, .035) | raie(.965, 1.), NOIR))
    yield "violet_raies", peint((120, 58, 140), (tri(u * 4) > .78, ECRU), (np.abs(tri(u * 4) - .45) < .07, ORAN))
    yield "eventails", peint(TURQ, (semis(.5, .5, 1, lambda a, b: (np.hypot(a, b + .10) < .24) & (np.abs(np.arctan2(a, b + .10)) < .95) & (np.sin(np.arctan2(a, b + .10) * 20) > -.2) & (np.hypot(a, b + .10) > .05)), CURC), (semis(.5, .5, 1, lambda a, b: np.abs(np.hypot(a, b + .10) - .265) < .012), BLANC))
    yield "brique_pois", peint((158, 56, 34), (semis(.5, .5, 1, rond(.13)), ECRU), (semis(.5, .5, 1, rond(.085)), (158, 56, 34)), (semis(.5, .5, 1, rond(.035)), ECRU))
    yield "olive", peint((122, 118, 46), (tri(u * 2 - v) > .72, ECRU), (np.abs(tri(u * 2 - v) - .35) < .05, CACA))
    yield "corail", peint((228, 92, 70), (np.abs(fr(u * 2 + .5) - .5) + np.abs(v - .5) * .8 < .30, BLANC), (np.abs(fr(u * 2 + .5) - .5) + np.abs(v - .5) * .8 < .18, (228, 92, 70)), (np.abs(fr(u * 2 + .5) - .5) + np.abs(v - .5) * .8 < .07, NUIT))
def fini(im, g):
    """teinture inégale, trame visible, bords des dessins tremblés, comme un vrai coton imprimé"""
    im = cv2.resize(im, (W, HH), interpolation=cv2.INTER_AREA); gx, gy = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(HH, dtype=np.float32)); d = [cv2.resize(cv2.GaussianBlur(g.normal(size=(HH // 4, W // 4)).astype(np.float32), (0, 0), 1.2), (W, HH), interpolation=cv2.INTER_CUBIC) for _ in range(2)]
    im = cv2.remap(im, np.mod(gx + 3.2 * d[0], W - 1), np.clip(gy + 3.2 * d[1], 0, HH - 1), cv2.INTER_LINEAR); te = cv2.resize(cv2.GaussianBlur(g.normal(size=(HH // 16, W // 16)).astype(np.float32), (0, 0), 2.2), (W, HH), interpolation=cv2.INTER_CUBIC); te /= te.std()
    fil = cv2.resize(g.normal(size=(1, W // 6)).astype(np.float32), (W, 1)) * .030 + cv2.resize(g.normal(size=(HH // 6, 1)).astype(np.float32), (1, HH)) * .035; return np.clip(im * (1 + .035 * te + fil)[..., None], 0, 255)
V = []
for i, (nom, im) in enumerate(etoffes()):
    im = fini(im, np.random.default_rng(50 + i)); cv2.imwrite(OUT + "/t%02d.png" % i, im[..., ::-1].astype(np.uint8)); a = cv2.resize(im[..., ::-1], (384, 192), interpolation=cv2.INTER_AREA).astype(np.uint8); cv2.putText(a, "%d %s" % (i, nom), (4, 14), 0, .45, (255, 255, 255), 2); cv2.putText(a, "%d %s" % (i, nom), (4, 14), 0, .45, (0, 0, 0), 1); V.append(a)
while len(V) % 5: V.append(np.zeros_like(V[0]))
cv2.imwrite(K.RACINE + "/epreuves/bf_a09_tissus.jpg", np.concatenate([np.concatenate(V[i:i + 5], 1) for i in range(0, len(V), 5)], 0)); print("TERMINE", i, "tissus")
# ---------------------------------------------------------------- la lueur ronde de la fin : des dizaines de petites lampes prises dans des anneaux de verre (raccord avec la lentille de A10)
n = 1024; y, x = np.mgrid[0:n, 0:n].astype(np.float32) / n * 2 - 1; r, a = np.hypot(x, y), np.arctan2(y, x); g = np.random.default_rng(21); L = np.zeros((n, n), np.float32); R_ = np.sqrt(np.linspace(.02, .93, 13)); T_ = np.zeros_like(L)
for i, (r0, r1) in enumerate(zip(R_[:-1], R_[1:])):
    u = (r - r0) / (r1 - r0); dans = (u > 0) & (u < 1); prof = np.exp(-((u - .62) / .20) ** 2); q = np.zeros_like(L)
    for k in range(int(7 + 3.2 * i)): c, e = g.uniform(-np.pi, np.pi), g.uniform(.018, .075) / (.35 + r1); d = (a - c + np.pi) % (2 * np.pi) - np.pi; q = np.maximum(q, g.uniform(.45, 1.) * np.exp(-(d / e) ** 2))
    L += dans * (prof * (.10 + q)); T_ += dans * (.07 * u + .16 * np.exp(-((u - 1) / .06) ** 2))
coeur = np.exp(-(r / .13) ** 2); m = np.clip((1 - r) / .02, 0, 1); im = (L[..., None] * np.float32((1., .66, .30)) + T_[..., None] * np.float32((1., .74, .44)) + coeur[..., None] * np.float32((1., .92, .80))) * m[..., None] + (np.exp(-((r - .975) / .012) ** 2) * .35)[..., None] * np.float32((1., .72, .40))
cv2.imwrite(K.LIB + "/bf/a09_lueur.png", (np.clip(im, 0, 1)[..., ::-1] * 65535).astype(np.uint16)); cv2.imwrite(K.RACINE + "/epreuves/bf_a09_lueur.jpg", (np.clip(im, 0, 1) ** .45 * 255)[..., ::-1].astype(np.uint8)); print("TERMINE lueur")
