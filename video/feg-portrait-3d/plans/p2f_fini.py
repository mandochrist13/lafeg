"""Finition retenue pour le plan 2 (au-dessus de p2_fini.py) : costume plus sombre et moins bleu, poussière plus rare et plus fine, grain léger, et part de soleil exacte pour les images recalculées."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2
import p2_fini as B, p2_commun as G
from finish import *

GRAIN = .009
B.PSS = .42                                                  # poussière : discrète
B.FIN = 130                                                  # pas de montée au blanc : la dernière image doit rester lisible, elle devient le reflet du plan 3
fond = B.fond


def masque(P, f):
    """part du soleil reçue par chaque point du décor à l'image f (porte et muraille) : tools/reproj.py s'en sert pour ne pas mélanger ombre et lumière"""
    return np.asarray(G.soleil_porte(P[..., 0], P[..., 1], P[..., 2], f), np.float32)


def costume(rgb, P, cam):
    o = np.asarray(cam["matrix"], np.float32)[:3, 3]; hit = np.linalg.norm(P - o, axis=-1) < 600; m = B.homme(P, hit)[..., None]; L = (rgb @ B.LUM)[..., None]
    k = np.clip(L / .16, 0, 1); k = k * k * (3 - 2 * k); sombre = (L + (rgb - L) * .62) * .52                       # les tons sombres du drap descendent d'un diaphragme et perdent un tiers de leur bleu ; le liseré de lumière reste
    return rgb * (1 - m) + (sombre * (1 - k) + rgb * k) * m


def fini(E, cam, f, d):
    if "suite" not in E: E = {**E, "rgb": B.fond(E, cam, f, d), "pos": B.RP.clean_pos(E, cam)[0], "suite": True}
    return lisse_bords(B.fini({**E, "rgb": costume(E["rgb"], E["pos"], cam)}, cam, f, d))      # contre-jour très contrasté : contours sans escaliers
