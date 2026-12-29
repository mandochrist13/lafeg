"""f04_charniere : l'établi, la nuit. Une charnière de laiton patiné, ouverte à 120°, frémit aux coups frappés ailleurs sur l'établi, puis sa lame bascule et claque : elle est fermée.
Images 1 à 95 (87 + 8). Coups : 22, 44, 66 ; la lame passe la verticale vers 73, claque à 79 (« charnières »), deux rebonds, repos à 87. La dernière image est la jumelle de la première de f04b_mer."""
import sys, os
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")]
from b3d import *
s = reset(); from f04_commun import *
E = lambda k, d: tuple(float(v) for v in os.environ[k].split(",")) if k in os.environ else d
COUPS, CLAC = (22, 44, 66), 79
O = OE; R = etabli_nuit(O, sciure_n=11000, vides=[(-.02, -.005, .028)], tas=[(.075, .045, .030, 900), (-.115, .075, .035, 700), (.16, .12, .05, 900)], lampe=E("LAMPE", (.66, .60, .58, 92.)), fen=E("FEN", (9.,))[0], plafond=E("PLAF", (.90,))[0])
C = charniere(); V = [pose_vis(O, .078, -.040, 205, 20), pose_vis(O, .098, -.012, 160, 100), pose_vis(O, .062, .052, 20, 60)]; V0 = [v.rotation_euler.to_matrix() for v in V]; L0 = [v.location.copy() for v in V]
un_ruban(O, -.172, .215, 24, 1, .86); un_ruban(O, .186, .255, 153, 2, .84, tours=1.0, r0=.031, r1=.022, queue=.125)      # deux copeaux de rabot, longs, flous
cr = crayon(); cr.rotation_euler = (math.radians(90), math.radians(4), math.radians(-62)); cr.location = O + Vector((.06, .235, .0040))
outil("hand_plane_no4", O, .34, .84, 12); outil("small_oil_can_01", O, -.33, .74, 40); outil("cross_pein_hammer", O, -.16, .52, 70, 90, 0, .013)
q, VOLET = lueur("reflet_volet", (1., .60, .28), E("VOLET", (.68,))[0], 1.1, .85, 1.35); q.location = O + Vector((-.50, -.34, .73)); q.rotation_euler = (q.location - O - Vector((-.012, .02, .024))).to_track_quat("Z", "Y").to_euler()   # ce que voit la lame levée : le mur éclairé derrière nous
cam = camera(27, 5.6)


def _chute():
    """la lame, tige articulée : elle part de 120° avec l'élan du dernier coup, passe la verticale, tombe ; angle d'ouverture par image de COUPS[2] à CLAC, puis deux rebonds"""
    a = math.radians(30 - TAU0); w = -8.6; k = 1.; dt = 1 / 2400; A = [a]
    while a > -math.radians(90 + TAU0): w += (320 * math.sin(a) - 1.6 * w * 0) * dt; a += w * dt; A.append(a)
    A = np.degrees(np.array(A)) + 90 + TAU0; t = np.linspace(0, 1, len(A)); return lambda u: float(np.interp(u, t, A))
_ch = _chute()
def fremit(f, f0, amp, w=1.45, tau=4.2): u = f - f0; return amp * math.exp(-u / tau) * math.sin(w * u) if u > 0 else 0.
def ouverture(f):
    if f <= COUPS[2]: return 120. + fremit(f, COUPS[0], 1.3) + fremit(f, COUPS[1], 2.4)
    if f <= CLAC: return max(0., _ch((f - COUPS[2]) / (CLAC - COUPS[2])))
    for f0, f1, h in ((CLAC, 82.6, 7.5), (82.6, 85.2, 2.2)):
        if f < f1: u = (f - f0) / (f1 - f0); return h * 4 * u * (1 - u)
    return 0.
def saut(f, k=1.): return sum(h * max(0., 4 * u * (1 - u)) for f0, h in zip(COUPS + (CLAC,), (.00025, .0004, .0009, .0007)) for u in ((f - f0) / 2.6,) if 0 < u < 1) * k
def animate(f):
    c = ease(f, CLAC, CLAC + 5, "out"); le = 1.7 * math.exp(-(f - CLAC) / 2.2) * abs(math.sin(1.15 * (f - CLAC))) if f > CLAC else 0.
    pose_charniere(C, O, -.012 + .0012 * c - .0004 * ease(f, 66, 69, "out"), .010 - .0010 * c, -24 + 1.3 * c, ouverture(f), le, saut(f))
    for k, v in enumerate(V):
        r = sum(fremit(f, f0, a, 1.3 + .2 * k, 3.) for f0, a in zip(COUPS + (CLAC,), (3., 5., 12., 8.))) + (6 + 5 * k) * ease(f, 66, 72, "out"); v.rotation_euler = (V0[k] @ Matrix.Rotation(math.radians(r), 3, "Z")).to_euler(); v.location = L0[k] + Vector((0, 0, saut(f, .8)))
    t = ease(f, 4, 82, "smooth"); pose(cam, O, lerp((.052, -.330, .083), (.018, -.245, .066), t), lerp((.030, .0, .032), (.018, .0, .034), t), 27, focus=lerp((-.012, .012, .024), (-.012, -.004, .009), ease(f, 68, 84)), shake=.25, f=min(f, 84))
run("f04_charniere", 95, animate, [cam, C["vide"], C["mobile"]] + V, blur=E("FLOU", (.5,))[0], before=sans_memoire, bounces=(5, 3, 3, 2, 6))
