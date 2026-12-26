"""Finition du plan bf_a17 « Plus d'un sur dix ». Blender a calculé le navire et le quai en une fois, deux groupes de lumières : « ciel » (l'aube de A18) et « lampes ».
Ici, à chaque image : dosage des deux lumières, texte peint sur le quai (TEXTE dans bf_a17_commun.py : on peut le changer sans recalculer), lampadaires et mer de A18, éclat du phare, un point et un halo par lampe,
flou de mouvement de la montée, étalonnage de A18, et la brume du raccord (bf_a17_brume.py)."""
import sys, os; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")]
from finish import *
import reproj as RP, bf_etoile as ET, bf_a17_commun as C, bf_a18_mer as M, bf_a18_fini as A18
from bf_a18_mer import pas_, mel, nappe
from bf_debruit import groupes
from bf_a17_brume import voile_brume
K = C.K; K18 = C.K18; GRAIN = .010; f4 = np.float32; E_CIEL, FEU = A18.E_CIEL, A18.FEU
COUL = np.array((1.0, .56, .20), f4); OR = np.array((1.0, .85, .56), f4)            # couleur des halos ; teinte ajoutée aux lampes (or plutôt que crème sous la courbe AgX)
def doux(t, a, b): return float(pas_(np.float64(t), a, b))


# ------------------------------------------------------------------ dosage : le ciel monte vers celui de A18 ; les lampes restent le plus clair de l'image
def dosage(t):
    """(ciel, lampes posées sur les fonds, points des lampes, exposition en diaphragmes)"""
    gc = .27 + .07 * doux(t, 79.5, 80.6) + .22 * doux(t, 80.9, 82.25); kl = mel(1.0, .90, doux(t, 79.6, 80.4)); return gc, kl, 1.0, .98
def horloge(t):
    """l'horloge du phare de A18, à peine décalée pour que l'éclat fort passe sur notre fanal à 79,8 et l'éclat faible à 81,3 ; le décalage s'efface sous la brume"""
    return K18.angle(t - .185 * (1 - doux(t, 81.6, 82.25)))


# ------------------------------------------------------------------ le texte peint sur le quai
PEINTURE = np.array((1.16, 1.15, 1.10), f4)                              # blanc de marquage, un peu plus clair que nature pour rester lisible sur un téléphone
_tx = {}
def peinture(px=64):
    """(couverture de la peinture, x0, y1, px) : texture dans le repère du quai, un peu usée"""
    if "m" not in _tx:
        from PIL import Image, ImageDraw, ImageFont
        F = ImageFont.truetype(K.LATO_G, 1000); em = C.LONG / (F.getlength(C.TEXTE) / 1000); F = ImageFont.truetype(K.LATO_G, int(round(em * px))); W, H = int(C.LONG * px) + 2 * px, int(em * 1.12 * px); im = Image.new("L", (W, H), 0); ImageDraw.Draw(im).text((px, int(.86 * em * px)), C.TEXTE, font=F, fill=255, anchor="ls"); m = np.asarray(im, f4) / 255
        r = np.random.default_rng(8)
        def b(s): g = cv2.resize(r.normal(size=(int(H / s) + 3, int(W / s) + 3)).astype(f4), (W, H), interpolation=cv2.INTER_CUBIC); return g / g.std()
        fin = .55 * b(4) + .5 * b(9) + .45 * b(22); gros = b(70) + .7 * b(190); eclats = pas_(fin + .42 * gros, 1.42, 1.78); passe = .93 + .055 * np.clip(gros, -1.5, 1.5) * .6
        bord = cv2.GaussianBlur(m, (0, 0), .035 * px); m = pas_(bord + .055 * fin, .40, .62); _tx["m"] = (m * (1 - .62 * eclats) * passe).astype(f4); _tx["i"] = (C.XC - C.LONG / 2 - 1.0, C.LIGNE + .86 * em * px / px, px, em)
    return (_tx["m"], *_tx["i"])
def texte(cam, h, w, ss=3):
    """couverture du texte à l'écran, en vraie perspective, suréchantillonnée"""
    m, x0, y1, px, em = peinture(); H, W = m.shape; q = np.array([(x0, y1, C.QUAI_Z), (x0 + W / px, y1, C.QUAI_Z), (x0 + W / px, y1 - H / px, C.QUAI_Z), (x0, y1 - H / px, C.QUAI_Z)]); e = np.array([ET.bord(cam, p, h, w) for p in q])
    if (e[:, 2] < .5).any() or e[:, 1].min() > h or e[:, 0].max() < 0: return np.zeros((h, w), f4)
    v0, v1 = max(0, int(e[:, 1].min()) - 2), min(h, int(e[:, 1].max()) + 3)
    if v1 <= v0: return np.zeros((h, w), f4)
    ech = (e[1, 0] - e[0, 0]) * ss / W; mm = m if ech > .8 else cv2.GaussianBlur(m, (0, 0), .42 / ech); D = np.float32([((x) * ss - .5, (y - v0) * ss - .5) for x, y, _ in e]); G = cv2.getPerspectiveTransform(np.float32([(-.5, -.5), (W - .5, -.5), (W - .5, H - .5), (-.5, H - .5)]), D); z = cv2.warpPerspective(mm, G, (w * ss, (v1 - v0) * ss), flags=cv2.INTER_LINEAR); out = np.zeros((h, w), f4); out[v0:v1] = cv2.resize(z, (w, v1 - v0), interpolation=cv2.INTER_AREA); return out


# ------------------------------------------------------------------ taches de lumière (lampes) avec le flou de la montée
def taches(h, w, A, B, q, amp, pas=1.3, maxi=150):
    """gaussiennes d'écart q (px) et de sommet amp (n, 3), promenées de A à B (n, 2) pendant l'ouverture"""
    out = np.zeros((h, w, 3), f4); q = np.asarray(q, float)
    if not len(q): return out
    cl = np.round(np.log(np.maximum(q, 1e-3)) / math.log(1.22)).astype(int)
    for c in np.unique(cl):
        s = cl == c; qm = float(np.exp(np.log(q[s]).mean())); k = max(1, int(qm / 2.2)); a, b, am = A[s] / k, B[s] / k, amp[s]; sg = qm / k; n = int(np.clip(np.hypot(*(b - a).T).max() / max(pas, .5 * sg), 1, maxi)); hk, wk = h // k + 2, w // k + 2; T = np.zeros((hk * wk, 3)); g = int(4 * sg) + 2
        for i in range(n):
            p = a + (b - a) * ((i + .5) / n) - .5; x, y = p[:, 0], p[:, 1]; ok = (x > -g) & (x < wk + g) & (y > -g) & (y < hk + g); x, y, e = np.clip(x[ok], 0, wk - 1.001), np.clip(y[ok], 0, hk - 1.001), am[ok] / n * np.where((x[ok] < 0) | (x[ok] > wk - 1) | (y[ok] < 0) | (y[ok] > hk - 1), 0, 1)[:, None]; xi, yi = x.astype(int), y.astype(int); fx, fy = x - xi, y - yi
            for dy, wy in ((0, 1 - fy), (1, fy)):
                for dx, wx in ((0, 1 - fx), (1, fx)): np.add.at(T, (yi + dy) * wk + xi + dx, e * (wx * wy)[:, None])
        T = cv2.GaussianBlur((T.reshape(hk, wk, 3) * (2 * math.pi * sg * sg)).astype(f4), (0, 0), sg, borderType=cv2.BORDER_CONSTANT); out += T[:h, :w] if k == 1 else cv2.warpAffine(T, np.float32([[k, 0, (k - 1) / 2], [0, k, (k - 1) / 2]]), (w, h), flags=cv2.INTER_LINEAR)
    return out
def ecran(P, f, w, h): return C.ecran(P, f, w, h)
def points(f, h, w, P, kp):
    """les 751 lampes et la nôtre : un coeur, une lueur, un halo ; forces et teintes à elles, flamme qui vit un peu. Une lampe cachée par une paroi ne brille pas"""
    L = np.vstack([C.LAMPES + np.c_[np.zeros((C.NL, 2)), .17 * C.L_ECH], C.FANAL + (0, 0, .17)]); fo = np.r_[C.L_FORCE, 1.25]; te = np.vstack([C.L_TEINTE, (1, 1, 1)]); t = float(C.temps(f)); r = np.random.default_rng(4); ph, om = r.random(len(L)) * 6.28, r.uniform(9, 22, len(L)); fo = fo * (1 + .055 * np.sin(om * t + ph) + .035 * np.sin(2.3 * om * t + 2 * ph))
    q = ecran(L, f, w, h); d = q[:, 2]; ok = (d > .15) & (q[:, 0] > -400) & (q[:, 0] < w + 400) & (q[:, 1] > -400) & (q[:, 1] < h + 400); o = np.array(C.position(f)); xi, yi = np.clip(q[:, 0].astype(int), 0, w - 1), np.clip(q[:, 1].astype(int), 0, h - 1); D = np.linalg.norm(P - o.astype(f4), axis=-1); dl = np.linalg.norm(L - o, axis=1); vis = np.where((q[:, 0] >= 0) & (q[:, 0] < w) & (q[:, 1] >= 0) & (q[:, 1] < h), D[yi, xi] > dl - .42, 1.0); A, B = ecran(L, f - .25, w, h), ecran(L, f + .25, w, h); s = ok & (vis > 0) & (A[:, 2] > .1) & (B[:, 2] > .1)
    if not s.any() or kp <= 0: return np.zeros((h, w, 3), f4)
    A, B, d, fo, te = A[s, :2], B[s, :2], d[s], fo[s], te[s]; m = C.focale(f) / 36 * w / d; z = 1.0; c = (COUL * te)[..., :]; blanc = np.array((1, .74, .40)); q0 = np.maximum(.052 * m, .62 * w / 1600); e0 = np.minimum((.052 * m / q0) ** 2, 1) ** .55
    return kp * (taches(h, w, A, B, q0, (blanc * te) * (fo * e0 * 5.2)[:, None]) + taches(h, w, A, B, np.maximum(.17 * m, 1.6 * w / 1600), c * (fo * .11)[:, None]) + taches(h, w, A, B, .85 * m, c * (fo * .0024)[:, None]))


# ------------------------------------------------------------------ lampadaires (loi de A18) et éclat du phare
def lampadaires(P, alb, cam, h, w):
    G, A = np.zeros((h, w, 3), f4), np.zeros((h, w, 3), f4); px = cam["fx"] * w
    for x, y, z in C.TETES:
        a, b, dz = ET.bord(cam, (x, y, z), h, w)
        if dz < 1 or not (-300 < a < w + 300 and -300 < b < h + 300): continue
        d = P - np.array((x, y, z), f4); r2 = (d * d).sum(-1) + .3; c = np.maximum(-d[..., 2], 0) / np.sqrt(r2); G += (62.0 * c ** 1.3 * (.25 + .75 * c) / r2 * np.clip(1 - np.sqrt(r2) / 34, 0, 1))[..., None] * FEU; A18.halo(A, a, b, max(.9, .17 * px / dz), FEU * 2.0); A18.halo(A, a, b, .75 * px / dz, FEU * .22); A18.halo(A, a, b, 3.6 * px / dz, FEU * .050)
    return G * alb / math.pi, A
def eclat(P, N, alb, t):
    """la lumière froide du phare passe sur le navire d'est en ouest : montée brève, traîne douce ; ce que les conteneurs cachent reste sombre"""
    an = horloge(t); cap = np.arctan2(P[..., 0], P[..., 1]); u = np.mod(an - cap + math.pi / 8, math.pi / 4) - math.pi / 8; n = np.floor((an - cap + math.pi / 8) / (math.pi / 4)); fort = np.mod(n, 2) == 0; s = u / (2 * math.pi / 12); g = np.where(s < 0, np.exp(-(s / .11) ** 2), .70 * np.exp(-(s / .16) ** 2) + .30 * np.exp(-np.maximum(s, 0) / .30)); d = np.array((0, 0, K.H_FEU), f4) - P; r = np.linalg.norm(d, axis=-1); c = np.maximum((N * d).sum(-1) / np.maximum(r, 1), 0) * .8 + .10
    haut = np.where(P[..., 1] < C.QUAI_N + .3, .10, mel(.30, 1.0, pas_(P[..., 2], 7.6, 9.6))); return (np.where(fort, 1.0, .40) * g * c * haut)[..., None].astype(f4) * alb / math.pi * np.asarray(K.BLANC, f4) * 7.0


# ------------------------------------------------------------------ image
def fini(E, cam, f, d_):
    h, w = E["rgb"].shape[:2]; t = float(C.temps(f)); al = np.clip(E["alpha"], 0, 1).astype(f4); P = E["pos"] if E.get("suite") else RP.fill_pos(E, cam)[0]; G = E.get("G") or groupes("%s/%04d.exr" % (d_, f), ("ciel", "lampes"), True); ia = 1 / np.maximum(al, .02)[..., None]; gc, kl, kp, ex = dosage(t); o = np.asarray(cam["matrix"], f4)[:3, 3]
    alb = np.clip(G["albedo"] * ia, .01, .92).astype(f4); N_ = G.get("normal"); N_ = np.zeros_like(P) + np.array((0, 0, 1), f4) if N_ is None else N_; L_ = (G["ciel"] * gc + G["lampes"] * kl * OR) * ia
    # le texte peint : la peinture remplace la couleur du béton, sous la même lumière
    tx = texte(cam, h, w)
    quai = ((np.abs(P[..., 2] - C.QUAI_Z) < .06) & (P[..., 1] < C.QUAI_N - .43)).astype(f4)
    lamp, tetes = lampadaires(P, alb, cam, h, w); L_ = L_ + lamp + eclat(P, N_, alb, t)
    if tx.max() > 0: tx = tx * quai; lum = alb.mean(-1); gr = np.clip(lum / np.maximum(cv2.GaussianBlur(lum, (0, 0), 7 * w / 1600), .02), .6, 1.35) ** .55; blanc = PEINTURE * gr[..., None]; base = cv2.GaussianBlur(alb, (0, 0), 2.2 * w / 1600); L_ = L_ * (1 - tx[..., None]) + tx[..., None] * cv2.GaussianBlur(L_, (0, 0), 2.2 * w / 1600) / base * blanc
    # la mer de A18, là où Blender n'a rien vu
    dehors = al < .985
    if dehors.any():
        rays, _ = cam_rays(cam, h, w); k0 = o[2] / np.maximum(-rays[..., 2], 1e-3); X, Y = (o[0] + rays[..., 0] * k0).astype(f4), (o[1] + rays[..., 1] * k0).astype(f4); Lm, _ = M.mer(1 + (t - 82.25) * 24, t, X, Y, float(o[2]) / (cam["fx"] * w), np.full((h, w, 3), .06, f4), E_CIEL * gc, np.zeros(3, f4), np.zeros((h, w), f4), E_CIEL * gc / math.pi)
        dn = np.maximum(np.abs(Y - C.YC) - C.demi(np.clip(X, C.ETRAVE, C.CHATEAU[1])), 0); dq = np.maximum(Y - C.QUAI_N, 0); om = (1 - .62 * np.exp(-dn / 1.5)) * (1 - .55 * np.exp(-dq / .9)); L_ = L_ * al[..., None] + Lm * om[..., None].astype(f4) * (1 - al[..., None]); P = np.where((al < .5)[..., None], np.stack([X, Y, 0 * X], -1), P).astype(f4)
    dist = np.linalg.norm(P - o, axis=-1); T = np.exp(-np.maximum(dist - 12, 0) * .00125)[..., None]; L_ = L_ * T + E_CIEL * gc / math.pi * .92 * (1 - T)                                # l'air du matin
    a, b = C.cam(f - .25, w, h), C.cam(f + .25, w, h); L_ = RP.motion_blur(L_.astype(f4), P.astype(f4), a, b, 2.0, 41 if 9 <= f <= 30 else 13, 190 * w / 1600, 9 if 9 <= f <= 30 else 1)
    vert = pas_(math.cos(C.penche(f)), .80, .97); L_ = L_ + points(f, h, w, P, kp * float(vert)) + tetes * .96
    an = horloge(t); FX = ET.faisceaux(cam, h // 2, w // 2, (0, 0, K.H_FEU), an, force=.80 * doux(t, 79.9, 80.4), portee=420., air=4000.) if t > 79.9 else 0; L_ = L_ + (cv2.resize(FX, (w, h), interpolation=cv2.INTER_LINEAR) if t > 79.9 else 0)
    L_ = bloom(L_.astype(f4), .055); L_ = aberration(vignette(L_, .16), .4); y = np.clip(to_display(L_.astype(f4), "AgX - Medium High Contrast", ex), 0, 1).astype(f4); return voile_brume(y, t)
