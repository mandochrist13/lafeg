"""finition de f21_voeux : le feu d'artifice dans le ciel de la fenêtre, le rayon de lune, les rayons de la lampe, les vœux écrits par la lumière sur le mur, puis halo, vignette, AgX (mêmes réglages que f15_gabon)."""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from f02_fini_commun import *
from ecrans import pose_ecran, lire_page, vers_image
from PIL import Image, ImageDraw, ImageFont
import f21_voeux_commun as K
GRAIN = .013; X = K.E_; page = lire_page("/tmp/claude-0/s/484716051818/scratchpad/feg26/ecrans/membre_film.png", 0, 3120)
CREME = np.float32([1., .80, .50]); LAMPE = np.array([K.XL, K.YL, K.ZL]); FEN = (-3.0, -.55, .75, 1.02, 2.06); LUNE = (.80, -.13, -.265)


# ------------------------------------------------------------------ les vœux, écrits par la lumière
KT = 640; TX0, TX1, TZ0, TZ1 = K.X27 - 2.0, K.X27 + 2.0, min(z - 1.2 * c for _, _, z, c, _ in K.TEXTES), max(z + 2.2 * c for _, _, z, c, _ in K.TEXTES); _T = []      # la toile suit les lignes : jambages et accents compris
def lignes():
    """→ [(alpha de la ligne sur la toile du mur, début x, fin x)], une fois pour toutes"""
    if _T: return _T
    for t, _, z, cap, gr in K.TEXTES:
        f = ImageFont.truetype(K.POLICE % gr, 1000); b = f.getbbox("H", anchor="ls"); f = ImageFont.truetype(K.POLICE % gr, max(8, int(round(1000 * cap * KT / -b[1])))); im = Image.new("L", (int((TX1 - TX0) * KT), int((TZ1 - TZ0) * KT)), 0); l = f.getlength(t) + .02 * cap * KT * (len(t) - 1); x = (K.X27 - TX0) * KT - l / 2; x0 = x; d = ImageDraw.Draw(im)
        for i, c in enumerate(t): d.text((x, (TZ1 - z) * KT), c, font=f, fill=255, anchor="ls"); x += f.getlength(t[i:i + 2]) - (f.getlength(t[i + 1]) if i + 1 < len(t) else 0) + .02 * cap * KT
        _T.append((np.asarray(im, np.float32) / 255, x0, x)); assert x0 > 0 and x < im.width, t
    return _T
def pose_mur(a, cam, H, W, S=2):
    """toile du mur (une couche) → image, en perspective"""
    P = np.array([(TX0, K.FOND - .001, TZ1), (TX1, K.FOND - .001, TZ1), (TX1, K.FOND - .001, TZ0), (TX0, K.FOND - .001, TZ0)]); q, _ = vers_image(cam, P, H, W); h, w = a.shape[:2]; r = np.linalg.norm(q[1] - q[0]) * S / w
    if r < .8: a = cv2.resize(a, (max(2, round(w * r * 1.1)), max(2, round(h * r * 1.1))), interpolation=cv2.INTER_AREA); h, w = a.shape[:2]
    src = np.float32([(-.5, -.5), (w - .5, -.5), (w - .5, h - .5), (-.5, h - .5)]); dst = np.float32([((u + .5) * S - .5, (v + .5) * S - .5) for u, v in q]); return cv2.resize(cv2.warpPerspective(a, cv2.getPerspectiveTransform(src, dst), (W * S, H * S), flags=cv2.INTER_LINEAR), (W, H), interpolation=cv2.INTER_AREA)
def voeux(cam, f, H, W):
    """lumière des textes (0 à 1) : chaque ligne s'allume de gauche à droite, un peu floue d'abord, puis nette"""
    t = (f - 1) / K.IPS; L = lignes(); a = None
    for i, ((m, x0, x1), (_, t0, _, _, _)) in enumerate(zip(L, K.TEXTES)):
        u = (t - t0) / K.FONDU_TEXTE; s = min(1., max(0., 1 - (t - K.FIN_TEXTE.get(i, 1e9)) / .5)); s = s * s * (3 - 2 * s)
        if u <= 0 or s <= 0: continue
        if u < 1.6: x = np.arange(m.shape[1], dtype=np.float32); q = np.clip((u * 1.55 - .55 * (x - x0) / (x1 - x0)) / 1., 0, 1); m = m * (q * q * (3 - 2 * q))[None]
        if s < 1: m = m * s
        a = m.copy() if a is None else np.maximum(a, m)
    return None if a is None else cv2.GaussianBlur(pose_mur(a, cam, H, W), (0, 0), W / 2600.)


# ------------------------------------------------------------------ la lampe
def fils(m, c, n=120, s0=.10):
    """rayons entre la lampe (c, en fraction de l'image) et chaque point éclairé du mur (f15_gabon)"""
    H, W = m.shape[:2]; q = 3; a = cv2.resize(m, (W // q, H // q), interpolation=cv2.INTER_AREA).astype(np.float32); h, w = a.shape[:2]; cx, cy = c[0] * w, c[1] * h; acc = np.zeros_like(a)
    for i in range(n): s = 1 - (1 - s0) * (i + .5) / n; acc += cv2.warpAffine(a, np.float32([[s, 0, cx - cx * s], [0, s, cy - cy * s]]), (w, h), flags=cv2.INTER_LINEAR) * (1 / s) ** .35
    return cv2.resize(cv2.GaussianBlur(acc / n, (0, 0), .8), (W, H), interpolation=cv2.INTER_LINEAR)
def dans_rayon(p):
    """le grain de poussière est-il dans l'un des 55 rayons, entre la planche et le mur ?"""
    d = p - LAMPE
    if d[1] < .30: return 0.
    q = LAMPE + d * ((K.FOND - LAMPE[1]) / d[1]); return float((((K.MUR27[:, ::2] - q[::2]) ** 2).sum(1)).min() < (.9 * K.RPT * K.PAS) ** 2)
def egalise(P):
    """le bout des chiffres, plus loin de la lampe, reçoit deux fois moins de lumière : on rattrape une partie de l'écart"""
    d = P - LAMPE; r = np.linalg.norm(d, axis=-1); r0 = np.linalg.norm(np.array([K.X27, K.FOND, K.Z27]) - LAMPE); return np.clip((r / r0) ** (3 * X("EGAL", .62)), .6, 2.2)


# ------------------------------------------------------------------ le ciel
def bouquets(cam, f, H, W):
    """bouquets lointains, un peu flous, dans le plan du ciel (x = -7,15) → lumière ajoutée au ciel"""
    out = np.zeros((H, W, 3), np.float32); k = W * cam["fx"]
    for i, (f0, c, R, ca, cb, force, gr) in enumerate(K.FEUX):
        t = (f - f0) / K.IPS
        if t < 0 or t > 2.3: continue
        g = np.random.default_rng(100 + gr); n = 130; a = g.uniform(0, 2 * math.pi, n); s = np.sqrt(1 - g.uniform(-1, 1, n) ** 2) * g.uniform(.86, 1.05, n); v = np.stack([np.cos(a) * s, np.sin(a) * s], 1); vie = g.uniform(1.1, 2.1, n); lay = np.zeros((H, W, 3), np.float32); q0, z = vers_image(cam, np.array([(-7.15, *c)]), H, W); px = k / z[0]
        ou = lambda u: np.array(c) + v * R * (1 - math.exp(-3.4 * max(u, 0.))) - np.array([0, 1.]) * .085 * max(u, 0.) ** 2.2
        m = min(1., t / 1.1); col = np.array(ca) * (1 - m) + np.array(cb) * m; T = [t - .40 * min(1, t / .6) * q for q in np.linspace(1, 0, 8)]; Q = [vers_image(cam, np.c_[np.full(n, -7.15), ou(u)], H, W)[0] for u in T]; life = np.clip(1.12 - t / vie, 0, 1) ** 1.3; tw = np.where(t < .8, 1., .35 + .65 * np.sin(f * 2.3 + np.arange(n) * 1.9) ** 2)
        for e, (A, B) in enumerate(zip(Q, Q[1:])):
            w = ((e + 1) / 7.) ** 2.2
            for j in np.nonzero(life > .01)[0]: cv2.line(lay, tuple(int(round(x * 16)) for x in A[j]), tuple(int(round(x * 16)) for x in B[j]), tuple(float(x) for x in col * life[j] * tw[j] * w), 1, cv2.LINE_8, 4)
        lay *= W / 1600.; lay = cv2.GaussianBlur(lay, (0, 0), W / 1150.) * 1.0 + cv2.GaussianBlur(lay, (0, 0), W / 210.) * 1.1; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); r2 = ((xx - q0[0, 0]) ** 2 + (yy - q0[0, 1]) ** 2) / px ** 2; b = K.bouquet(f, i)
        out += lay * force * X("FEUX", 6.) + (np.exp(-r2 / (2 * (.05 * R + .008) ** 2)) * 1.6 * min(1., (t * 24 + 1) / 2) * math.exp(-t / .12) + np.exp(-r2 / (2 * (.9 * R) ** 2)) * .11 * b)[..., None] * np.float32(ca) * force
    return out


def fini(E, cam, f, d, lum=None, g=None):
    """E : image calculée (COUCHE=tout), ou somme dosée des couches ; lum : gain de la lampe à cette image ; f : image de la scène (peut être nulle ou négative au tout début) ; g : image calculée"""
    im = E["rgb"].copy(); H, W = im.shape[:2]; P = E["pos"]; k = K.lampe(f) if lum is None else lum; A = air(E, cam, 9.); bleu = (.30, .52, 1.)
    if k < 1:      # avant la lampe, la chaise et la planche restent dans l'ombre, et les trous se fondent dans le bois : on ne lit pas « 2027 » trop tôt
        ch = ((P[..., 1] > .55) & (P[..., 1] < 1.36) & (np.abs(P[..., 0] - K.XC) < .42) & (P[..., 2] > .03)).astype(np.float32); bo = K.PLANCHE[0] / 2 - .012; u, v = np.abs(P[..., 0] - K.XC), P[..., 2]; pl = cv2.morphologyEx(((np.abs(P[..., 1] - K.YB) < .03) & (u < bo) & (v > .60) & (v < K.TROUS[:, 1].max() + .022)).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((max(3, round(W / 130)) | 1,) * 2, np.uint8)).astype(np.float32)
        s = W / 150.; flou = cv2.GaussianBlur(im * pl[..., None], (0, 0), s) / np.maximum(cv2.GaussianBlur(pl, (0, 0), s), 1e-3)[..., None]; m = (cv2.GaussianBlur(pl, (0, 0), max(.6, W / 1600.)) * pl * (1 - k))[..., None]; im = im * (1 - m) + flou * m
        ch = cv2.GaussianBlur(ch, (0, 0), max(.6, W / 1600.)); im = im * (1 - X("OMBRE", .58) * (1 - k) * ch)[..., None]
    if f >= K.FEUX[0][0]:
        ciel = cv2.GaussianBlur((P[..., 0] < -7.02).astype(np.float32), (0, 0), max(.5, W / 2400.))[..., None]; im = im + bouquets(cam, f, H, W) * ciel
    im = pose_ecran(dict(E, rgb=im), cam, g or max(1, min(f, K.LAST)), d, "tel", page, .28 * (.42 + .58 * min(1., k)))      # l'écran veille déjà, faible, avant que la lampe ne s'allume
    mur = (P[..., 1] > 2.30).astype(np.float32); mur1 = cv2.GaussianBlur(mur, (0, 0), 1.)[..., None]; b27 = mur * (np.abs(P[..., 0] - K.X27) < K.L27 / 2 + .10) * (np.abs(P[..., 2] - K.Z27) < 3.7 * K.PAS)
    a = voeux(cam, f, H, W); r = max(3, round(W / 90)) | 1; net = 1. if a is None else (1 - np.clip(cv2.GaussianBlur(cv2.dilate((a > .02).astype(np.float32), np.ones((r, r), np.uint8)), (0, 0), W / 400.), 0, 1))[..., None]      # aucun grain de poussière près des lettres : il ferait un faux point dans le numéro
    # ---- les points du mur : la chose la plus lumineuse du plan ; l'air un peu poussiéreux entre la lampe et eux
    net = net * (1 - K.nette(max(1, f)) * cv2.GaussianBlur(cv2.dilate((P[..., 0] < -3.02).astype(np.float32), np.ones((9, 9), np.uint8)), (0, 0), 1.5))[..., None]      # pas de grain blanc posé sur les silhouettes, lampe allumée ou non
    if k > 0:
        s = .16 * min(1., k); pts = np.clip((E["rgb"].max(-1) - s) / .3, 0, 1)[..., None] * b27[..., None]; eg = egalise(P)[..., None]; im = im * (1 + pts * (eg * (1 + X("POINTS", .95)) - 1))
        q, z = vers_image(cam, LAMPE[None], H, W); c = ((q[0, 0] + .5) / W, (q[0, 1] + .5) / H); dev = cv2.GaussianBlur((P[..., 1] > K.YC + .37).astype(np.float32), (0, 0), 1.)[..., None]; im = im + fils(pts * im, c) * np.float32([1., .95, .88]) * X("RAIS", .58) * dev
        im = im + net * (1 - .7 * cv2.GaussianBlur(b27, (0, 0), W / 300.))[..., None] * poussieres(E, cam, f, [(LAMPE, (1., .84, .66), k)], ((K.X27 - 1.2, 1.30, .75), (K.X27 + 1.2, 2.38, 1.95)), 1500, (K.XC, 1.9, 1.3), 2.0, .0008, X("POUSL", 3.), graine=23, derive=(.0004, .0003, -.0005), tourb=.04, rmax=.02, A=A, eclaire=dans_rayon)
    # ---- les vœux
    if a is not None:
        L = E["rgb"].mean(-1); tex = np.clip(cv2.GaussianBlur(L, (0, 0), .7) / np.maximum(cv2.GaussianBlur(L, (0, 0), W / 200.), 1e-4), .72, 1.22) if X("GRENU", 1) else 1.; lu = cv2.GaussianBlur(a, (0, 0), W / 330.) * .07 + cv2.GaussianBlur(a, (0, 0), W / 90.) * .035; im = im + ((a * tex + lu) * mur1[..., 0])[..., None] * CREME * X("TEXTE", .50)
    # ---- le rayon de lune et sa poussière
    im = im + faisceau(E, cam, f, LUNE, FEN, bleu, X("RAYON", .011), A=A) + net * poussieres(E, cam, f, [((-9, 1.1, 3.6), bleu, 62.)], ((-2.7, -1.2, .5), (.2, 2.0, 2.4)), 700, (-.8, 0, 1.6), 2.0, .0007, X("POUSB", .20), graine=11, derive=(.0006, .0002, -.0004), tourb=.05, rmax=.02, A=A, eclaire=lune)
    im = bloom(im, X("HALO", .11), (3, 9, 28, 80), 30); return to_display(vignette(im, .20), os.environ.get("LOOK", "AgX - Medium High Contrast"), X("EXPO", 2.0))
def lune(p): d = np.asarray(LUNE) / np.linalg.norm(LUNE); k = (p[0] - FEN[0]) / d[0]; q = p - d * k; return float(k > 0 and FEN[1] < q[1] < FEN[2] and FEN[3] < q[2] < FEN[4] and abs(q[1] - (FEN[1] + FEN[2]) / 2) > .03)
