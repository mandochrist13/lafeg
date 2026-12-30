"""f12b4_page.py : le rapport du HCI, ce que la scène (Blender) et la finition (numpy) partagent : dimensions, pose à l'image f, forme de la couverture, pose de la page de garde NETTE sur la carte blanche calculée.
Repère du rapport : origine au milieu du dessous, x vers la droite (dos du livre à gauche, -x), y vers le haut de la page, z vers le haut."""
import os, math, numpy as np
E_ = lambda k, d: float(os.environ.get(k, d))
L, H, EP = .210, .297, .030; TABLE = .745; Z = TABLE + .0002; YB = E_("YB", -.95); TR = 25; XR = E_("XR", 0.); RZ0, RZ = 17., E_("RZ", -6.5)
PAGE = "/tmp/claude-0/s/484716051818/scratchpad/feg26/v4/papiers/couverture_hci.png"
def pose(f):
    """→ x, y, z, tour (radians) : le rapport glisse depuis la droite et s'arrête à l'image TR (même loi que f12b3)"""
    u = min(1., max(0., (f + 7) / (TR + 7))); u = 1 - (1 - u) ** 2; return XR + E_("XD", .98) * (1 - u), YB - .10 * (1 - u), Z, math.radians(RZ0 + (RZ - RZ0) * u)
def hauteur(x, y, pli=True):
    """hauteur de la couverture (m) en (x, y) du rapport : un pli de rainage près du dos, un bord libre qui se soulève à peine, un coin bas droit un peu relevé"""
    u, v = (np.asarray(x) + L / 2) / L, (np.asarray(y) + H / 2) / H; s = np.clip((u - .03) / .97, 0, 1); c = np.clip((u - .55) / .45, 0, 1) * np.clip((.34 - v) / .34, 0, 1)
    return EP + .0011 * s ** 2.2 + .0026 * c ** 1.7 - (.00028 if pli else 0.) * np.exp(-((np.asarray(x) + L / 2 - .0072) / .0007) ** 2)
def pose_lumiere(f):
    """exposition de la finition (diaphragmes, à ajouter) : la nuit remonte d'un diaphragme pour que le rapport reste visible dans le bleu, le plein midi est retenu pour garder la page sous 235. Mêmes lois que ciel(f) dans f12b4.py ; zéro de l'image 1 à 67"""
    J_, J0_, J1_, TP_, N_ = 67, 74, 102, 131, 2; s = lambda q: q * q * (3 - 2 * q); c = lambda q: min(1., max(0., q)); e = 25. * math.sin(math.radians(19.))
    if f <= J_: return 0.
    if f < J0_: u = (f - J_) / (J0_ - J_); d = 1 - s(c((u - .1) / .9)); en = 25. * d * math.sin(math.radians(19. - 10. * u))
    elif f < J1_: u = ((f - J0_) / (J1_ - J0_) * N_) % 1.; q = math.sin(math.pi * u); d = s(c((q - .28) / .62)); en = 32. * d * math.sin(math.radians(8. + 15. * q))
    else: d = s(c((f - J1_) / (TP_ - 6 - J1_))); en = 31. * d * math.sin(math.radians(9. + 10. * (1 - (1 - c((f - J1_) / (TP_ - J1_))) ** 2.6))); d *= .52
    return E_("NX", 1.) * s(c(1 - d / .5)) - .25 * max(0., math.log2(max(en, 1e-6) / e))
def lin(x): x = np.asarray(x, np.float32); return np.where(x <= .04045, x / 12.92, ((x + .055) / 1.055) ** 2.4)
_p = {}
def _page():
    import cv2
    if not _p: _p["im"] = lin(cv2.imread(PAGE)[:, :, ::-1].astype(np.float32) / 255.)
    return _p["im"]
def encre(cam, f, h, w, S=3, ob=0., n=1, bleu=(.0020, .0195, .135), voile=.012, flou=.45):
    """→ (h, w, 3) : couleur propre de la page de garde vue par la caméra, 1 partout où il n'y a rien d'imprimé. ob : obturation (images) et n : poses moyennées (flou de bougé du glissement). bleu : bleu nuit de l'encre, en lumière linéaire. voile : part de reflet de l'encre satinée"""
    import cv2
    from ecrans import vers_image
    P = _page(); out = np.zeros((h, w, 3), np.float32); ph, pw = P.shape[:2]
    for i in range(n):
        x0, y0, z0, a = pose(f + ob * ((i + .5) / n - .5)); c, s = math.cos(a), math.sin(a); M = lambda X, Y, Zz: np.stack([x0 + c * X - s * Y, y0 + s * X + c * Y, z0 + Zz], -1)
        C = np.array([(-L / 2, H / 2), (L / 2, H / 2), (L / 2, -H / 2), (-L / 2, -H / 2)]); q, z = vers_image(cam, M(C[:, 0], C[:, 1], np.full(4, EP)), h, w); T = np.ones((h, w, 3), np.float32); a0 = np.maximum(np.floor(q.min(0)).astype(int) - 6, 0); a1 = np.minimum(np.ceil(q.max(0)).astype(int) + 6, (w, h))
        if z.min() > .01 and (a1 > a0 + 2).all():
            G = cv2.getPerspectiveTransform(np.float32(q), np.float32(C)); pas = 6.; nx, ny = (int(np.ceil((a1[i_] - a0[i_]) / pas)) + 2 for i_ in (0, 1)); gx, gy = np.meshgrid(a0[0] - .5 + pas * np.arange(nx), a0[1] - .5 + pas * np.arange(ny)); inv = lambda u, v: (lambda d: ((G[0, 0] * u + G[0, 1] * v + G[0, 2]) / d, (G[1, 0] * u + G[1, 1] * v + G[1, 2]) / d))(G[2, 0] * u + G[2, 1] * v + G[2, 2]); X, Y = inv(gx, gy)      # grille d'un nœud tous les 6 pixels, lissée ensuite
            for _ in range(3):                                                  # la page n'est pas tout à fait plane : on corrige l'écart de hauteur
                xx, yy = np.clip(X, -L / 2, L / 2), np.clip(Y, -H / 2, H / 2); A = M(xx, yy, hauteur(xx, yy, False)).reshape(-1, 3); B = M(xx, yy, np.full(xx.shape, EP)).reshape(-1, 3); d = (vers_image(cam, A, h, w)[0] - vers_image(cam, B, h, w)[0]).reshape(*xx.shape, 2); X, Y = inv(gx - d[..., 0], gy - d[..., 1])
            W_, H_ = (a1 - a0) * S; u, v = np.meshgrid(((np.arange(W_) + .5) / S / pas).astype(np.float32), ((np.arange(H_) + .5) / S / pas).astype(np.float32)); X, Y = (cv2.remap(q_.astype(np.float32), u, v, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) for q_ in (X, Y))
            if "pet" not in _p: _p["pet"] = cv2.resize(P, (1736, 2456), interpolation=cv2.INTER_AREA)
            R = _p["pet"]; rh, rw = R.shape[:2]
            m = cv2.remap(R, (X / L + .5) * rw - .5, (.5 - Y / H) * rh - .5, cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT, borderValue=(1, 1, 1)); T[a0[1]:a1[1], a0[0]:a1[0]] = cv2.resize(m, (int(a1[0] - a0[0]), int(a1[1] - a0[1])), interpolation=cv2.INTER_AREA).clip(0, 1)
        if n > 1:                                                                # entre deux poses, l'encre file : sans cela le flou de bougé se lit comme un peigne
            k = [vers_image(cam, np.array([[pose(f + ob * ((i + .5 + e) / n - .5))[j] for j in (0, 1)] + [z0 + EP]]), h, w)[0][0] for e in (-.5, .5)]; dx, dy = (float(q_) for q_ in k[1] - k[0]); r = int(math.ceil(max(abs(dx), abs(dy)) / 2)) + 1; N = np.zeros((2 * r + 1, 2 * r + 1), np.float32)
            for t in np.linspace(-.5, .5, 65): u, v = r + t * dx, r + t * dy; iu, iv = int(math.floor(u)), int(math.floor(v)); fu, fv = u - iu, v - iv; [N.__setitem__((iv + b_, iu + a_), N[iv + b_, iu + a_] + (fu if a_ else 1 - fu) * (fv if b_ else 1 - fv)) for a_ in (0, 1) for b_ in (0, 1) if iv + b_ <= 2 * r and iu + a_ <= 2 * r]
            T = cv2.filter2D(T, -1, N / N.sum(), borderType=cv2.BORDER_REPLICATE)
        out += T / n
    if bleu is not None:                                                          # le bleu nuit du document (#002060) reste bleu sous un soleil orangé : on l'éclaircit un peu, sans toucher au blanc
        b0 = lin(np.array([0, 32, 96]) / 255.); t = np.clip((1 - out[..., :1]), 0, 1); out = out + t * (np.asarray(bleu, np.float32) - b0) * np.clip((1.0 - out[..., 2:3]) / (1 - b0[2]), 0, 1)
    if flou: out = cv2.GaussianBlur(out, (0, 0), flou)
    return out * (1 - voile) + voile
def coins(cam, f, h=804, w=1920):
    """coins de la couverture à l'écran (haut gauche, haut droit, bas droit, bas gauche), en pixels du 1920 x 1080 (bandes comprises)"""
    from ecrans import vers_image
    x0, y0, z0, a = pose(f); c, s = math.cos(a), math.sin(a); C = np.array([(-L / 2, H / 2), (L / 2, H / 2), (L / 2, -H / 2), (-L / 2, -H / 2)]); P = np.array([(x0 + c * X - s * Y, y0 + s * X + c * Y, z0 + EP) for X, Y in C]); q = vers_image(cam, P, h, w)[0]; q[:, 1] += (1080 - h) / 2; return q
