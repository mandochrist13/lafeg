"""Le tableau à volets de A14 et A16, dessiné en finition (numpy + OpenCV) : on change un texte ou un horaire sans recalculer une seule image dans Blender.
Blender calcule le meuble, les volets nus (noirs, satinés) et la lampe ; ici on pose les lettres et les volets qui tombent, éclairés par la même lampe (éclairement calculé, en watts Blender).
    etat(plan, t)                → pour chaque volet : (lettre qui part, lettre qui arrive, avancée de la chute de 0 à 1)
    texture(plan, t, oeil)       → le tableau vu de face (h, w, 3), lumière linéaire, flou de bougé compris
    poser(im, cam, plan, t)      → im + les volets, à leur place dans l'image
Textes, instants et mesures du meuble : bf_a14_commun.py. Lettres : Barlow Condensed SemiBold (licence libre OFL, lib/bf_a14), larges comme sur un vrai tableau de gare."""
import math, os, sys
import numpy as np
try: import cv2                                                                  # absent de Blender, qui ne lit ici que les mesures
except ImportError: cv2 = None
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bf_commun as K, bf_a14_commun as C
f4 = np.float32
ORDRE = " ABCDEFGHIJKLMNOPQRSTUVWXYZÉ0123456789,:%+"                             # ordre des volets sur le tambour, toujours parcouru dans le même sens (les minuscules de BGFIBourse sont à part)
DUREE = .062                                                                     # durée d'une chute (s)
PX = 1180                                                                        # finesse de la texture (pixels par mètre) : trois fois celle de l'image finale
MARGE = .012                                                                     # bord noir autour des volets dans la texture (m)
CREME, NOIR, BLEU = np.array((.80, .755, .655), f4), np.array((.020, .021, .023), f4), np.array((.014, .150, .330), f4)
LAMPE = dict(x0=-1.88, x1=.66, dy=.148, dz=.024, watts=4.4, larg=.022)          # ruban caché sous la casquette : bouts, écart devant les volets, hauteur au-dessus du rang du haut, puissance ; bf_veille.py le pose au même endroit
TEINTE = np.array((1.0, .77, .50), f4)                                             # couleur de la rampe (blanc chaud)
AMBIANTE = np.array((.010, .013, .018), f4)                                      # ce que la salle rend au tableau, lampe éteinte
_c = {}
# ---------------------------------------------------------------- lettres
def lettre(c):
    """masque (h, w) d'un volet entier portant la lettre c, 0..1, à PX pixels par mètre"""
    if c not in _c:
        from PIL import Image, ImageDraw, ImageFont
        w, h = int(round(C.VOLET_L * PX)), int(round(C.VOLET_H * PX)); q = 6; cap = C.CAP_L * PX * q; p = os.path.join(C.LIB, "BarlowCondensed-SemiBold.ttf"); F = ImageFont.truetype(p, 1000); b = F.getbbox("H"); F = ImageFont.truetype(p, int(round(1000 * cap / (b[3] - b[1])))); im = Image.new("L", (w * q * 2, h * q), 0); ImageDraw.Draw(im).text((w * q, h * q / 2 + cap / 2), c, font=F, fill=255, anchor="ms")
        a = np.asarray(im, f4) / 255; cols = np.where(a.max(0) > .02)[0]
        if len(cols):
            l = cols[-1] + 1 - cols[0]; m = (cols[-1] + 1 + cols[0]) / 2; k = min(.955, .905 * w * q / l); M = np.float32([[1 / k, 0, m - w * q / 2 / k], [0, 1, 0]]); a = cv2.warpAffine(a, M, (w * q, h * q), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP)      # les lettres larges (M, W, %) sont resserrées, comme sur les vrais volets
        else: a = a[:, :w * q]
        _c[c] = cv2.resize(a, (w, h), interpolation=cv2.INTER_AREA)
    return _c[c]
def _forme():
    """couverture d'un volet entier : coins arrondis, encoches des charnières, fente au milieu"""
    if "forme" not in _c:
        w, h = int(round(C.VOLET_L * PX)), int(round(C.VOLET_H * PX)); q = 4; a = np.zeros((h * q, w * q), np.uint8); r = int(.0035 * PX * q); W, H = w * q, h * q; cv2.rectangle(a, (r, 0), (W - r, H), 255, -1); cv2.rectangle(a, (0, r), (W, H - r), 255, -1)
        for x in (r, W - r):
            for y in (r, H - r): cv2.circle(a, (x, y), r, 255, -1)
        e = int(.0026 * PX * q); n = int(.0055 * PX * q); a[H // 2 - n:H // 2 + n, :e] = 0; a[H // 2 - n:H // 2 + n, W - e:] = 0; g = max(1, int(.0011 * PX * q)); a[H // 2 - g:H // 2 + g] = 0; _c["forme"] = cv2.resize(a, (w, h), interpolation=cv2.INTER_AREA).astype(f4) / 255
    return _c["forme"]
# ---------------------------------------------------------------- mécanique
def _programme(plan):
    """pour chaque changement : départ (s) et suite des lettres de chaque volet"""
    if ("prog", plan) not in _c:
        L = C.TEXTES[plan]; out = []; g = np.random.default_rng(16 if plan == "a16" else 14)
        for (_, A), (t, B) in zip(L, L[1:]):
            for r in range(C.RANG):
                a, b = A[r].ljust(C.COL)[:C.COL], B[r].ljust(C.COL)[:C.COL]
                for c in range(C.COL):
                    if a[c] == b[c]: continue
                    d = t + .010 * c + .030 * r + .025 * g.random(); fin = t + .34 + .0165 * c + .07 * r + .035 * g.random() if b[c] != " " else d + .24 + .30 * g.random(); n = max(4, int(round((fin - d) / DUREE))); i = ORDRE.find(b[c]); S = [ORDRE[(max(i, 0) - n + 1 + j) % len(ORDRE)] for j in range(n)]; S[-1] = b[c]; out.append((r, c, d, [a[c]] + S, c in _bleu(b)))
        _c["prog", plan] = out
    return _c["prog", plan]
def fin(plan, k=-1):
    """instant (s) où le dernier volet du changement k s'arrête"""
    T = [t for t, _ in C.TEXTES[plan]][1:]; P = _programme(plan); t0 = T[k]; t1 = T[T.index(t0) + 1] if T.index(t0) + 1 < len(T) else 1e9; return max(d + DUREE * (len(S) - 1) for _, _, d, S, _ in P if t0 <= d < t1)
def _bleu(ligne):
    """colonnes où est écrit BGFIBourse : volets bleus du logo"""
    i = ligne.find("BGFIBourse"); return range(i, i + 10) if i >= 0 else ()
def etat(plan, t):
    """(textes affichés [rang][colonne], volets bleus {(rang, colonne)}, {(rang, colonne): (lettre qui part, lettre qui arrive, avancée 0..1, bleu avant, bleu après)})"""
    D = [q for q in C.TEXTES[plan] if q[0] <= -5][0][1]; T = [list(r.ljust(C.COL)[:C.COL]) for r in D]; bl = {(r, c) for r in range(C.RANG) for c in _bleu(D[r])}; mv = {}
    for r, c, d, S, fb in _programme(plan):
        u = (t - d) / DUREE
        if u <= 0: continue
        i = int(u); avant = (r, c) in bl; bl.discard((r, c))
        if i >= len(S) - 1: T[r][c] = S[-1]; mv.pop((r, c), None); (bl.add((r, c)) if fb else None)
        else: T[r][c] = S[i + 1]; mv[r, c] = (S[i], S[i + 1], u - i, avant and i == 0, fb and i == len(S) - 2)
    return T, bl, mv
# ---------------------------------------------------------------- lumière de la rampe
def _source(): return C.ZS + C.TAB_Z0 + C.RANG * C.PAS_R + LAMPE["dz"]
def eclairement(X, Z):
    """éclairement (W/m², une couleur) sur le plan des volets, par la rampe (rectangle lumineux qui regarde le rang du bas)"""
    n = 48; xs = LAMPE["x0"] + (np.arange(n) + .5) / n * (LAMPE["x1"] - LAMPE["x0"]); dy, zl = LAMPE["dy"], _source(); vise = np.array((dy, -(zl - (C.ZS + C.TAB_Z0 + .06)))); vise /= np.linalg.norm(vise); A = LAMPE["larg"] * (LAMPE["x1"] - LAMPE["x0"]); Lr = LAMPE["watts"] / (math.pi * A); dz = Z[..., None] - zl; dx = X[..., None] - xs; r2 = dx * dx + dy * dy + dz * dz; cl = np.maximum((dy * vise[0] + dz * vise[1]) / np.sqrt(r2), 0); cs = dy / np.sqrt(r2); return (Lr * cl * cs / r2).sum(-1) * A / n
def _facteurs(th, r):
    """volet incliné de th (0 debout, pi rabattu) : (éclairement de la face avant, de la face arrière, éclat satiné de la face arrière), 1 = volet au repos"""
    zl = _source() - (C.ZS + C.TAB_Z0 + C.PAS_R * (C.RANG - 1 - r + .5)); l = np.array((LAMPE["dy"], zl)); l /= np.linalg.norm(l); nf = np.array((math.cos(th), -math.sin(th))); a = .10; f = a + (1 - a) * max(0, nf @ l) / l[0]; b = a + (1 - a) * max(0, -nf @ l) / l[0]; v = np.array((.985, .17)); h = l + v; h /= np.linalg.norm(h); e = math.exp(-(math.acos(max(-1, min(1, -nf @ h))) / .30) ** 2); return f, b, e
# ---------------------------------------------------------------- dessin
def _dim(): return int(round((C.COL * C.PAS_C + 2 * MARGE) * PX)), int(round((C.RANG * C.PAS_R + 2 * MARGE) * PX))
def _place(r, c): return (MARGE + C.PAS_C * (c + .5)) * PX, (MARGE + C.PAS_R * (r + .5)) * PX      # centre du volet dans la texture
def _face(c, fond):
    """réflectance (h, w, 3) et couverture d'un volet entier"""
    m = lettre(c)[..., None]; return fond * (1 - m) + CREME * m
def dessiner(plan, t, oeil):
    """réflectance x éclairement relatif (h, w, 3) du tableau à l'instant t exact"""
    T, bl, mv = etat(plan, t); W, H = _dim(); R = np.zeros((H, W, 3), f4); fo = _forme(); h, w = fo.shape; hh = h // 2
    for r in range(C.RANG):
        for c in range(C.COL):
            x, y = _place(r, c); x0, y0 = int(round(x - w / 2)), int(round(y - h / 2)); fond = BLEU if (r, c) in bl else NOIR
            if (r, c) not in mv: R[y0:y0 + h, x0:x0 + w] = _face(T[r][c], fond) * fo[..., None]; continue
            a, b, u, ba, bb = mv[r, c]; fa, fond = BLEU if ba else NOIR, BLEU if bb else NOIR; A, B = _face(a, fa) * fo[..., None], _face(b, fond) * fo[..., None]; th = math.pi * min(1.0, u / .86) ** 1.75; f, g, e = _facteurs(th, r)
            Q = np.concatenate([B[:hh], A[hh:]]).copy(); zl = _source() - (C.ZS + C.TAB_Z0 + C.PAS_R * (C.RANG - 1 - r + .5)); L = C.VOLET_H / 2; zs = L * math.cos(th) - L * math.sin(th) * zl / LAMPE["dy"]      # ombre du volet qui tombe sur le bas
            if zs < 0: n = min(h - hh, int(-zs * PX)); k = np.ones(h - hh, f4); k[:n] = .22; Q[hh:] *= cv2.GaussianBlur(k[:, None], (1, 0), sigmaX=1, sigmaY=5)[..., None]
            R[y0:y0 + h, x0:x0 + w] = Q
            # le volet qui tombe : projeté depuis l'œil sur le plan du tableau
            zc = C.ZS + C.TAB_Z0 + C.PAS_R * (C.RANG - 1 - r + .5); xc = C.TAB_X0 + C.PAS_C * (c + .5); pr = lambda px, s: ((px - oeil[0]) * (C.TAB_Y - oeil[1]) / (C.TAB_Y - s * math.sin(th) - oeil[1]) + oeil[0], (zc + s * math.cos(th) - oeil[2]) * (C.TAB_Y - oeil[1]) / (C.TAB_Y - s * math.sin(th) - oeil[1]) + oeil[2]); hx = C.VOLET_L / 2; P = [pr(xc - hx, 0), pr(xc + hx, 0), pr(xc + hx, L), pr(xc - hx, L)]; P = np.float32([((q[0] - xc) * PX + x - x0 + 6, (zc - q[1]) * PX + y - y0 + 12) for q in P]); av = P[2][1] < P[1][1]
            src, k, bord = (A[:hh], f, 0.0) if av else (B[hh:][::-1], g, e); sh = src.shape[0]; S = np.float32([(0, sh), (w, sh), (w, 0), (0, 0)]); Mq = cv2.getPerspectiveTransform(S, P); taille = (w + 12, h + 24); im = cv2.warpPerspective(src * f4(k) + f4(bord * .16) * fo[:hh, :, None], Mq, taille, flags=cv2.INTER_AREA); al = cv2.warpPerspective(np.where(fo[:hh] > .5, 1, 0).astype(f4), Mq, taille, flags=cv2.INTER_LINEAR)[..., None]
            ya, xa = max(0, y0 - 12), max(0, x0 - 6); yb, xb = min(H, y0 + h + 12), min(W, x0 + w + 6); s_ = np.s_[ya - y0 + 12:yb - y0 + 12, xa - x0 + 6:xb - x0 + 6]; R[ya:yb, xa:xb] = R[ya:yb, xa:xb] * (1 - al[s_]) + im[s_]
    return R
def texture(plan, t, oeil, obturateur=.5 / 24, n=9):
    """tableau éclairé (h, w, 3), lumière linéaire de la scène ; moyenne de n instants pendant l'ouverture de l'obturateur si des volets tournent"""
    W, H = _dim()
    if "eclairement" not in _c: x = C.TAB_X0 - MARGE + (np.arange(W) + .5) / PX; z = C.ZS + C.TAB_Z0 + C.RANG * C.PAS_R + MARGE - (np.arange(H) + .5) / PX; X, Z = np.meshgrid(x[::8], z[::8]); _c["eclairement"] = cv2.resize((3.2 * (eclairement(X, Z) / 3.2) ** .6).astype(f4), (W, H), interpolation=cv2.INTER_CUBIC)[..., None] / math.pi      # puissance .6 : le bois clair du cadre renvoie de la lumière vers le bas et les bouts
    ts = [t + (i + .5) / n * obturateur - obturateur / 2 for i in range(n)]; act = any(d - .03 < t < d + DUREE * len(S) + .03 for _, _, d, S, _ in _programme(plan)); cle = tuple("".join(q) for q in etat(plan, t)[0]) + (len(etat(plan, t)[1]),)
    if not act:
        if ("fixe", cle) not in _c: _c["fixe", cle] = dessiner(plan, t, oeil)
        R = _c["fixe", cle]
    else: R = sum(dessiner(plan, q, oeil) for q in ts) / n
    return R * (_c["eclairement"] * TEINTE + AMBIANTE)
def poser(im, cam, plan, t, obturateur=.5 / 24, gain=1.0):
    """ajoute les volets éclairés à l'image linéaire im (h, w, 3)"""
    h, w = im.shape[:2]; o = np.asarray(cam["matrix"], float)[:3, 3]; R = texture(plan, t, o, obturateur); H, W = R.shape[:2]; k = cam["fx"] * w; d = C.TAB_Y - o[1]; X0, Z1 = C.TAB_X0 - MARGE, C.ZS + C.TAB_Z0 + C.RANG * C.PAS_R + MARGE; sx, sy = cam["shift"]
    px = lambda X: ((X - o[0]) / d * cam["fx"] - sx + .5) * w; py = lambda Z: h / 2 - ((Z - o[2]) / d * cam["fx"] - sy) * w; x0, x1, y0, y1 = px(X0), px(X0 + W / PX), py(Z1), py(Z1 - H / PX); a, b, c, e = int(math.floor(x0)) - 1, int(math.ceil(x1)) + 1, int(math.floor(y0)) - 1, int(math.ceil(y1)) + 1; q = max(2, int(round(W / (x1 - x0)))); s = (x1 - x0) / W
    M = np.float32([[1 / (s * q), 0, (a - x0) / s + .5 / (s * q) - .5], [0, 1 / (s * q), (c - y0) / s + .5 / (s * q) - .5]]); G = cv2.warpAffine(R, M, ((b - a) * q, (e - c) * q), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP); G = cv2.resize(G, (b - a, e - c), interpolation=cv2.INTER_AREA); ya, yb, xa, xb = max(0, c), min(h, e), max(0, a), min(w, b)
    if ya < yb and xa < xb: im[ya:yb, xa:xb] += G[ya - c:yb - c, xa - a:xb - a] * f4(gain)
    return im
if __name__ == "__main__":
    import time; sys.path.insert(0, os.path.join(K.RACINE, "tools")); from finish import to_display
    print("fin A14", round(fin("a14"), 2), "A16", round(fin("a16", 0), 2), round(fin("a16", 1), 2)); O = []
    for plan, t in (("a14", 65.0), ("a14", 67.0), ("a14", 67.2), ("a14", 67.5), ("a14", 68.5), ("a16", 73.3), ("a16", 74.5), ("a16", 76.95), ("a16", 78.5)):
        u = C.avance(plan, t); t0 = time.time(); im = np.zeros((670, 1600, 3), f4) + .004; poser(im, C.camera(u), plan, t); print(plan, t, "%.2f s" % (time.time() - t0), "max", im.max()); O.append(to_display(im, "AgX - Medium High Contrast", .3)[470:640])
    cv2.imwrite(os.path.join(K.RACINE, "out", "bf_navire_tmp", "volets.png"), (np.concatenate(O, 0)[..., ::-1] * 255).astype(np.uint8))
