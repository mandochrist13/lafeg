"""n9c_commun.py : mesures et calendrier du plan n9c « La feuille de route », lus par n9c.py (Blender), n9c_fini.py (finition) et le mixage du son. Python + numpy seulement.

Repère de la salle (celui de p2) : x vers la droite, y vers le dehors (la porte est dans le plan y = 0), z vers le haut. Mètres ; images à 24 i/s, plan numéroté à partir de 1 ; seconde du plan = (image - 1) / 24.
Pour le son : T_REGARD (la caméra commence à se relever), T_SOUFFLE (l'air entre par la porte), T_PASSAGE (le frisson des feuilles passe sous nous)."""
import math, os
import numpy as np
import p2_commun as P2
from p2_commun import Z0, YM, RV, RP, ZS, EP, CHAN, JEU, AXE, LARG, BAS, Y1, doux, arc, plan_vantail

LAST, FPS = 77, 24
DEC = 10                                                             # la feuille reste 10 images de plus : image du film f = instant interne g + DEC. Toutes les fonctions de ce fichier parlent en instants internes g ; n9c.py et n9c_fini.py convertissent à l'entrée
SEC = lambda f: (f - 1) / FPS
_e = lambda k, d: float(os.environ.get(k, d))
def smooth(t): t = np.clip(t, 0, 1); return t * t * t * (t * (6 * t - 15) + 10)


# ------------------------------------------------------------------ calendrier (images)
F_REGARD, F_POSE = 18.0, 60.0                                        # la caméra se relève ; le cadre se pose
F_SOUFFLE, V_SOUFFLE = 36.0, .72                                     # l'air entre par la porte (y = 0) ; il court à 0,72 m par image vers nous
T_REGARD, T_SOUFFLE = SEC(F_REGARD + DEC), SEC(F_SOUFFLE + DEC)          # secondes du plan

# ------------------------------------------------------------------ la table, et le compte : une page de titre, puis 6 feuilles de front x 43 rangs = 258
NX, NY = 6, 43
NB = NX * NY
assert NB == 258
LA, LO = .210, .297                                                  # A4 : 21 cm en travers, 29,7 cm dans le sens de la marche (la page de titre est à l'italienne)
PX, PY = .250, .336                                                  # pas des feuilles
ZT, TL, TEP, TY0, TY1 = .78, .875, .045, -19.40, -4.40               # dessus de la table, demi-largeur, épaisseur, bout proche, bout côté porte
Y_TITRE = TY0 + .045 + LA / 2                                        # centre de la page de titre
Y_RANG1 = Y_TITRE + LA / 2 + .045 + LO / 2
def rang_y(r): return Y_RANG1 + r * PY                               # rang 0 : le plus proche de nous
def place(k):
    """centre de la feuille numéro k (1 à 258), de gauche à droite puis de rang en rang, vers la porte"""
    r, c = divmod(k - 1, NX); return (c - (NX - 1) / 2) * PX, rang_y(r)
assert rang_y(NY - 1) + LO / 2 < TY1 - .12 and NX * PX / 2 < TL - .05

OBJETS = {"lunettes": (.372, -13.03, 196), "crayon": (.35, -13.36, 28), "stylo": (-.62, -18.60, 64)}                    # posés sur des feuilles : celles-là restent à plat (x, y, angle)
NU, NV = 9, 12                                                       # sommets par feuille (en travers, en long)
_f = {}
def _donnees():
    """tirages au hasard, une fois pour toutes : pose à la main, coins relevés, réponse au souffle"""
    if _f: return _f
    r = np.random.default_rng(258); n = NB; C = np.array([place(k) for k in range(1, n + 1)]); cx, cy = C.T
    dx, dy = np.clip(r.normal(0, .0036, (2, n)), -.009, .009); an = np.clip(r.normal(0, .70, n), -1.6, 1.6)
    q = r.choice(n, 11, replace=False); an[q] += r.choice((-1, 1), 11) * r.uniform(.9, 1.8, 11); dx[q] += r.choice((-1, 1), 11) * r.uniform(.002, .007, 11)      # quelques-unes ont été reprises en main
    u, v = np.meshgrid(np.linspace(-1, 1, NU), np.linspace(-1, 1, NV)); u, v = u.ravel(), v.ravel(); z = .0006 + .0004 * r.random((n, 1)) * (np.sin(1.9 * u + 6.28 * r.random((n, 1))) + 1)
    for su in (-1, 1):
        for sv in (-1, 1):
            a = np.where(r.random(n) < (.60 if sv > 0 else .34), np.clip(r.exponential(.0034, n), 0, .013), 0)[:, None]; t0 = r.uniform(.55, 1.35, n)[:, None]; z = z + a * np.clip((su * u + sv * v - t0) / (2 - t0), 0, 1) ** 1.9
    ts = F_SOUFFLE + (0 - (cy + LO / 2)) / V_SOUFFLE + r.normal(0, .75, n) + 1.1 * np.sin(cx * 3.1 + 1.) + .9 * np.sin(cy * 1.7)
    A = np.clip(np.exp(r.normal(math.log(.024), .42, n)), .007, .050); A[r.random(n) < .10] *= .25; sg = np.clip(r.normal(0, .7, n), -1, 1)
    for x, y, _ in OBJETS.values(): k = int(np.argmin((cx - x) ** 2 + ((cy - y) * .7) ** 2)); A[k] = .0006; z[k] = .0007
    _f.update(cx=cx + dx, cy=cy + dy, an=np.radians(an), u=u, v=v, z=z, ts=ts, A=A, sg=sg, ph=r.random(n) * 6.28, ca=np.cos(np.radians(an)), sa=np.sin(np.radians(an))); return _f


def leve(f):
    """hauteur (m) dont le bord lointain de chaque feuille se soulève à l'image f : l'air la prend, elle retombe en frémissant"""
    D = _donnees(); t = f - D["ts"]; q = np.clip(t - 3.4, 0, None)
    return D["A"] * smooth(t / 3.4) * np.exp(-q / 4.6) * (1 + .34 * np.sin(1.35 * q + D["ph"]) * (q > 0)) * (1 - smooth((t - 13) / 7))


def feuilles(f):
    """positions des sommets des 258 feuilles à l'image f : (258, NU*NV, 3)"""
    D = _donnees(); h = leve(f)[:, None]; s = (1 + D["v"]) / 2; p = 2.1; w = s ** p * (1 + .55 * D["sg"][:, None] * D["u"]) / (1 + .55 * np.abs(D["sg"][:, None])); H = h * w
    x = D["u"] * LA / 2 * np.ones((NB, 1)); y = D["v"] * LO / 2 - H ** 2 * p * p / (2 * LO * (2 * p - 1)) / np.maximum(s, .05)
    return np.stack([D["cx"][:, None] + x * D["ca"][:, None] - y * D["sa"][:, None], D["cy"][:, None] + x * D["sa"][:, None] + y * D["ca"][:, None], ZT + D["z"] + H], -1)


def souleve(P, f):
    """hauteur ajoutée par le souffle, à l'image f, au point de feuille le plus proche de P (..., 3) : sert à suivre les coins d'une image à l'autre"""
    D = _donnees(); c = np.clip(np.rint(P[..., 0] / PX + (NX - 1) / 2), 0, NX - 1).astype(int); r = np.clip(np.rint((P[..., 1] - Y_RANG1) / PY), 0, NY - 1).astype(int); k = r * NX + c; h = leve(f)[k]
    a, b = P[..., 0] - D["cx"][k], P[..., 1] - D["cy"][k]; u = np.clip((a * D["ca"][k] + b * D["sa"][k]) / (LA / 2), -1, 1); v = np.clip((b * D["ca"][k] - a * D["sa"][k]) / (LO / 2), -1, 1); return h * ((1 + v) / 2) ** 2.1 * (1 + .55 * D["sg"][k] * u) / (1 + .55 * np.abs(D["sg"][k]))


TU, TV = 27, 19
def titre(f):
    """page de titre (A4 à l'italienne) : à peine gondolée, le coin haut droit se soulève et frémit"""
    u, v = np.meshgrid(np.linspace(-1, 1, TU), np.linspace(-1, 1, TV)); u, v = u.ravel(), v.ravel(); s = SEC(f); c = lambda su, sv, t: np.clip((su * u + sv * v - t) / (2 - t), 0, 1)
    fr = .0085 + .0030 * math.sin(6.1 * s + .4) + .0016 * math.sin(14.3 * s + 1.) + .0022 * math.sin(23. * s) * math.exp(-((s - .30) / .16) ** 2) + .006 * math.exp(-((s - .42) / .10) ** 2)
    z = .0008 + .0005 * (1 + np.sin(1.4 * u - .8 * v + 1)) + fr * c(1, 1, .72) ** 1.8 + .0030 * c(-1, 1, 1.0) ** 2 + .0018 * c(1, -1, 1.25) ** 2 + .0004 * math.sin(9. * s) * c(1, 1, -.2); a = math.radians(-.9); x, y = u * LO / 2, v * LA / 2
    return np.stack([.002 + x * math.cos(a) - y * math.sin(a), Y_TITRE + x * math.sin(a) + y * math.cos(a), ZT + z], -1)


T_PASSAGE = SEC(F_SOUFFLE + DEC + 15.6 / V_SOUFFLE)

# ------------------------------------------------------------------ l'homme : debout sur le seuil, de dos
HOMME = (_e("HX", .0), _e("HY", -.10))

# ------------------------------------------------------------------ soleil du matin : juste au-dessus de l'arc, hors champ ; il rase la table jusqu'à la page de titre
AZ, EL = math.radians(_e("AZ", -3.0)), math.radians(_e("EL", 14.5))
SOLEIL = np.array([math.sin(AZ) * math.cos(EL), math.cos(AZ) * math.cos(EL), math.sin(EL)])
DISQUE = math.radians(.80)
P2._SA, P2._CA, P2._TE, P2.DISQUE = math.sin(AZ), math.cos(AZ), math.tan(EL), DISQUE       # les fonctions de p2_commun lisent ces variables : même calcul, soleil de n9c
OUVERT = (math.radians(88.0), math.radians(85.5))                    # vantaux ouverts à fond : droit, gauche


def soleil_porte(x, y, z, eq=.05, eh=.05):
    """part du soleil (0..1) qui arrive au point (x, y, z) : porte grande ouverte et muraille"""
    return P2.soleil_porte(x, y, z, 1, OUVERT, eq, eh)


# ------------------------------------------------------------------ caméra : de la page à la porte, d'un seul mouvement
def quint(t, t0, t1, p0, p1, v0=0.0, v1=0.0):
    """polynôme de degré 5 : position et vitesse données aux deux bouts, accélérations nulles ; prolongé en ligne droite"""
    if t <= t0: return p0 + v0 * (t - t0)
    if t >= t1: return p1 + v1 * (t - t1)
    T = t1 - t0; s = (t - t0) / T; h = s * s * s * (s * (6 * s - 15) + 10)
    return p0 + (p1 - p0) * h + v0 * T * (s - 6 * s**3 + 8 * s**4 - 3 * s**5) + v1 * T * (-4 * s**3 + 7 * s**4 - 3 * s**5)


FOCALE, OUV = _e("FOCALE", 27.0), _e("OUV", 4.0)
D_PAGE, P_PAGE = .405, -50.0                                         # distance à la page et plongée au départ
Y_FIN, Z_FIN, X_FIN = _e("YC", -16.0), _e("ZC", 2.85), _e("XC", -.10)      # assez haut pour voir les dalles entre le bout de la table et ses semelles
P_FIN = _e("PF", -2.2)                                                # assiette finale (degrés)
RELEVE = _e("RELEVE", 2.8)                                            # degrés ajoutés des instants 42 à 61 (images 52 à 71 du film) : l'arc de la porte entre en entier dans le cadre et y reste jusqu'à la coupe
_y0, _z0 = Y_TITRE - D_PAGE * math.cos(math.radians(P_PAGE)), ZT - D_PAGE * math.sin(math.radians(P_PAGE))


def _rampe(t): t = np.clip(t, 0, None); return np.where(t < 1, t ** 3 - t ** 4 / 2, t - .5)      # intégrale de smoothstep
def plateau(f, a0, a1, b0, b1, p0, p1, v0=0., v1=0.):
    """prend sa vitesse de a0 à a1, la garde, la perd de b0 à b1 (pas de pointe : les rangs de feuilles ne battent pas) ; de p0 (en a0) à p1 (en b1)"""
    A = lambda q: (a1 - a0) * _rampe((q - a0) / (a1 - a0)); B = lambda q: (b1 - b0) * _rampe((q - b0) / (b1 - b0)); v = (p1 - p0 - v0 * (b1 - a0 - A(b1)) - v1 * B(b1)) / (A(b1) - B(b1)); return float(p0 + v0 * (f - a0 - A(f)) + v * (A(f) - B(f)) + v1 * B(f))


F_ELAN, V_ELAN = 56.0, _e("ELAN", .25)                               # l'appareil repart vers la porte : vitesse (m par image) atteinte à la coupe, celle du début de n10b
T_ELAN = SEC(F_ELAN + DEC)
_n10b = np.array([.72 - X_FIN, -2.2 - Y_FIN, 2.26 - Z_FIN]); U_ELAN = _n10b / np.linalg.norm(_n10b)      # direction : la place où n10b commence
def elan(f):
    """chemin parcouru en plus (m) et part de l'élan (0..1)"""
    t = np.clip((f - F_ELAN) / (LAST - DEC - F_ELAN), 0, None); n = LAST - DEC - F_ELAN; return float(V_ELAN * n * (_rampe(t) if t <= 1 else .5 + (t - 1))), float(np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1)))


def etat(f):
    """position, assiette et cap (degrés) à l'instant f"""
    y = plateau(f, 17, 31, 48, 66, _y0 + .021, Y_FIN, .0014, .15 / FPS); z = plateau(f, 16, 31, 46, 64, _z0 - .0105, Z_FIN, -.0006, .0004)
    x = quint(f, F_REGARD, F_POSE, .012, X_FIN, .0004, -.0003); p = plateau(f, 16, 28, 48, 65, P_PAGE + .3, P_FIN, .015, .004); c = quint(f, F_REGARD, F_POSE, -1.0, _e("CF", .35), .01, .0)
    d, s = elan(f); return (x + d * U_ELAN[0], y + d * U_ELAN[1], z + d * U_ELAN[2]), p - _e("PIQUE", .9) * s + RELEVE * smooth((f - 42) / 19), c


def chemin(f):
    """position et point visé"""
    (x, y, z), p, c = etat(f); p, c = math.radians(p), math.radians(c); return (x, y, z), (x + math.sin(c) * math.cos(p) * 2, y + math.cos(c) * math.cos(p) * 2, z + math.sin(p) * 2)


TREMBLE = .35
def cam(f, w=1600, h=670):
    """la caméra de n9c.py à l'image f (même calcul que b3d.aim, bougé compris), pour la finition : flou de mouvement"""
    o, v = (np.array(q, float) for q in chemin(f)); d = np.linalg.norm(v - o); n = lambda k, q: math.sin(f * q + k) + .5 * math.sin(f * q * 2.17 + 2.3 * k) + .25 * math.sin(f * q * 4.31 + 5.1 * k)
    v = v + np.array([n(1., .13), n(2.7, .11), n(4.1, .15)]) * TREMBLE * .0016 * d; r = TREMBLE * .0012 * n(6.3, .09); a = (v - o) / np.linalg.norm(v - o); x = np.cross(a, [0, 0, 1.]); x /= np.linalg.norm(x); y = np.cross(x, a); c, s = math.cos(r), math.sin(r)
    M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = x * c + y * s, y * c - x * s, -a, o; return {"matrix": M.tolist(), "fx": FOCALE / 36., "shift": [0, 0], "res": [w, h]}


def flou_loin(f, W):
    """rayon, en pixels, de la tache de flou d'un point très éloigné (image de W pixels de large)"""
    F = FOCALE * 1e-3; return .5 * F * F / OUV / max(foyer(f) - F, 1e-3) / 36e-3 * W


def foyer(f):
    """distance de mise au point (le long de l'axe) : la page, puis lui ; bascule régulière en dioptries, en avance sur le regard"""
    k = smooth((f - 20) / 28); return 1 / (1 / _e("D0", D_PAGE - .004) * (1 - k) + 1 / 15.2 * k)


if __name__ == "__main__":
    print("feuilles : %d x %d = %d ; rangs de y = %.2f à %.2f (table de %.2f à %.2f)" % (NX, NY, NB, rang_y(0) - LO / 2, rang_y(NY - 1) + LO / 2, TY0, TY1)); V = feuilles(1); print("sommets", V.shape, "coin le plus haut %.1f mm" % ((V[..., 2].max() - ZT) * 1e3))
    b = np.array([[V[k, :, i].min() for i in (0, 1)] + [V[k, :, i].max() for i in (0, 1)] for k in range(NB)]); ch = [(i, j) for i in range(NB) for j in range(i + 1, min(NB, i + 8)) if b[i, 0] < b[j, 2] and b[j, 0] < b[i, 2] and b[i, 1] < b[j, 3] and b[j, 1] < b[i, 3]]; print("feuilles qui se touchent :", ch)
    vmax = 0
    for f in (-9, 1, 12, 22, 30, 36, 40, 44, 48, 52, 54, 56, 58, 60, 62, 64, 66, 67): (x, y, z), p, c = etat(f); v = np.linalg.norm(np.subtract(etat(f + .5)[0], etat(f - .5)[0])) * 24; print("image %2d : x %.3f y %.3f z %.3f assiette %6.1f  %.2f m/s  %.0f deg/s foyer %.2f  levé max %.0f mm (%d feuilles)" % (f, x, y, z, p, v, (etat(f + .5)[1] - etat(f - .5)[1]) * 24, foyer(f), leve(f).max() * 1e3, (leve(f) > .003).sum()))
    print("T_REGARD %.3f s, T_SOUFFLE %.3f s, T_PASSAGE %.3f s, T_ELAN %.3f s" % (T_REGARD, T_SOUFFLE, T_PASSAGE, T_ELAN))
