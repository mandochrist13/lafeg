"""f02_fenetre.py (version 4) : la fenêtre de f02_nuit, calculée à part (voisins_v4 : le voisin n'a plus de chapeau), reposée dans les images du plan.
pose(Z, E, cam) → copie légère Z (rgb, alpha, dist, normal, diffuse) où tout ce que l'on voit par la fenêtre vient de l'image E ; masque : ce qui est derrière le mur (x < -3,02), avant ou après, un peu élargi, bord fondu sur trois pixels."""
import numpy as np, cv2
from finish import cam_rays
MUR = -3.02


def _pos(d, cam):
    h, w = d.shape; o = np.asarray(cam["matrix"], float)[:3, 3]; r = cam_rays(cam, h, w)[0]; r = r / np.linalg.norm(r, axis=-1, keepdims=True); return np.where(d[..., None] > 0, o + r * d[..., None], 0).astype(np.float32), o
def masque(P0, P1):
    calc = cv2.erode((np.abs(P1).sum(-1) > 1e-6).astype(np.uint8), np.ones((7, 7), np.uint8)); w = calc.shape[1]; ouv = ((P0[..., 0] < MUR) | (P1[..., 0] < MUR)).astype(np.uint8); ouv[:, int(w * .23):] = 0
    r = max(3, w // 200) | 1; return (cv2.GaussianBlur((cv2.dilate(ouv, np.ones((r, r), np.uint8)) & calc).astype(np.float32), (0, 0), w / 1000.) * calc).astype(np.float32)
def doux(E, a=.024, b=.062):
    """le reflet de la lune sur les voisins (entre le mur et la rue) : au-dessus de a, la lumière se tasse et ne dépasse pas b ; le foulard garde ses plis sans virer au blanc. Élargi de deux pixels : les points du bord, mêlés au ciel, sont compris"""
    P, C = E["pos"], np.asarray(E["rgb"], np.float32); q = cv2.dilate(((P[..., 0] < -3.2) & (P[..., 0] > -4.)).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0; Y = C @ np.array([.2126, .7152, .0722], np.float32); N = np.where(Y > a, a + (b - a) * (1 - np.exp(-(np.maximum(Y, a) - a) / (b - a))), Y); return C * np.where(q, N / np.maximum(Y, 1e-6), 1)[..., None].astype(np.float32)
def pose(Z, E, cam):
    E = dict(E, rgb=doux(E)); P0, o = _pos(Z["dist"].astype(np.float32), cam); P1 = E["pos"]; m = masque(P0, P1); n = m > .5; m = m[..., None]; Z = dict(Z)
    Z["rgb"] = (Z["rgb"].astype(np.float32) * (1 - m) + E["rgb"] * m).astype(np.float16); fond = np.abs(P1).sum(-1) < 1e-6; q = np.where(fond, 0, np.sqrt(((P1 - o) ** 2).sum(-1))).astype(np.float32)
    Z["dist"] = np.where(n, q, Z["dist"]).astype(np.float32); Z["alpha"] = np.where(n, (np.clip(E["alpha"], 0, 1) * 255 + .5).astype(np.uint8), Z["alpha"])
    if "normal" in Z and E.get("normal") is not None: Z["normal"] = np.where(n[..., None], np.clip(np.round(E["normal"] * 127), -127, 127).astype(np.int8), Z["normal"])
    if "diffuse" in Z and E.get("diffuse color") is not None: Z["diffuse"] = np.where(n[..., None], (np.clip(E["diffuse color"], 0, 1) ** .5 * 255 + .5).astype(np.uint8), Z["diffuse"])
    return Z
def pose_image(E0, E1, cam):
    """la même chose sur une image reconstruite entre deux images calculées (dictionnaire comme read_exr)"""
    m = masque(E0["pos"], E1["pos"]); n = m > .5; E = dict(E0); E["rgb"] = E0["rgb"] * (1 - m[..., None]) + doux(E1) * m[..., None]; E["pos"] = np.where(n[..., None], E1["pos"], E0["pos"]).astype(np.float32); return E
