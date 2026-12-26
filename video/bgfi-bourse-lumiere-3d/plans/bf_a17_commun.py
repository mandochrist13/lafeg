"""A17 « Plus d'un sur dix » : tout ce qui est partagé par la scène, la finition et le film (numpy seul).
Repère de A18 : x = est, y = nord, z = hauteur au-dessus de l'eau ; quai en bas de l'image, bord à y = -107,5.

    position(f), penche(f), focale(f), matrice(f), cam(f, w, h)   # f peut être fractionnaire
    CONT : 70 conteneurs (travée, rang, x, y, ouvert, teinte) ; LAMPES : toutes les lampes des huit conteneurs ouverts
    TEXTE, EM, LIGNE : le texte peint sur le quai (posé en finition)"""
import math, os, sys
import numpy as np
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")]
import bf_commun as K, bf_a18_commun as K18
N = K.images("a17"); T0 = K.temps("a17", 1); FPS = 24.0
# ---------------------------------------------------------------- le quai (celui de A18)
QUAI_N, QUAI_Z, QX0, QX1, QY0 = K18.QUAI_N, K18.QUAI_Z, K18.QX0, K18.QX1, K18.QY0
RAILS = (QUAI_N - 3.6, QUAI_N - 9.2)                                                 # rails de grue de la texture de A18
MATS = [(x, QUAI_N - 2.9) for x in (-124.0, -102.0, -80.0, -58.0, -36.0)]            # lampadaires de A18 (x = -58, -36), prolongés vers l'ouest au même pas ; mât 2 m plus près de l'eau que dans A18, pour qu'aucun ne coupe le texte vu d'en haut
TETES = [(x, y + 1.5, 10.9) for x, y in MATS]
# ---------------------------------------------------------------- le navire : dix travées de sept conteneurs de 20 pieds
XC, YC = -77.5, -96.30; BAU = 20.6; Z_PONT, Z_CALE = 6.0, 7.2                        # milieu des travées, axe du navire, largeur, pont, dessus des panneaux de cale
LC, WC, HC, PX, PY = 6.06, 2.44, 2.59, 6.95, 2.52
TRAV = XC + PX * (np.arange(10) - 4.5); RANG = YC + PY * (np.arange(7) - 3.0)         # travée 0 = la plus en avant (ouest) ; rang 0 = côté quai
OUVERTE, SEUL = 2, (3, 0)                                                            # la travée ouverte, et le conteneur ouvert de la travée voisine
Z_FOND = Z_CALE + .16; DX, DY = 2.90, 1.135                                          # plancher des conteneurs ouverts, demi-dimensions intérieures utiles
AVANT, ETRAVE = -113.6, -139.5                                                       # fin de la partie droite de la coque, bout de l'étrave
CHATEAU = (-40.2, -22.0, YC - 9.3, YC + 9.3, 16.7)                                   # x0, x1, y0, y1, toit
TEINTES = np.array([(.024, .056, .118), (.040, .108, .215), (.115, .170, .225), (.235, .270, .170), (.140, .180, .120), (.395, .405, .390), (.200, .215, .225), (.070, .092, .115), (.300, .330, .250), (.030, .078, .150)])
def demi(x):
    """demi-largeur du pont : droite, puis resserrée vers l'étrave"""
    u = np.clip((AVANT - np.asarray(x, float)) / (AVANT - ETRAVE), 0, 1); return BAU / 2 * (1 - u ** 2.3) ** .82
def _conteneurs():
    r = np.random.default_rng(41); L = []; g = np.full((10, 7), -1)
    for i in range(10):
        for j in range(7):
            ouvert = i == OUVERTE or (i, j) == SEUL; interdit = {g[i - 1, j] if i else -1, g[i, j - 1] if j else -1}
            p = np.array([1.1, 1.25, 1.1, .95, .85, .60, .95, .70, .70, 1.0]); p[[k for k in interdit if k >= 0]] = 0; c = int(r.choice(10, p=p / p.sum())); g[i, j] = c
            L.append((i, j, TRAV[i] + r.normal(0, .014), RANG[j] + r.normal(0, .007), ouvert, c))
    return L
CONT = _conteneurs()
assert len(CONT) == 70 and sum(c[4] for c in CONT) == 8
# ---------------------------------------------------------------- notre fanal et les autres
F_CONT = (OUVERTE, 1); _fc = next(c for c in CONT if c[:2] == F_CONT)
FANAL = np.array([_fc[2] - .12, _fc[3] + .30, Z_FOND]); FANAL_RZ = -.18
def _lampes():
    """positions irrégulières (écart minimal, tirage au hasard) : environ 90 par conteneur, serrées autour de notre fanal"""
    out = []
    for q, c in enumerate([c for c in CONT if c[4]]):
        r = np.random.default_rng(700 + q); nous = c[:2] == F_CONT; P = []; vise = int(r.integers(86, 95)); essais = 0
        if nous: vise = 122; P = [np.array(v) + FANAL[:2] - (c[2], c[3]) for v in [(-.180, -.390), (.445, -.430), (.150, -.535)]]                # trois au premier plan, placées à la main
        while len(P) < vise and essais < 90000:
            essais += 1; p = np.array([r.uniform(-DX, DX), r.uniform(-DY, DY)]) * (.985, .96); d = .245
            if nous:
                v = p + (c[2], c[3]) - FANAL[:2]; l = float(np.hypot(*v)); d = r.uniform(.160, .215) if l < 1.35 else .25
                if essais < 30000 and l > 1.35: continue                            # d'abord les voisines
                if l < .215 or (abs(v[0]) < .17 and -.52 < v[1] < 0): continue                    # rien ne cache notre fanal
                if len(P) > 60 and l <= 1.35 and essais < 60000: continue
            if P and np.min(np.hypot(*(np.array(P) - p).T)) < d: continue
            P.append(p)
        P = np.array(P); out.append(np.c_[P + (c[2], c[3]), np.full(len(P), Z_FOND), np.full(len(P), q)])
    return np.concatenate(out)
_L = _lampes(); LAMPES = _L[:, :3]; L_CONT = _L[:, 3].astype(int); NL = len(LAMPES)
_r = np.random.default_rng(99); L_ECH = np.clip(_r.normal(.96, .085, NL), .76, 1.16); L_ROT = np.c_[_r.normal(0, .028, (NL, 2)), _r.random(NL) * math.tau]
L_FORCE = np.clip(_r.lognormal(-.03, .33, NL), .42, 1.9); _g = np.clip(_r.normal(.965, .050, NL), .84, 1.05); L_TEINTE = np.c_[np.ones(NL), _g, np.clip(_r.normal(.86, .17, NL), .42, 1.12) * _g ** 2]
H_FEU = .1025; H_ANSE = .338                                                         # du fanal : hauteur de la flamme, hauteur de l'anse
VOISINES = np.argsort(np.hypot(*(LAMPES[:, :2] - FANAL[:2]).T))[:34]                 # celles qui reçoivent une vraie lampe dans la scène
EL = math.radians(13.0)                                                               # hauteur du premier soleil (azimut de A18, 101 degrés)
# ---------------------------------------------------------------- la caméra
T_MONTE, T_HAUT, T_FIN = 79.45, 80.60, 82.25; H1, H2 = 62.0, 75.0; V1, V2 = 6.8, 11.2; Y1 = -101.60; VN = 11.3; T_NORD = .75
D0, TH0 = 1.3407, math.radians(58.0)                                                 # distance et bascule du début : la flamme est vue à 29 degrés sous l'horizontale (plus raide, le chapeau du fanal la cache)
F0, F1 = 27.0, 24.0; CX, CZ = .02, .0225                                              # focales ; point visé sur le fanal
_t = np.arange(T0 - .5, T_HAUT + 1e-9, 1 / 4800.0)
def _pas(x, a, b): u = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return u * u * u * (u * (6 * u - 15) + 10)
def _profil():
    zf = FANAL[2] + CZ; a = math.log(D0 * math.cos(TH0)); b = math.log(H1 - zf); fin = V1 / (H1 - zf); u = np.clip((_t - T_MONTE + .035) / (T_HAUT - T_MONTE + .035), 0, 1); cloche = u ** 1.45 * (1 - u) ** 2.45
    lent = -.42 * (1 - _pas(_t, T_MONTE - .10, T_MONTE + .06)) * (_t >= T0 - .5); queue = fin * _pas(u, .72, 1.0); dt = _t[1] - _t[0]; i0 = np.searchsorted(_t, T0); S0 = np.cumsum(lent + queue) * dt; S0 -= S0[i0]; C = np.cumsum(cloche) * dt; C -= C[i0]; k = (b - a - S0[-1]) / C[-1]
    return a + S0 + k * C
_S = _profil()
def _hermite(s, p0, p1, m0, m1): return (2 * s ** 3 - 3 * s ** 2 + 1) * p0 + (s ** 3 - 2 * s ** 2 + s) * m0 + (-2 * s ** 3 + 3 * s ** 2) * p1 + (s ** 3 - s ** 2) * m1
def temps(f): return T0 + (np.asarray(f, float) - 1) / FPS
def image(t): return 1 + (t - T0) * FPS
def position(f):
    t = float(temps(f)); zf = FANAL[2] + CZ; x0, y0 = FANAL[0] + CX, FANAL[1] - D0 * math.sin(TH0)
    if t <= T_HAUT: z = zf + math.exp(float(np.interp(t, _t, _S)))
    elif t <= T_FIN: z = float(_hermite((t - T_HAUT) / (T_FIN - T_HAUT), H1, H2, V1 * (T_FIN - T_HAUT), V2 * (T_FIN - T_HAUT)))
    else: z = H2 + V2 * (t - T_FIN)
    zd = zf + D0 * math.cos(TH0); g = max(0.0, (z - zd) / (H1 - zd)) if t <= T_HAUT else 1.0; x = x0 + (XC - x0) * g; y = y0 + (Y1 - y0) * g
    if z < zd: y = FANAL[1] - (z - zf) * math.tan(TH0)                               # légère avancée, dans l'axe du regard
    s = min(max((t - (T_FIN - T_NORD)) / T_NORD, 0.0), 1.0); y += VN * T_NORD * s ** 4 / 4 * 1.0 + (VN * (t - T_FIN) if t > T_FIN else 0.0); return np.array([x, y, z])
def penche(f):
    """bascule de la caméra : 0 = droit vers le bas, nord en haut. Elle garde notre fanal à mi-hauteur, puis se met d'aplomb avant 80,30 s"""
    p = position(f); t = float(temps(f)); a = math.atan2(FANAL[1] - p[1], p[2] - FANAL[2] - CZ); return a * (1 - float(_pas(t, 79.88, 80.27)))
def focale(f): return F0 + (F1 - F0) * float(_pas(float(temps(f)), 79.42, 80.25))
def matrice(f):
    a = penche(f); M = np.eye(4); M[1, 1] = M[2, 2] = math.cos(a); M[1, 2] = -math.sin(a); M[2, 1] = math.sin(a); M[:3, 3] = position(f); return M
def cam(f, w=1600, h=670): return {"matrix": matrice(f).tolist(), "fx": focale(f) / 36.0, "shift": [0, 0], "res": [w, h]}
def ecran(P, f, w=1920, h=804):
    """points du monde → pixels (x, y), profondeur"""
    M = matrice(f); q = (np.atleast_2d(np.asarray(P, float)) - M[:3, 3]) @ M[:3, :3]; k = focale(f) / 36.0 * w; d = -q[:, 2]; return np.c_[w / 2 + k * q[:, 0] / d, h / 2 - k * q[:, 1] / d, d]
def _proches(n=10): q = ecran(LAMPES + (0, 0, .12), 2); vu = (q[:, 2] > .3) & (np.abs(q[:, 0] - 960) < 1110) & (np.abs(q[:, 1] - 402) < 550); return np.argsort(np.where(vu, q[:, 2], 1e9))[:n]
PROCHES = _proches(); VOISINES = np.union1d(VOISINES, PROCHES)                       # les plus proches de la caméra au début : vrai verre et vraie flamme
# ---------------------------------------------------------------- le texte peint (posé en finition)
TEXTE = "+ de 10\u00a0% du capital d\u00e9tenu par le public"; LONG = 70.0; LIGNE = -116.00      # longueur sur le quai (m), ligne de base (y)
if __name__ == "__main__":
    print("conteneurs", len(CONT), "ouverts", sum(c[4] for c in CONT), "lampes", NL, np.bincount(L_CONT)); print("fanal", FANAL)
    for f in list(range(1, 8)) + list(range(8, 34, 2)) + [34, 40, 46, 52, 57, 62, 66, 68, 70, 72, 73]:
        p = position(f); v = (position(f + .5) - position(f - .5)) * FPS; q = ecran([FANAL + (0, 0, CZ)], f)[0]; print("f %2d t %.3f  x %.2f y %.2f z %.2f  penche %.1f  mm %.1f  v (%.1f %.1f %.1f)  fanal a l'ecran %.0f %.0f d %.2f" % (f, temps(f), *p, math.degrees(penche(f)), focale(f), *v, *q))
