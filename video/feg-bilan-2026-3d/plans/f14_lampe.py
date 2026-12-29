"""f14_lampe : « Ce soir-là, j'ai éteint la lampe. » Le menuisier de dos tend la main vers la chaînette ; clic (2,1 s) ; l'ampoule meurt ; il ne reste que la fenêtre bleue, la lune sur son épaule, la poussière en l'air. Il baisse le bras.
Repère : celui de ch_atelier.py. Temps (24 i/s) : T0 les doigts prennent la chaînette ; TC clic ; TL il lâche ; TB le bras est en bas."""
import sys, os
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")]
from b3d import *
s = reset(); from f02_decor import *; import f14_commun as K
NOM = "f14_lampe"; LAST = 108; T0, TC, TL, TB = K.T0, K.TC, K.TL, K.TB; E_ = lambda k, d: float(os.environ.get(k, d)); RAD = math.radians
AMPB = Vector(K.AMP); R = atelier_nuit(planches=False, amp=AMPB, toit=True); R["bulbe"].scale = (1.35,) * 3; R["bulbe"].location.z += .012; sans_boule(R)
for n in ("cross_pein_hammer", "measuring_tape_01", "clipboard"):       # l'établi est rangé
    if n in bpy.data.objects: bpy.data.objects[n].hide_render = True
# ---- le menuisier : sa main droite sur la chaînette
DIR = RAD(E_("DIR", 60)); av = Vector((-math.sin(DIR), math.cos(DIR), 0)); dr = Vector((math.cos(DIR), math.sin(DIR), 0)); PINCE = Vector((-.036, -.252, 1.955)); BAS = -.048      # prise des doigts dans le repère du personnage ; BAS : il est un peu descendu (pieds hors champ)
MAIN = AMPB - av * E_("ECART", .088) + dr * E_("COTE", .0); q = Matrix.Rotation(DIR + math.pi, 3, "Z") @ PINCE; MEN = Vector((MAIN.x - q.x, MAIN.y - q.y, BAS)); ZM = BAS + .0267 + PINCE.z; MAIN.z = ZM
etat = lambda f: 1.25 * (1 - ease(f, -34, T0, "smooth")) if f <= TL else 4. * ease(f, TL, TB, "smooth"); tire = lambda f: ease(f, TC - 4, TC, "in") * (1 - .55 * ease(f, TC + 2, TC + 9, "smooth"))
W_ = {}
def bouge(f, q, V):                                                      # la main descend de deux centimètres avec la chaînette, l'avant-bras suit
    if q not in W_:
        P = np.asarray(G_.donnees("menuisier_lampe")[q + "/v"], float); W_[q] = (np.clip((P[:, 2] - 1.60) / .24, 0, 1) * ((P[:, 1] < -.16) | (P[:, 0] < -.125))) if q == "corps" else np.zeros(len(P))
    V = V.copy(); V[:, 2] -= .021 * tire(f) * W_[q] * max(0., 1 - etat(f)); return V
H = Poses(K.POSES, MEN, DIR, etat, bouge); H.P["chemise"][:] = K.defroisse(H.P["chemise"], G_.donnees("menuisier_lampe")["chemise/f"], zone=lambda V: ((V[:, 0] < -.08) & (V[:, 2] > 1.30)).astype(float))      # épaule du bras levé : le tissu tassé se déchirait en éclats blancs
from raccord_bras import raccorde; D_ = G_.donnees("menuisier_lampe"); H.P["corps"][:] = raccorde(H.P["corps"], H.P["chemise"], D_["corps/f"], D_["chemise/f"])      # le bras levé était un tube coupé à 8 cm de la manche : il rejoint maintenant l'épaule
# ---- la douille à tirette, la chaînette (tenue, puis lâchée : elle se balance un peu)
def courbe(f):
    s0 = AMPB - av * .0416 + Vector((0, 0, .084)); m = Vector((MAIN.x, MAIN.y, ZM - .021 * tire(f))); lib = max(0., f - TL) / 24.; pend = s0 - av * .006; pris = ease(f, T0 - 7, T0, "smooth") * (1 - ease(f, TL, TL + 5, "out")); os_ = math.exp(-1.6 * lib) * math.sin(lib * 7.6 + .5) * .030 * (f > TL); n = 9; L = .270
    out = []
    for i in range(n):
        u = i / (n - 1); a = s0.lerp(m, u) + Vector((0, 0, -.004 * math.sin(math.pi * u))); b = Vector((pend.x, pend.y, s0.z - L * u)) - av * (os_ * u ** 1.3 + .004 * math.sin(f * .11) * u * (f < T0)) + dr * (os_ * .4 * u); out.append(b.lerp(a, pris))
    return out
DC = douille_chaine(AMPB, -av, courbe); bpy.data.objects["douille_sortie"].scale = (1, 1, 1.88)                 # bec allongé : la chaînette pend à 4,8 cm de l'axe, hors du verre (rayon 4,05 cm)
FPH = [n.inputs["Emission Strength"] for m in R["bulbe"].data.materials for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED" and "base" in m.name]; print("INFO filament du modèle :", [x.default_value for x in FPH])      # le modèle Poly Haven a son propre filament lumineux : il doit s'éteindre aussi
# ---- la perceuse au repos, un rond de sciure sur le plateau vide
PX, PY, PR = E_("PX", -1.56), E_("PY", .62), RAD(E_("PR", 58)); PC = poste(PX, PY, PR); PC["volant"].rotation_euler = (RAD(38), 0, 0); sciure_rond((PX, PY, BILLOT + PLATEAU))
# ---- la nuit et la lune
dehors(E_("CIEL", 1.15), (3.74, 2.12), (2.30, 1.74), ((1.3, 2.75, 1.0, .26, 2.05), (2.95, 3.75, .86, .22, 3.2), (4.0, 5.6, 1.06, .30, 4.55))); R["monde"].inputs[1].default_value = E_("MONDE", .16); R["fenetre"].data.energy = E_("NUIT", 34.); R["fenetre"].data.color = (.36, .57, 1.); LU = sun([-x for x in K.LUNE], E_("LUNE", .85), (.50, .70, 1.), 1.1, "lune")
AMP_ = R["ampoule"].data; FIL = R["filament"]; FC = FIL.node.inputs[0]
cam = camera(E_("LENS", 32), 2.8); CX, CY, CZ = E_("CX", 0.), E_("CY", -2.35), E_("CZ", 1.50)
def animate(f):
    u = ease(f, -10, LAST + 30, "smooth"); o = Vector((CX, CY, CZ)); c = Vector((E_("TX", -1.62), E_("TY", .0), E_("TZ", 1.63))); d = (c - o); aim(cam, o + d * (.055 * u), c, lens=E_("LENS", 32), focus=MEN + Vector((0, 0, 1.6)), shake=.10, f=f)
    H.tete(f); k, kf = K.vie(f), K.braise(f); v = 1 + .012 * math.sin(f * 1.9) * math.sin(f * .37); AMP_.energy = E_("WATT", 46.) * k * v; AMP_.color = tuple(a + (b - a) * (1 - k) ** .7 for a, b in zip((1., .66, .34), (1., .16, .02))); AMP_.keyframe_insert("color", frame=f); cle(FIL, 60. * kf, f); [cle(x, 10. * k * k, f) for x in FPH]; cle(FC, tuple(a + (b - a) * (1 - kf) ** .5 for a, b in zip((1., .62, .28), (1., .09, .008))) + (1.,), f)
    DC["poucier"].location = Vector(courbe(f)[-1])
vivre(); compteur(); rebonds_simples(); run(NOM, LAST, animate, [cam, H.cheveux, R["ampoule"], DC["poucier"]], bounces=(5, 3, 2, 2, 6))
