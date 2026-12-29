"""f09_ecran.py : finition des écrans du lot C (sans Blender) : flou de l'écran calculé d'après la caméra, pages qui défilent avec leur flou de bougé, passage d'une page à l'autre"""
import json, os, numpy as np, cv2
from ecrans import lire_page, defile, vers_image, pose_ecran, lin
FILM = "/tmp/claude-0/s/484716051818/scratchpad/feg26/ecrans/film_"; _P = {}


def encre(p, g=1.6):
    """les gris pâles d'une page (textes secondaires) plus soutenus, pour rester lisibles après le rendu des tons ; blanc et couleurs intacts"""
    a, b = p.max(-1), p.min(-1); w = np.clip(1 - 1.2 * (a - b) / np.maximum(a, 1e-4), 0, 1)[..., None]; return (p * (1 - w) + np.power(np.clip(p, 0, None), g) * w).astype(np.float32)


def gras(p, k=.75):
    """le texte sombre sur fond clair, un souffle plus gras (les traits d'un pixel de plus) : mêmes lettres, mais elles tiennent sur un téléphone ; photos, boutons et textes clairs intacts"""
    q = p[::4, ::4].min(-1); q = cv2.blur(q, (15, 15)); q = cv2.resize(q, (p.shape[1], p.shape[0]), interpolation=cv2.INTER_LINEAR); w = np.clip((q - .60) / .18, 0, 1)[..., None] * k; return (p * (1 - w) + cv2.erode(p, np.ones((3, 3), np.uint8)) * w).astype(np.float32)


def point(d, f):
    p = os.path.join(d, "point.json"); J = _P.get(p) or _P.setdefault(p, json.load(open(p))); return J[str(f)]


def flou_px(cam, d, f, nom, w, ancre=(0., 0., 0.)):
    """écart-type (pixels) du flou de mise au point au point « ancre » de l'écran « nom » (m, repère de l'appareil ; le centre par défaut) : cercle de diamètre A |z - s| / (z s), A = focale / ouverture"""
    k = d + nom; J = _P.get(k) or _P.setdefault(k, json.load(open(os.path.join(d, "ecrans.json")))[nom]); M = np.asarray(J["M"][str(f)]); l, s, N = point(d, f); _, z = vers_image(cam, (M[:3, 3] + M[:3, :3] @ np.asarray(ancre, float))[None], 10, 10); z = float(z[0]); return l / N * 1e-3 * abs(z - s) / (z * s) * cam["fx"] * w / 4


def bande(page, haut, coul):
    """bande d'état fixe, en haut de l'écran (la page défile dessous)"""
    p = page.copy(); p[:haut] = lin(np.array(coul, np.float32)); return p


def bougee(fonction, f, obt=.5, n=28):
    """moyenne de la page sur le temps de pose (demi-image) : fonction(f réel) → page"""
    a, b = fonction(f - obt / 2), None
    if n <= 1: return a
    r = a * 0.
    for t in np.linspace(-obt / 2, obt / 2, n): r += fonction(f + t) / n
    return r


def defile_bouge(T, y0, y1, h):
    """fenêtre de hauteur h d'une longue page pendant qu'elle défile de y0 à y1 : flou de bougé continu (moyenne glissante, sans images fantômes)"""
    a, L = min(y0, y1), abs(y1 - y0); k = max(1, int(round(L))); w = defile(T, a, h + k); return w[:h] if k == 1 else cv2.blur(w, (1, k), anchor=(0, 0), borderType=cv2.BORDER_REPLICATE)[:h]


def _cache(E, cam, f, d, nom, flou, cale):
    """1 là où quelque chose passe devant l'écran : bord franc de la cale (droite calculée, pas de dents), et ce qui est à plus de 12 mm devant"""
    k = d + nom; J = _P.get(k) or _P.setdefault(k, json.load(open(os.path.join(d, "ecrans.json")))[nom]); M = np.asarray(J["M"][str(f)]); h, w = E["rgb"].shape[:2]; m = np.zeros((h, w), np.float32); oeil = np.asarray(cam["matrix"])[:3, 3]
    if cale:
        a = np.radians(-9.); H = J["h"] + .0062; K = np.array([[1, 0, 0, 0], [0, np.cos(a), -np.sin(a), -.0062], [0, np.sin(a), np.cos(a), .012], [0, 0, 0, 1.]]) @ np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, H / 2], [0, 0, 0, 1.]]); P = np.array([(-.046, -.0119, .0300, 1), (.046, -.0119, .0300, 1)]) @ (M @ np.linalg.inv(K)).T; q, z = vers_image(cam, P[:, :3], h, w)
        if z.min() > .01: t = q[1] - q[0]; t = t / np.linalg.norm(t); y, x = np.mgrid[0:h, 0:w].astype(np.float32); m = np.clip(.5 + (y - q[0][1]) * t[0] - (x - q[0][0]) * t[1], 0, 1).astype(np.float32)
    if E.get("pos") is not None:
        n = M[:3, :3] @ np.array([0, -1., 0]); C = M[:3, 3] + n * -J["y"]; R = E["pos"] - oeil; dd = np.linalg.norm(R, axis=-1) + 1e-9; den = (R / dd[..., None]) @ n; t = np.dot(C - oeil, n) / np.where(np.abs(den) < 1e-6, 1e-6, den); m = np.maximum(m, cv2.GaussianBlur(((dd < t - .012) & (np.abs(E["pos"]).sum(-1) > 0)).astype(np.float32), (0, 0), .6))
    return cv2.GaussianBlur(m, (0, 0), flou) if flou > .3 else m


def _pastille_noire(im, cam, f, d, nom, flou, reste=.22):
    """la pastille de la caméra, sur un écran allumé, est vraiment noire à l'image : on y éteint le voile du halo et les reflets du verre"""
    k = d + nom; J = _P.get(k) or _P.setdefault(k, json.load(open(os.path.join(d, "ecrans.json")))[nom])
    if not J["pastille"]: return im
    M = np.asarray(J["M"][str(f)]); h, w = im.shape[:2]; r, c = .0028, .0067; t = np.linspace(0, np.pi, 16); P = [(-c - r * np.sin(a), J["y"], J["h"] / 2 - .0050 + r * np.cos(a)) for a in t] + [(c + r * np.sin(a), J["y"], J["h"] / 2 - .0050 - r * np.cos(a)) for a in t]; q, z = vers_image(cam, np.array(P) @ M[:3, :3].T + M[:3, 3], h, w)
    if z.min() < .01 or q[:, 1].max() < 0 or q[:, 1].min() > h: return im
    m = np.zeros((h, w), np.uint8); cv2.fillPoly(m, [np.round(q * 16).astype(np.int32)], 255, cv2.LINE_AA, 4); m = cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), max(flou, .5)); return im * (1 - (1 - reste) * m[..., None])


def ecran_net(E, cam, f, d, nom, page, force, w, halo, garde=.85, cale=True, ancre=(0., 0., 0.)):
    """pose la page puis le halo, sans que le halo de la page blanche ne grise son propre texte. halo : fonction image → image (bloom). cale : le bas de l'écran est pris dans la cale de pose_tel"""
    flou = flou_px(cam, d, f, nom, w, ancre); vu = 1 - _cache(E, cam, f, d, nom, flou, cale)[..., None]; V = {"rgb": np.zeros_like(E["rgb"])}; im = E["rgb"] + pose_ecran(V, cam, f, d, nom, page, force, flou) * vu; h = halo(im); m = pose_ecran(V, cam, f, d, nom, np.ones((64, 32, 3), np.float32), 1., flou)[..., :1].clip(0, 1) * vu * garde; return _pastille_noire(h * (1 - m) + im * m, cam, f, d, nom, flou)


def _suit_le_proche(E, cam, r, seuil=1.06):
    """positions où le liseré de r px (à 1600) autour de chaque objet proche prend la profondeur de cet objet"""
    from finish import cam_rays
    P = E["pos"]; h, w = P.shape[:2]; o = np.asarray(cam["matrix"], float)[:3, 3]; d = cam_rays(cam, h, w)[0]; d = d / np.linalg.norm(d, axis=-1, keepdims=True); z = np.where(np.abs(P).sum(-1) < 1e-6, 6e4, np.linalg.norm(P - o, axis=-1)).astype(np.float32); k = max(1, int(round(r * w / 1600)))
    q = cv2.erode(z, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * k + 1, 2 * k + 1))); return dict(E, pos=np.where((z > q * seuil)[..., None], o + d * q[..., None], P).astype(np.float32))


def liseres(E, voisines, f, lit=None, r=8.):
    """images sautées (crochet « recompose » de tools/suivi.py) : autour d'un objet proche, le pixel mêlé a la profondeur du fond ; il restait en arrière et traçait un fil le long du téléphone et des copeaux. Ici ce liseré suit l'objet. Les positions rendues restent celles du calcul d'origine (la cale devant l'écran en dépend)."""
    from milieu_flou import milieu
    (u, Eu, cu), (v, Ev, cv_), ct = voisines; R = milieu(_suit_le_proche(Eu, cu, r), cu, _suit_le_proche(Ev, cv_, r), cv_, ct, (f - u) / (v - u)); return dict(E, **{k: R[k] for k in R if k != "pos"})
