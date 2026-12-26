"""Ce qu'on voit derrière la vitre dans A14 et A16, calculé en couches de lumière séparées, sur fond transparent, à quelques instants seulement (« clés »).
    JEU=navire14 | pilote | navire16 (avec le portique et le quai) | panier16 ; image n° 1 + clé x 3 + couche (0 ciel, 1 lampes, 2 étoile)
bf_a14_ranger.py range ensuite les images dans lib/bf_a14/. La finition (bf_a14_fini.py) éclaire, recale entre deux clés, ajoute le ciel, la mer, les faisceaux et les lampes."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bf_phare import *; import bf_a14_commun as C, bf_a14_ranger as G
JEU = os.environ.get("JEU", "navire14"); plan = "a16" if JEU.endswith("16") else "a14"; CLES = G.CLES[JEU]; NC = len(G.COUCHES); s = reset(); vl = s.view_layers[0]
w = hdri(C.CIELS[plan]["nom"], rot=C.rot_ciel(plan), strength=C.CIELS[plan]["force"], tint=C.CIELS[plan]["teinte"]); mp = next(n for n in w.node_tree.nodes if n.type == "MAPPING"); mp.inputs["Scale"].default_value = (-1, 1, 1); fond = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); s.render.film_transparent = True
so = sun(tuple(-C.SOLEIL), 1.0, tuple(K.BLANC), .5, "etoile")
R = []
if JEU.startswith("navire"):
    from bf_navire import navire, PILES
    P_ = np.array(PILES)
    if JEU == "navire16": P_[2] = (2, 3, 2, 3, 3, 2, 2); N_ = navire("flanc", pays=False, piles=P_, ouverte=G.TRAVEE, voisine=(G.TRAVEE + 1, 0), watts=float(os.environ.get("WATTS", "900")))
    else: N_ = navire("flanc", pays=False, watts=float(os.environ.get("WATTS", "900")))
    R = [N_["racine"]]
if JEU == "navire16":
    from bf_acier import *
    def grue(X):
        """portique de quai derrière le navire (repère du navire) : quatre jambes, portail, flèche double vers nous, chevalet, tirants, cabine"""
        A, G = Acier(), Acier(); zf = C.Z_CHARIOT + 1.9
        for sx in (-1, 1):
            for y in (19.0, 37.0): A.boite((1.5, 1.7, zf - 4.2), (X + sx * 9, y, (zf + 4.2) / 2), ch=.05); A.boite((2.6, 3.2, 1.3), (X + sx * 9, y, 3.75), ch=.05)
            A.barre((X + sx * 9, 19, 17), (X + sx * 9, 37, 17), 1.1, 1.5); A.barre((X + sx * 9, 19, 17.5), (X + sx * 9, 37, 34), .55, .55); A.barre((X + sx * 9, 19, 5.0), (X + sx * 9, 37, 5.0), .9, 1.2); A.barre((X + sx * 3.1, -21, zf), (X + sx * 3.1, 50, zf), .95, 1.75); A.barre((X + sx * 3.1, 19, zf + .8), (X + sx * 1.0, 21, zf + 19), .75, .75); A.barre((X + sx * 3.1, 37, zf + .8), (X + sx * 1.0, 21, zf + 19), .5, .5); G.tube([(X + sx * 1.0, 21, zf + 19), (X + sx * 3.1, -17, zf + .8)], .13, 8); G.tube([(X + sx * 1.0, 21, zf + 19), (X + sx * 3.1, -1, zf + .8)], .11, 8); G.tube([(X + sx * 1.0, 21, zf + 19), (X + sx * 3.1, 49, zf + .8)], .11, 8)
        for y in (19.0, 37.0): A.barre((X - 9.7, y, zf - 1.2), (X + 9.7, y, zf - 1.2), 1.2, 1.7); A.barre((X - 9, y, 17), (X + 9, y, 17), 1.0, 1.4)
        A.barre((X - 1.6, 21, zf + 19), (X + 1.6, 21, zf + 19), .8, .8); A.barre((X - 9, 37, 17.5), (X + 9, 37, 33), .5, .5)
        for y in np.arange(-20.5, 50.1, 6.4): A.barre((X - 3.1, y, zf - .3), (X + 3.1, y, zf - .3), .45, .6)
        for sx in (-1, 1): [A.barre((X + sx * 4.2, y, zf + .9), (X + sx * 4.2, y, zf + 1.95), .06, .06) for y in np.arange(-20, 50, 2.1)]; A.barre((X + sx * 4.2, -20, zf + 1.95), (X + sx * 4.2, 50, zf + 1.95), .07, .07); A.barre((X + sx * 4.2, -20, zf + 1.4), (X + sx * 4.2, 50, zf + 1.4), .05, .05); A.barre((X + sx * 3.9, -20.5, zf + .86), (X + sx * 3.9, 50, zf + .86), .8, .06)
        A.boite((7.4, 4.6, 1.1), (X, 0, zf - 1.35), ch=.05); A.boite((2.1, 2.5, 2.3), (X + 3.0, 4.4, zf - 2.7), ch=.08); A.boite((7.0, 9.0, 4.2), (X, 43, zf + 3.1), ch=.08); return A.objet("grue", peinture("grue_sauge", tuple(np.array(K.SAUGE_LOGO) * .42), .5, .55, .9)), G.objet("tirants", cable())
    r = link(bpy.data.objects.new("quai", None)); O = list(grue(C.X_TRAVEE)); be = material("beton_quai", (.17, .165, .155), .85); bo = material("bord_quai", (.055, .055, .055), .7); O += [box("quai", (420, 90, 6), (60, 59, 0), be, .05), box("rive", (420, .7, .5), (60, 14.2, 2.95), bo, .05)]
    for o in O: o.parent = r
    R.append(r)
elif JEU == "panier16":
    from bf_portique import charge, poser_charge
    B = charge(101, "loin", False, dims=((12.10, 2.40, 2.62), (13, 2, 4))); R = [B["vide"]]; q = next(o for o in B["vide"].children if o.name.startswith("lampes")); np.save(os.path.join(C.LIB, "panier_lampes.npy"), np.array([v.co for v in q.data.vertices], np.float32)); print("INFO lampes", len(q.data.vertices), "haut", B["haut"], "h", B["h"])
elif JEU == "pilote":
    from bf_pilote import pilote, ecume
    B = pilote(); E = ecume(C.V_P, 200); R = [B["racine"], E]
LUM = [o for o in s.objects if o.type == "LIGHT" and o is not so]; EMI = [(n, n.inputs[1].default_value) for m in bpy.data.materials if m.node_tree for n in m.node_tree.nodes if n.type == "EMISSION"]
cam = camera(C.FOC); cam.data.shift_y = C.DEC
def animate(f):
    k, c = divmod(max(0, min(f, len(CLES) * NC) - 1), NC); t = CLES[k]; cam.location = tuple(C.oeil(C.avance(plan, t))); cam.rotation_quaternion = Quaternion((1, 0, 0), math.radians(90))
    if JEU == "panier16": x, y, z, a, b = C.panier(t); poser_charge(B, (x, y, z), (0, 0), a, z + 6.2)
    elif JEU.startswith("navire"):
        x, y, a = C.navire(plan, t)
        for o in R: o.location = (x, y, 0); o.rotation_euler = (0, 0, a)
    else: x, y, cap, tg, rl, dz = C.pilote(t); R[0].location = (x, y, dz); R[0].rotation_euler = (rl, -tg, math.radians(90 - cap)); R[1].location = (x, y, .01); R[1].rotation_euler = (0, 0, math.radians(90 - cap))
def couche(sc, *_):
    c = G.COUCHES[(sc.frame_current - 1) % NC]; fond.inputs[1].default_value = C.CIELS[plan]["force"] if c == "ciel" else 0.0; so.hide_render = c != "etoile"
    for l in LUM: l.hide_render = c != "lampes"
    for n, v in EMI: n.inputs[1].default_value = v if c == "lampes" else 0.0
bpy.app.handlers.frame_change_post.append(couche); vl.use_pass_diffuse_color = True
run("bf_a14_" + JEU, len(CLES) * NC, animate, [cam] + R, bounces=(4, 2, 2, 2, 8), passes=("position", "normal"))
