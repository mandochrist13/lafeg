"""ecrans.py : pose une capture d'écran NETTE sur un écran éteint du décor, au moment de la finition (texte lisible, défilement libre, aucun calcul de plus).
Dans le plan : appareil créé avec force=0 (écran noir : seuls ses reflets sont calculés) ; ajouter une petite lumière « area » de la couleur moyenne de la page si l'écran doit éclairer autour ;
  run(…, before=lambda d: note_ecrans(d, {"tel": T}, DERNIERE))          # note_ecrans est dans plans/ch_outils.py ; écrit <d>/ecrans.json
Dans la finition, AVANT bloom et to_display :
  from ecrans import *
  page = lire_page(".../membre_film.png", y0=0, h=3376)                 # fenêtre visible, en pixels de la capture → lumière linéaire
  im = pose_ecran(E, cam, f, d, "tel", page, force=.9, flou=0.)
defile(im, y, h) : fenêtre de hauteur h à partir de y (fraction de pixel admise) dans une longue capture."""
import json, os, numpy as np, cv2
_J = {}


def lin(x): x = np.asarray(x, np.float32); return np.where(x <= .04045, x / 12.92, ((x + .055) / 1.055) ** 2.4)


def lire_page(chemin, y0=0, h=None):
    im = cv2.imread(chemin, cv2.IMREAD_COLOR)[:, :, ::-1].astype(np.float32) / 255
    return lin(im[int(y0):int(y0) + int(h or im.shape[0])])


def defile(page, y, h):
    """fenêtre [y, y + h[ d'une page linéaire, au sous-pixel près"""
    a = int(np.floor(y)); t = y - a; H = page.shape[0]; a = min(max(a, 0), H - int(h) - 1); return page[a:a + int(h)] * (1 - t) + page[a + 1:a + 1 + int(h)] * t


def vers_image(cam, P, h, w):
    """points du monde → pixels (colonne, ligne) et distance"""
    M = np.linalg.inv(np.asarray(cam["matrix"], np.float64)); q = np.asarray(P, np.float64) @ M[:3, :3].T + M[:3, 3]; sx, sy = cam.get("shift", (0, 0)); z = -q[:, 2]
    return np.stack([(q[:, 0] / z * cam["fx"] - sx + .5) * w - .5, h / 2 - (q[:, 1] / z * cam["fx"] - sy) * w - .5], 1), z


def _masque(H, W, l, h, r, pastille):
    """rectangle arrondi (et pastille de caméra) à la taille de la page, lissé"""
    k = 2; m = np.zeros((H * k, W * k), np.uint8); R = int(r / l * W * k); cv2.rectangle(m, (R, 0), (W * k - R, H * k), 255, -1); cv2.rectangle(m, (0, R), (W * k, H * k - R), 255, -1)
    for x in (R, W * k - R):
        for y in (R, H * k - R): cv2.circle(m, (x, y), R, 255, -1)
    if pastille:
        e = W * k / l; a, b = .0190 * e, .0056 * e; cx, cy = W * k / 2, .0050 * e; q = b / 2; cv2.rectangle(m, (int(cx - a / 2 + q), int(cy - q)), (int(cx + a / 2 - q), int(cy + q)), 0, -1)
        for s in (-1, 1): cv2.circle(m, (int(cx + s * (a / 2 - q)), int(cy)), int(q), 0, -1)
    return cv2.resize(m, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255


def pose_ecran(E, cam, f, d, nom, page, force=.9, flou=0., S=3, fondu=1.):
    """→ image linéaire où l'écran « nom » affiche la page (h, w, 3) linéaire. flou : écart-type en pixels si l'écran n'est pas au point"""
    p = os.path.join(d, "ecrans.json"); J = _J.get(p) or _J.setdefault(p, json.load(open(p))); A = J[nom]; M = np.asarray(A["M"][str(f)]); im = E["rgb"].copy(); h, w = im.shape[:2]; l, hh, y = A["l"], A["h"], A["y"]
    C = np.array([(-l / 2, y, hh / 2), (l / 2, y, hh / 2), (l / 2, y, -hh / 2), (-l / 2, y, -hh / 2)]) @ M[:3, :3].T + M[:3, 3]; q, z = vers_image(cam, C, h, w)
    if z.min() <= .01: return im
    b = int(4 + 3 * flou); x0, y0 = np.floor(q.min(0)).astype(int) - b; x1, y1 = np.ceil(q.max(0)).astype(int) + b; x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, w), min(y1, h)
    if x1 <= x0 or y1 <= y0: return im
    n = np.cross(C[1] - C[0], C[3] - C[0]); oeil = np.asarray(cam["matrix"])[:3, 3]; dos = np.dot(n, oeil - C[0]); av = np.asarray(M)[:3, :3] @ np.array([0, -1., 0])
    if np.dot(av, oeil - C.mean(0)) <= 0: return im                                                        # vu de dos
    ph, pw = page.shape[:2]; ech = max(np.linalg.norm(q[3] - q[0]) / ph, np.linalg.norm(q[1] - q[0]) / pw) * S; a = np.dstack([page, _masque(ph, pw, l, hh, A["r"], A["pastille"])])
    if ech < .75: k = max(ech * 1.15, .02); a = cv2.resize(a, (max(2, round(pw * k)), max(2, round(ph * k))), interpolation=cv2.INTER_AREA)
    a[..., :3] *= a[..., 3:]; ph, pw = a.shape[:2]; src = np.float32([(-.5, -.5), (pw - .5, -.5), (pw - .5, ph - .5), (-.5, ph - .5)]); dst = np.float32([((u - x0 + .5) * S - .5, (v - y0 + .5) * S - .5) for u, v in q])
    r = cv2.warpPerspective(a, cv2.getPerspectiveTransform(src, dst), ((x1 - x0) * S, (y1 - y0) * S), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0); r = cv2.resize(r, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA)
    if E.get("pos") is not None:                                                                           # ce qui passe devant l'écran le cache
        P = E["pos"][y0:y1, x0:x1]; R = P - oeil; dd = np.linalg.norm(R, axis=-1) + 1e-9; den = (R / dd[..., None]) @ (n / np.linalg.norm(n)); t = np.dot(C[0] - oeil, n / np.linalg.norm(n)) / np.where(np.abs(den) < 1e-6, 1e-6, den); cache = ((dd < t - .003) & (np.abs(P).sum(-1) > 0)).astype(np.float32); r = r * (1 - cv2.GaussianBlur(cache, (0, 0), .55))[..., None]
    if flou > 0: r = cv2.GaussianBlur(r, (0, 0), flou)
    im[y0:y1, x0:x1] += r[..., :3] * force * fondu; return im
