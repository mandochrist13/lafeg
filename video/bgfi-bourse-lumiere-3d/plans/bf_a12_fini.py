"""Finition de A12. Cinq lumières séparées (lampes : ce qu'on voit briller ; chaud : ce que la grappe éclaire ; mur : ce qu'elle éclaire sur le mur ; froid : la nuit ; etoile : l'éclat), nettoyées une à une (bf_debruit). La lumière chaude monte sur le mur : les capots des lampes coupent ce qui part vers le haut, le bord de lumière monte donc avec la charge."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from finish import *
import bf_commun as K, bf_a12_commun as P
from bf_debruit import groupes
COUCHES = ("chaud", "mur", "lampes", "froid", "etoile"); GRAIN = .012; f4 = np.float32; val = lambda k, d: float(os.environ.get(k, d)); _C = {}
def sm(x, a, b): u = np.clip((x - a) / (b - a), 0, 1); return u * u * (3 - 2 * u)
def couches(f, d):
    return groupes("%s/%04d.exr" % (d, f), COUCHES, True)
def part(E, fond):
    """part de matière dans chaque pixel, 0 : ciel seul (les calculs d'avant 7 h 30 n'ont pas la transparence : tout ou rien)"""
    a = E["alpha"]; return (~fond).astype(f4) if fond.any() and float(a[fond].mean()) > .5 else np.clip(a, 0, 1).astype(f4)
def ciel(cam, h, w, t):
    """bande de ciel au-dessus du mur : vraies étoiles du nord, vues du quai, brume bleue ; elle s'éclaire un peu quand le faisceau passe"""
    if "c" not in _C:
        from bl_ciel import Ciel
        _C["c"] = Ciel(fond=False)
    M = np.array(cam["matrix"]); a = -M[:3, 2]; az, alt = math.degrees(math.atan2(a[0], a[1])), math.degrees(math.asin(a[2])); fov = math.degrees(2 * math.atan(.5 / cam["fx"])); im, d, _ = _C["c"].vue(az, alt, fov, w, h, lst=12.5, expo=1., haze=1.0); n1, n2 = K.eclat(t); return im * 3.2 + np.array([.0050, .0145, .0400], f4) * (.55 + 1.3 * n1 + .5 * n2) * np.exp(-np.maximum(d[..., 2:3], 0) / .22)
def flou(im, X, fond, cam, f, d, ouverture=.5, n=21, borne=46.):                       # 7 copies ne suffisent pas pendant le recul rapide : les bras et les bandes claires se coupaient en fines rayures
    """flou de bougé d'un obturateur à 180° : l'appareil recule vite, la charge monte ; trajets calculés point par point"""
    from reproj import project, grid
    def voisin(i):
        try: c = load_cam(d + "/cams.json", i); return c if "matrix" in c else None
        except Exception: return None
    a, b = voisin(f - 1), voisin(f + 1)
    if a is None and b is None: return im                                              # épreuve isolée : les appareils voisins ne sont pas connus
    h, w = im.shape[:2]; t = P.T(f); o = np.asarray(cam["matrix"], f4)[:3, 3]; R, _ = cam_rays(cam, h, w); X = np.where(fond[..., None], o + R * 900., X).astype(f4); x0, y0, _ = project(X, cam, h, w); xa, ya = project(P.bouge_charge(X, t, t - 1 / 24), a, h, w)[:2] if a else (x0, y0); xb, yb = project(P.bouge_charge(X, t, t + 1 / 24), b, h, w)[:2] if b else (x0, y0); ouverture = ouverture * (1 if a and b else 2); vx, vy = (xb - xa) * .5 * ouverture, (yb - ya) * .5 * ouverture; v = np.hypot(vx, vy); k = np.minimum(1, borne / np.maximum(v, 1e-3)); vx, vy = cv2.GaussianBlur((vx * k).astype(f4), (0, 0), 1.6), cv2.GaussianBlur((vy * k).astype(f4), (0, 0), 1.6)
    if np.percentile(v, 98) < .35: return im
    gx, gy = grid(h, w); s = np.zeros_like(im)
    for i in range(n): u = (i + .5) / n - .5; s += cv2.remap(im, gx + vx * u, gy + vy * u, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return s / n
def sans_lettres(ims, al, mur, M, xm, zm, ech, xo=0.):
    """tant que la lumière ne les touche pas (M = 0), les lettres et leur ombre n'existent pas : le mur voisin les recouvre, lumière par lumière (ims), avant que le bord de lumière ne soit posé. On ne lit rien avant l'heure, et rien ne se devine. ech : pixels par mètre sur le mur"""
    z = np.zeros(al.shape, bool); h, w = al.shape
    for (_, z0, _), la, hh in zip(P.TXT.values(), (13.32, 7.43, 8.46), (1.20, 1.20, .84)): z |= (np.abs(xm - P.XT) < la / 2 + .3) & (zm > z0 - .2) & (zm < z0 + hh + .2)
    z &= mur
    if not (z & (M < .995)).any(): return ims
    r = max(1, int(round(.11 * ech))); m = cv2.dilate(((al > .155) & z).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))); e = max(1, int(round(.11 * ech))); m = cv2.dilate(m, np.ones((1, e + 1), np.uint8), anchor=(e, 0)).astype(f4) * z; q = (mur * (1 - m))[..., None].astype(f4); u = (xm + 24.9) / 3.05; joint = (1 - min(1., .030 * ech) * .62 * np.exp(-.5 * (np.abs(u - np.round(u)) * 3.05 / max(.012, .45 / ech)) ** 2))[..., None]; dj = np.abs(u - np.round(u)) * 3.05 * ech; lj = .055 * ech / 2; fj = lambda v: 1 / (1 + np.exp(np.clip(-v / .30, -60, 60))); joint = np.where((np.abs(xm - xo) > 8.5)[..., None], (1 - .95 * np.clip(fj(lj - dj) + fj(lj + dj) - 1, 0, 1)).astype(f4)[..., None], joint).astype(f4)      # le joint entre deux panneaux (celui de gauche, vu de côté, est plus large et plus noir) passe derrière les lettres : il continue
    a = cv2.GaussianBlur(q, (0, 0), .15 * ech)[..., None]; k = max(1, int(ech / 14)); g = lambda v: cv2.resize(cv2.GaussianBlur(cv2.resize(v, (max(2, w // k), max(2, h // k)), interpolation=cv2.INTER_AREA), (0, 0), .55 * ech / k), (w, h), interpolation=cv2.INTER_LINEAR); gq = np.maximum(g(q)[..., None], 1e-5); g_ = (cv2.GaussianBlur(m, (0, 0), .8) * (1 - M) * mur)[..., None].astype(f4); S = []
    for im in ims: iq = im * q; S.append(im * (1 - g_) + (cv2.GaussianBlur(iq, (0, 0), .15 * ech) + .03 * g(iq) / gq) / (a + .03) * joint * g_)
    return S
def sol_doux(c, z, fond, borne=.42):
    """tant que la charge est au ras du quai, ses lampes brûlent le béton juste dessous : au sol, la lumière chaude plafonne en douceur (comme si on posait pour le sol), pour que l'œil reste sur la charge et sur le mur"""
    l = cv2.GaussianBlur(np.minimum(c, 8.) @ np.array([.2126, .7152, .0722], f4), (0, 0), c.shape[1] / 150); s = (1 - sm(z, .04, .16)) * ~fond; return (1 - s + s * (1 + (l / borne) ** 3) ** (-1 / 3)).astype(f4)
def fini(E, cam, f, d):
    t = P.T(f); G = E.get("G") or couches(f, d); h, w = G["chaud"].shape[:2]; X = E["pos"]; x, y, z = X[..., 0], X[..., 1], X[..., 2]; n1, n2 = K.eclat(t); fond = np.abs(X).sum(-1) < 1e-6; mur = (y > -.20) & ~fond; zc = P.z_charge(t)
    # ------------------------------------------------ le bord de lumière sur le mur
    dr, o = cam_rays(cam, h, w); dr = dr / np.linalg.norm(dr, axis=-1, keepdims=True); q = -(o[1] + .04) / np.maximum(dr[..., 1], 1e-3); xm, zm = o[0] + dr[..., 0] * q, o[2] + dr[..., 2] * q      # le point du mur derrière chaque pixel, même au bord d'un objet : pas de liseré
    fr = P.front(t); dx = xm - P.CX; mo = (np.sqrt(P.CY ** 2 + dx ** 2) + P.CY) * .055; bord = fr + mo - .30 + .05 * np.sin(xm * .9 + 1.3) + .03 * np.sin(xm * 2.3); pb, ph = P.penombre(t); M = 1 - sm(zm, bord - pb, bord + ph); al = G["albedo"].mean(-1); le = sm(al, .22, .48) * mur
    haut = zc + P.DIM[2]; Mg = 1 - .80 * sm(z, haut + .5, haut + 3.2); K_ = np.where(fond, 1, Mg); chaud = G["chaud"] * (K_ * sol_doux(G["chaud"], z, fond))[..., None] * val("CHAUD", 1.); pan = G["mur"] * (1 + (val("LETTRES", 1.5) - 1) * le * sm(np.abs(dx), 2, 13))[..., None] * val("CHAUD", 1.)
    froid = G["froid"] * (1 - le * (1 - (.22 + .78 * M)))[..., None] * val("FROID_", 1.45) * (1 + 1.2 * (1 - P.recul(t))); et = G["etoile"] * (n1 + .45 * n2) * val("ECLAT", 1.1) * (1 - .8 * le)[..., None]; va = val("VACILLE", 0.); la = G["lampes"] * (val("LAMPE", 1.) * P.eclat_lampes(t) * (P.vacille(X, t, va)[..., None] if va else 1.)) * np.array([1., 1. - .10 * P.recul(t), 1. - .30 * P.recul(t)], f4); tt = np.array([1., 1.045, .97], f4); im, pan = sans_lettres([(chaud * tt + froid + et + la).astype(f4), (pan * tt).astype(f4)], al, mur, M, xm, zm, w * cam["fx"] / max(-float(o[1]), 1.), float(o[0])); im = im + pan * (.035 + .965 * M)[..., None].astype(f4)
    if fond.any(): m = part(E, fond)[..., None]; im = np.where(m > .004, im, 0) + ciel(cam, h, w, t) * (1 - m)
    # ------------------------------------------------ l'air humide autour de la charge : lumière diffusée le long du regard, arrêtée par ce qui est derrière
    D = np.where(fond, 26., np.sqrt(((X - o) ** 2).sum(-1))); c = np.array([P.CX, P.CY - .9, zc + P.DIM[2] * .45]) - o; s0 = (dr * c).sum(-1); q = np.maximum((c * c).sum() - s0 ** 2, 0); H = np.sqrt(q + 1.9 ** 2); air = (np.arctan((D - s0) / H) + np.arctan(s0 / H)) / H; im = im + (air * (2.3 / H) ** .85 * val("AIR", .040))[..., None] * np.array([1., .62, .30], f4)
    v = np.linspace(0, 1, h)[:, None] * np.ones((1, w)); u = np.linspace(0, 1, w)[None] * np.ones((h, 1)); im = im + (np.exp(-v / .55) * np.exp(-u / .75) * (n1 + .45 * n2) * val("VOILE", .010))[..., None].astype(f4) * K.BLANC.astype(f4)      # le faisceau passe au-dessus du mur : un voile froid dans l'air, le temps de l'éclat
    im = flou(im.astype(f4), X, fond, cam, f, d); im = bloom(im, val("BLOOM", .10), (3, 10, 34, 120), 30); im = vignette(im, .22); return to_display(im, "AgX - Medium High Contrast", val("EXPO", .75))
