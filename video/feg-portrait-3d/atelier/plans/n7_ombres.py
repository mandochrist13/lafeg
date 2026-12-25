"""n7_ombres.py : aperçu immédiat (sans Blender) des ombres et de la vue de dessus des familles du plan n7.
venv/bin/python plans/n7_ombres.py groupes   → epreuves/n7/ombres_groupes.jpg (une case par famille)
venv/bin/python plans/n7_ombres.py cadre     → epreuves/n7/ombres_cadre.jpg (composition finale de n7_commun.py)"""
import sys, os, math, numpy as np, cv2; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.dont_write_bytecode = True
import n7_familles as FA, n7_tetes as TE
N7 = H + "/../lib/n7"; EL = math.radians(30); COT = math.cos(EL) / math.sin(EL); _c = {}
COUL = {0: (40, 60, 95), 1: (150, 120, 90), 2: (120, 80, 60), 3: (30, 120, 230), 4: (40, 40, 40), 5: (60, 200, 240), 6: (20, 20, 20), 7: (220, 220, 220), 8: (60, 80, 110), 9: (170, 70, 150), 10: (90, 140, 70), 11: (120, 70, 40)}


def charge(nom, cle=None):
    if nom not in _c:
        p = "%s/p_%s.npz" % (N7, nom); _c[nom] = dict(np.load(p)) if os.path.exists(p) else None
    return _c[nom]


def tri(d):
    if "T" not in d: ls, lt, li = d["ls"], d["lt"], d["li"]; q = lt == 4; a = np.stack([li[ls[q]], li[ls[q] + 1], li[ls[q] + 2], li[ls[q] + 3]], 1); b = np.stack([li[ls[~q]], li[ls[~q] + 1], li[ls[~q] + 2], li[ls[~q] + 2]], 1); d["T"] = np.r_[a, b]; d["TM"] = np.r_[d["mt"][q], d["mt"][~q]]
    return d["T"], d["TM"]


def place(p, gx=0., gy=0., ga=0., miroir=False, cle=None):
    """sommets de la personne p dans le monde ; groupe posé en (gx, gy), tourné de ga degrés"""
    d = charge(p["nom"])
    if d is None: return None
    v, dd = TE.reprendre(d, p["a"], nom=p["nom"]); v = v.astype(np.float64)
    if cle: v = v + dd[list(d["cles"]).index(cle)]
    v = v - [0, 0, v[:, 2].min()]; a = math.radians(p["a"]); x = v[:, 0] * math.cos(a) - v[:, 1] * math.sin(a) + p["x"]; y = v[:, 0] * math.sin(a) + v[:, 1] * math.cos(a) + p["y"]; g = math.radians(ga); return np.c_[x * math.cos(g) - y * math.sin(g) + gx, x * math.sin(g) + y * math.cos(g) + gy, v[:, 2]]


def ombre(im, V, T, px):
    q = px(np.c_[V[:, 0], V[:, 1] + V[:, 2] * COT]); q = np.round(q * 16).astype(np.int32)
    for f in q[T]: cv2.fillConvexPoly(im, f, 0, cv2.LINE_8, 4)


def dessus(im, V, T, M, px, h=19.5):
    k = h / (h - V[:, 2]); q = np.round(px(V[:, :2] * k[:, None]) * 16).astype(np.int32); z = V[T][..., 2].mean(1); n = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); n = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12); l = .45 + .55 * np.abs(n[:, 2])
    for i in np.argsort(z): cv2.fillConvexPoly(im, q[T[i]], tuple(float(c * l[i]) for c in COUL[int(M[i])]), cv2.LINE_8, 4)


def groupe(nom, w=520, h=500, ech=108.):
    om = np.full((h, w), 255, np.uint8); px = lambda P: np.c_[w / 2 + P[:, 0] * ech, h - 60 - P[:, 1] * ech]; L = []
    for p in FA.GROUPES[nom]:
        V = place(p)
        if V is None: continue
        T, M = tri(charge(p["nom"])); ombre(om, V, T, px); L.append((V, T, M))
    im = np.full((h, w, 3), (70, 105, 165), np.uint8); f = cv2.GaussianBlur(om, (0, 0), 1.)[..., None] / 255.; im = (im * (.30 + .70 * f)).astype(np.uint8)
    for V, T, M in L: dessus(im, V, T, M, px, 1e4)
    cv2.putText(im, nom, (8, 24), 0, .7, (255, 255, 255), 2); return im


if __name__ == "__main__":
    if sys.argv[1] == "groupes":
        L = [groupe(g) for g in FA.GROUPES if any(charge(p["nom"]) is not None for p in FA.GROUPES[g])]
        while len(L) % 3: L.append(np.zeros_like(L[0]))
        cv2.imwrite(H + "/../epreuves/n7/ombres_groupes.jpg", np.vstack([np.hstack(L[i:i + 3]) for i in range(0, len(L), 3)]), [1, 88])
    else:
        import n7_commun as K; W, Hh = 1600, 670; larg = float(sys.argv[2]) if len(sys.argv) > 2 else 20.; e = W / larg; px = lambda P: np.c_[W / 2 + (P[:, 0] - K.CIBLE[0]) * e, Hh / 2 - (P[:, 1] - K.CIBLE[1]) * e]; om = np.full((Hh, W), 255, np.uint8); L = []
        for g, x, y, a in K.FINALE:
            if abs(x - K.CIBLE[0]) > larg / 2 + 3 or abs(y - K.CIBLE[1]) > larg * .21 + 5: continue
            for p in FA.membres(g):
                V = place(p, x, y, a)
                if V is None: continue
                T, M = tri(charge(p["nom"])); ombre(om, V, T, px); L.append((V - [*K.CIBLE, 0], T, M))
        im = np.full((Hh, W, 3), (70, 105, 165), np.uint8); f = cv2.GaussianBlur(om, (0, 0), 1.2)[..., None] / 255.; im = (im * (.36 + .64 * f)).astype(np.uint8); p2 = lambda P: np.c_[W / 2 + P[:, 0] * e, Hh / 2 - P[:, 1] * e]
        for V, T, M in L: dessus(im, V, T, M, p2, K.H_HELICO)
        cv2.imwrite(H + "/../epreuves/n7/ombres_cadre.jpg", im, [1, 90])
