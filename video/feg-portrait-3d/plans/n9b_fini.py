"""Finition du plan n9b : la salle derrière le pupitre (pénombre bleue, anneaux ambre des micros en bulles de flou), halo de la lampe, vignette, étalonnage."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from finish import *
import n9b_commun as K, reproj as RP
GRAIN = float(os.environ.get("GRAIN", .009)); f4 = np.float32; V_ = lambda k, d: float(os.environ.get(k, d))
MIC = np.load(os.path.join(HERE, "..", "lib", "n9b", "micros.npz"))["P"]; AL = np.random.default_rng(5).lognormal(-.10, .42, len(MIC)); PIVOT = np.array([0, .5, 1.65], f4)
def disque(R, coupe=0., ang=0.):
    """bulle de flou : bord net à peine plus clair, légèrement rognée vers les bords du cadre (œil de chat)"""
    n = int(R + 3); y, x = np.mgrid[-n:n + 1, -n:n + 1].astype(f4); d = np.hypot(x, y); m = np.clip((R - d) / 1.7 + .5, 0, 1) * (.78 + .30 * (d / R) ** 4)
    if coupe > 0: m *= np.clip(R - np.hypot(x - coupe * R * math.cos(ang), y - coupe * R * math.sin(ang)) + .5, 0, 1)
    return m
def salle(cam, h, w, f):
    """la salle de n9a vue par-dessus le pupitre, hors de la mise au point : gradins bleu nuit, chants de tables à peine chauds, un anneau ambre par micro"""
    e = w / 1600; a = math.radians(V_("PIQUE", -27.)); c, s = math.cos(a), math.sin(a); tourne = lambda P: np.stack([P[:, 0], P[:, 1] * c - P[:, 2] * s, P[:, 1] * s + P[:, 2] * c], -1).astype(f4) + PIVOT
    im = np.zeros((h, w, 3), f4); im[:] = np.array([.0042, .0078, .0165], f4) * V_("FOND", 2.3); g = np.zeros((h, w), f4)
    for r in np.unique(np.round(np.hypot(MIC[:, 0], MIC[:, 1] + 2.), 1)):                                                     # chants des tables, un arc par rang
        k = np.abs(np.hypot(MIC[:, 0], MIC[:, 1] + 2.) - r) < .06
        if k.sum() < 4: continue
        t = np.linspace(-.6, .6, 60); P = np.stack([r * np.sin(t), r * np.cos(t) - 2., np.full(60, MIC[k, 2].mean() - .30)], -1); x, y, z = RP.project(tourne(P - PIVOT), cam, h, w); cv2.polylines(g, [np.round(np.stack([x, y], -1) * 8).astype(np.int32)], False, 1., max(1, int(7 * e)), cv2.LINE_AA, 3)
    im += cv2.GaussianBlur(g, (0, 0), 15 * e)[..., None] * np.array([.020, .0125, .0095], f4)
    x, y, z = RP.project(tourne(MIC - PIVOT), cam, h, w); acc = np.zeros((h, w), f4); R = V_("BULLE", 36.) * e
    for q, t, g, d in zip(x, y, AL, z):
        if d < .5 or not (-R < q < w + R and -R < t < h + R): continue
        ex, ey = (q - w / 2) / (w / 2), (t - h / 2) / (w / 2); co = .30 * math.hypot(ex, ey); D = disque(R * (1 - .9 / max(d, 2.)), co, math.atan2(-ey, -ex)); n = D.shape[0] // 2; xi, yi = int(round(q)), int(round(t)); x0, x1, y0, y1 = max(0, xi - n), min(w, xi + n + 1), max(0, yi - n), min(h, yi + n + 1)
        if x1 > x0 and y1 > y0: acc[y0:y1, x0:x1] += g * D[y0 - yi + n:y1 - yi + n, x0 - xi + n:x1 - xi + n]
    return im + acc[..., None] * np.array([.40, .140, .019], f4) * V_("AMBRE", 1.)
def alpha_propre(a, n=None):
    """Cycles ne débruite pas l'alpha : bords flous mouchetés devant la salle. Moyenne locale dont la largeur est choisie en chaque point : la plus grande qui reste compatible avec les plus petites, au bruit de tirage près (n échantillons)."""
    h, w = a.shape; n = n or V_("ECH", 12); a = np.clip(a, 0, 1).astype(f4); ech = [s_ * max(w / 1600, .5) for s_ in (1.1, 2.2, 4.4, 8.8)]; M_ = [cv2.GaussianBlur(a, (0, 0), s_) for s_ in ech]; brut = np.sqrt(np.clip(M_[2] * (1 - M_[2]), 0, None) / n + 1e-6); out, ok = M_[0], np.ones((h, w), f4)
    for i in range(1, len(ech)):
        for j in range(i): ok = np.minimum(ok, np.clip(2.4 - np.abs(M_[i] - M_[j]) / (1.9 * brut / (2 * ech[j] * math.sqrt(math.pi)) + 2e-3), 0, 1))
        k = cv2.GaussianBlur(ok, (0, 0), ech[i] * .7); out = out * (1 - k) + M_[i] * k
    plein = cv2.GaussianBlur((np.abs(a - .5) < .499).astype(f4), (0, 0), 1.2 * ech[0]) > 1e-3; return np.where(plein, out, a)
def fond(E, cam, f, d):
    r = E["rgb"]; h, w = r.shape[:2]
    if "alpha" not in E: return r
    return r + (1 - alpha_propre(E["alpha"]))[..., None] * salle(cam, h, w, f)
# ---- poussières dans la lumière de la lampe : le souffle de la dernière page les écarte, puis elles flottent
G = np.random.default_rng(77); NP = 90; P0 = np.stack([G.uniform(-.20, .36, NP), G.uniform(-.13, .24, NP), G.uniform(.015, .26, NP)], -1); VIT = np.stack([G.normal(0, .010, NP), G.normal(0, .008, NP), G.normal(.002, .006, NP)], -1); PH = G.uniform(0, 6.28, (NP, 3)); TA = G.lognormal(-.2, .55, NP); LAMPE_ = np.array([.30, .13, .30])
CP, SP = math.cos(math.radians(20.)), math.sin(math.radians(20.))
def monde(P): return np.stack([P[:, 0], P[:, 1] * CP - P[:, 2] * SP + .50, P[:, 1] * SP + P[:, 2] * CP + 1.10], -1).astype(f4)
def chaleur(f): return K.smooth((f - K.F_LAMPE[0]) / (K.F_LAMPE[1] - K.F_LAMPE[0]))
def poussiere(im, cam, f):
    h, w = im.shape[:2]; t = (f - K.F_POSE) / K.FPS; e = w / 1600; c = np.array([.12, 0, 0]); dv = P0 - c; r = np.linalg.norm(dv, axis=1, keepdims=True); souffle = (.055 * (1 - math.exp(-max(t, 0) / .16)) - .012 * math.exp(-max(-t, 0) / .10) * (t < 0)) * np.exp(-r / .11) * dv / r; agite = .012 * math.exp(-max(t + .7, 0) / .5) * np.sin(PH + np.array([9., 11., 7.]) * t)
    P = P0 + VIT * t + .003 * np.sin(PH + np.array([1.7, 1.3, 1.1]) * t) + souffle * np.array([1, 1, .6]) + agite; x, y, z = RP.project(monde(P), cam, h, w); zf = RP.project(monde(np.array([[.13, 0, .001]])), cam, h, w)[2][0]; coc = 75e-3 ** 2 / (4.5 * zf) * np.abs(z - zf) / z / 36e-3 * w / 2; R = np.maximum(coc, .75 * e); d = np.linalg.norm(P - LAMPE_, axis=1); out = np.zeros((h, w), f4)
    for q, v, r_, i_, zz in zip(x, y, R, TA * (.30 / d) ** 2, P[:, 2]):
        if zz < .003 or r_ > 9 * e or not (-9 < q < w + 9 and -9 < v < h + 9): continue
        n = int(r_ + 2); x0, x1, y0, y1 = max(0, int(q) - n), min(w, int(q) + n + 2), max(0, int(v) - n), min(h, int(v) + n + 2)
        if x1 <= x0 or y1 <= y0: continue
        gy, gx = np.mgrid[y0:y1, x0:x1].astype(f4); out[y0:y1, x0:x1] += i_ * np.clip(r_ + .5 - np.hypot(gx - q, gy - v), 0, 1) / (math.pi * (r_ / e) ** 2)
    return im + out[..., None] * np.array([1., .72, .42], f4) * V_("POUSSIERE", .9)
def voile(im, f):
    """lumière parasite dans l'objectif, depuis la lampe, hors champ en haut à droite"""
    h, w = im.shape[:2]; y, x = np.mgrid[0:h, 0:w].astype(f4) / w; d = np.hypot(x - .98, y + .12); return im + (np.exp(-d / .30) * V_("VOILE", .022) * (1 + .2 * chaleur(f)))[..., None] * np.array([1., .66, .34], f4)
def fini(E, cam, f, d):
    r = E["rgb"] if E.get("suite") else fond(E, cam, f, d); r = voile(poussiere(r, cam, f), f); r = bloom(r, .045); r = aberration(vignette(r, V_("VIGN", .24)), .5); return to_display(r, exposure=V_("EXPO", 0.))
