"""f04_commun.py : l'établi (nuit) et la table (jour), un même objet à la même place dans l'image. À importer après b3d.reset(). Mètres ; les formes en mm quand c'est dit.
Principe : tout objet se construit autour de son ANCRE (point posé sur le bois). Dans les deux mondes la caméra regarde vers +y, la droite de l'image est +x ; on passe de l'établi à la table par une simple translation de l'ancre, donc le raccord est exact.
  OE, OT                       ancres : établi (dessus à .88) et table (dessus à .745)
  pose(cam, O, loc, cible, …)  caméra donnée par rapport à l'ancre
  etabli_nuit(O, …)            l'atelier la nuit autour de l'ancre : plateau usé vu de près, ampoule à droite, fenêtre bleue à gauche → dict
  sciure(O, …)                 poussière de bois ; un_ruban(O, x, y, cap, …) : copeau long de rabot, une boucle ou une boucle et demie
  charniere(), vis_bois()      charnière de laiton patiné (lame mobile animée), vis à bois fendues
  fiche(), cable(…)            fiche mâle ronde à deux broches et son câble usé
  coin(…)                      cale de bois en biseau
  crayon(…)                    crayon de menuisier rouge, plat, taillé au couteau"""
import sys, os
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")]
from ch_outils import *
import ch_atelier as _A
import bmesh
ZE, ZT = .88, .745
OE, OT = Vector((-2.45, .15, ZE)), Vector((.0, 2.58, ZT))


# ------------------------------------------------------------------ caméra
def pose(cam, O, loc, cible, lens=None, focus=None, roll=0., shake=0., f=0):
    """comme aim(), en coordonnées de l'ancre ; focus : point (coordonnées de l'ancre) ou distance"""
    O = Vector(O); aim(cam, O + Vector(loc), O + Vector(cible), lens, focus if focus is None or isinstance(focus, (int, float)) else O + Vector(focus), roll, shake, f)


# ------------------------------------------------------------------ matières
def _tex(m, aid, uv, taille, rot=0.):
    F = tex_files(aid); q = etire(m, uv, (1 / taille,) * 3, (0, 0, rot)); return {k: image(m, p, q, k != "diff") for k, p in F.items()}


def bois_etabli(nom="bois_etabli", teinte=(1.46, .76, .35), sciure_=.55):
    """dessus d'établi usé, vu de près : fil droit et pores du bois (photo, 8 points par mm), taches et usure d'une vieille table, rayures, sciure tassée dans les pores et les joints"""
    m = material(nom, (.2, .12, .07), .6, 0., Specular_IOR_Level=.22); uv = uvco(m); W_ = _tex(m, "american_walnut_veneer", uv, .52); T = _tex(m, "wood_table_worn", uv, .80); al, bo, bt = attr(m, "al"), attr(m, "bord"), attr(m, "bout"); po = monde_(m)
    lu = N_(m, "ShaderNodeRGBToBW", {0: W_["diff"]}).outputs[0]; lt = N_(m, "ShaderNodeRGBToBW", {0: T["diff"]}).outputs[0]; pore = remap(m, lu, .150, .095)       # luminances linéaires : fil .10 à .21, pores au-dessous
    v = math_(m, "MULTIPLY_ADD", al, .30, .80); fil = remap(m, lu, .105, .205, .30, 1.50, False); us = remap(m, lt, .012, .075, .38, 1.45, False); k = math_(m, "MULTIPLY", math_(m, "MULTIPLY", fil, us), v)
    c = mixc(m, 1., tuple(.155 * t for t in teinte), N_(m, "ShaderNodeCombineColor", {0: k, 1: math_(m, "POWER", k, 1.12), 2: math_(m, "POWER", k, 1.25)}).outputs[0], "MULTIPLY"); c = mixc(m, .30, c, mixc(m, 1., T["diff"], (1.5, 1.35, 1.2), "MULTIPLY"))
    g = noise(m, po, 11, 6, .62); g2 = noise(m, po, 420, 3, .6); c = mixc(m, math_(m, "MULTIPLY", remap(m, g, .50, .76), .38), c, (.040, .026, .017)); c = mixc(m, math_(m, "MULTIPLY", bo, .5), c, (.045, .028, .018))
    ra = image(m, AC + "/Scratches005/Scratches005_2K-JPG_Opacity.jpg", etire(m, uv, (1 / .24,) * 3, (0, 0, .7))); c = mixc(m, math_(m, "MULTIPLY", ra, .30), c, (.42, .27, .16))
    f = math_(m, "MULTIPLY", math_(m, "MULTIPLY", pore, remap(m, noise(m, po, 23, 5, .65), .36, .66)), sciure_); f = math_(m, "MULTIPLY", f, remap(m, g2, .30, .62)); c = mixc(m, f, c, (.48, .30, .18)); wire(m, c, "Base Color")
    ro = math_(m, "MULTIPLY_ADD", T["rough"], .50, .16); ro = math_(m, "ADD", ro, math_(m, "ADD", math_(m, "MULTIPLY_ADD", g, .22, -.11), math_(m, "MULTIPLY", pore, .25)), clamp_=True); wire(m, ro, "Roughness")
    nm = N_(m, "ShaderNodeNormalMap", {"Strength": .9, "Color": W_["nor"]}, uv_map="uv").outputs[0]; n = bump(m, lu, .0011, .7, nm); n = bump(m, T["disp"], .0008, .6, n); n = bump(m, g2, .00006, .5, n); n = bump(m, ra, -.00005, .5, n); wire(m, bump(m, math_(m, "MULTIPLY", f, g2), .0006, .6, n), "Normal"); return m


def laiton_vieux(nom="laiton_vieux", clair=(.83, .56, .215), sombre=(.27, .145, .052), r=(.17, .40), patine=.62, taille=.10, creux=0., vert=.35):
    """laiton d'une vieille charnière : poli là où l'on touche, brun dans les creux, rayures fines, traces de doigts, un rien de vert-de-gris"""
    m = material(nom, clair, .3, 1.); co = objco(m); ob = N_(m, "ShaderNodeObjectInfo").outputs["Random"]; co = N_(m, "ShaderNodeVectorMath", {0: co, 1: N_(m, "ShaderNodeCombineXYZ", {0: math_(m, "MULTIPLY", ob, 1.7), 1: math_(m, "MULTIPLY", ob, 2.3), 2: math_(m, "MULTIPLY", ob, 3.1)}).outputs[0]}, operation="ADD").outputs[0]
    q = etire(m, co, (1 / taille,) * 3); I = lambda a, f, **k: image(m, AC + "/%s/%s_2K-JPG_%s.jpg" % (a, a, f), q, projection="BOX", projection_blend=.15, **k); ra = I("Scratches005", "Opacity"); q = etire(m, co, (1 / .16,) * 3, (.3, .2, .5)); do = I("Fingerprints002", "Opacity"); q = etire(m, co, (1 / .075,) * 3, (0, 0, 1.57)); im = I("SurfaceImperfections003", "Opacity")
    a = noise(m, co, 38, 6, .62); b = noise(m, co, 160, 5, .6); p = noise(m, co, 900, 2, .5); bo, cr = attr(m, "bord"), attr(m, "creux")
    te = math_(m, "ADD", math_(m, "MULTIPLY", remap(m, a, .40, .70), patine), math_(m, "MULTIPLY", remap(m, im, .08, .55), .55)); te = math_(m, "ADD", te, math_(m, "ADD", math_(m, "MULTIPLY", cr, .8), creux)); te = math_(m, "SUBTRACT", te, math_(m, "MULTIPLY", bo, .75)); te = math_(m, "SUBTRACT", te, math_(m, "MULTIPLY", ra, .9), clamp_=True)
    c = mixc(m, te, clair, sombre); c = mixc(m, math_(m, "MULTIPLY", remap(m, p, .66, .76), .55), c, (.075, .042, .020)); c = mixc(m, math_(m, "MULTIPLY", math_(m, "MULTIPLY", remap(m, b, .58, .74), te), vert), c, (.13, .20, .135)); wire(m, c, "Base Color")
    ro = math_(m, "ADD", remap(m, te, 0., 1., *r), math_(m, "MULTIPLY_ADD", b, .16, -.08)); ro = math_(m, "ADD", ro, math_(m, "MULTIPLY", do, .10)); wire(m, math_(m, "SUBTRACT", ro, math_(m, "MULTIPLY", bo, .08), clamp_=True), "Roughness"); wire(m, math_(m, "SUBTRACT", 1., math_(m, "MULTIPLY", math_(m, "MULTIPLY", remap(m, b, .60, .76), te), vert)), "Metallic")
    n = bump(m, ra, -.000012, .7); n = bump(m, a, .00005, .35, n); wire(m, bump(m, b, .000020, .5, n), "Normal"); return m


# ------------------------------------------------------------------ charnière (mm) : l'axe est le long de x, la lame fixe vient vers nous (-y), face fraisée vers le haut ; la lame mobile tourne autour de x
RB, EP_, JEU = 5.2, 2.4, .15; LCH, WCH = 96., 45.                       # rayon du charnon, épaisseur d'une lame, demi-jeu, longueur, largeur d'une lame
TAU0 = math.degrees(math.asin((RB - EP_ - JEU) / WCH))                 # posée à plat, elle repose sur le charnon et sur le bord de la lame : léger dévers


def _lame(nom, tenons, mats, W=WCH, L=LCH, n=5):
    """lame percée de trois trous fraisés. tenons : rangs des charnons de cette lame"""
    h = L / n; e = .13; xt, xe = 3.4, RB + .5; a = np.linspace(0, np.pi / 2, 7); r = 1.6
    P = [(W - r + r * math.cos(t - np.pi / 2), -L / 2 + r + r * math.sin(t - np.pi / 2)) for t in a] + [(W - r + r * math.cos(t), L / 2 - r + r * math.sin(t)) for t in a]
    for k in range(n - 1, -1, -1):
        z1, z0 = -L / 2 + (k + 1) * h, -L / 2 + k * h; d = -e if k in tenons else e; x = xt if k in tenons else xe; P += [(x, z1 + (d if k < n - 1 else 0)), (x, z0 - (d if k > 0 else 0))]
    P = np.array(P) * 1e-3; s = Solide(); y1, y0 = JEU * 1e-3, (JEU + EP_) * 1e-3; av, ar = [], []
    for x, z in ((30., -33.), (18.5, 0.), (30., 33.)):
        C = cercle(.0025, 40, x * 1e-3, z * 1e-3)[::-1]; R = s.paroi(C, [(.00228, y1, 72.), (.00212, y1 + .00006, 47.), (.00002, y1 + .00200, 45.), (0., y1 + .00203, 4.), (0., y0 - .00012, 0.), (.00012, y0, -50.)], [0, 1, 1, 1, 0], .5); av.append((decale(C, .00228), R[0])); ar.append((decale(C, .00012), R[-1]))
    s.bloc(P, y0, y1, .00038, 0, 3, False, av); s.plan([P] + [c for c, _ in ar], [s.anneau(P, y0)] + [i for _, i in ar], 1, 0); return s.objet(nom, mats)


def charniere(nom="charniere", mat=None):
    """→ {"vide" : à placer (axe à sa hauteur), "mobile" : rotation x = 180° - ouverture}. Fermée : la lame mobile est couchée sur la fixe"""
    mat = mat or laiton_vieux(); fond = laiton_vieux("laiton_fraise", patine=.8, creux=.25); e, mo = vide(nom), vide(nom + "_mobile"); mo.parent = e; h = LCH / 5
    A = _lame(nom + "_a", (0, 2, 4), [mat, fond]); B = _lame(nom + "_b", (1, 3), [mat, fond]); A.matrix_world = Matrix(((0, 0, 1, 0), (-1, 0, 0, 0), (0, -1, 0, 0), (0, 0, 0, 1))); B.matrix_world = Matrix(((0, 0, -1, 0), (1, 0, 0, 0), (0, -1, 0, 0), (0, 0, 0, 1))); A.parent, B.parent = e, mo
    X = Matrix.Rotation(math.pi / 2, 4, "Y")                            # z du tour → x de la charnière
    for k in range(5):
        z0, z1 = -LCH / 2 + k * h + .10, -LCH / 2 + (k + 1) * h - .10; o = tour(nom + "_charnon%d" % k, [(2.75, z0), (RB, z0, .55), (RB, z1, .55), (2.75, z1)], mat, 96); o.matrix_world = X; o.parent = e if k % 2 == 0 else mo
    a = LCH / 2; o = tour(nom + "_axe", [(0, -a - 2.3), (2.2, -a - 1.9, 1.2), (3.7, -a - .75, .7), (3.7, -a + .02, .25), (2.7, -a + .02), (2.7, a - .02), (3.7, a - .02, .25), (3.7, a + .75, .7), (2.2, a + 1.9, 1.2), (0, a + 2.3)], laiton_vieux("laiton_axe", patine=.35, r=(.10, .26), taille=.05), 72); o.matrix_world = X; o.parent = e; return {"vide": e, "mobile": mo}


def pose_charniere(C, O, x=0., y=0., lacet=0., ouvert=0., leve=0., saut=0.):
    """pose la charnière sur le bois, à (x, y) de l'ancre (mètres). lacet : tour autour de la verticale (degrés) ; ouvert : ouverture (degrés, 0 = fermée) ; leve : charnon soulevé (degrés) ; saut : hauteur en plus (m)"""
    t = math.radians(TAU0 + leve); z = (WCH * math.sin(t) + (EP_ + JEU) * math.cos(t)) * 1e-3; C["vide"].location = Vector(O) + Vector((x, y, z + saut)); C["vide"].rotation_euler = (Matrix.Rotation(math.radians(lacet), 3, "Z") @ Matrix.Rotation(t, 3, "X")).to_euler(); C["mobile"].rotation_euler = (math.radians(180 - ouvert), 0, 0)


def vis_bois(nom="vis", L=27., d=4.3, tete=8.6, mat=None):
    """vis à bois de laiton, tête fraisée fendue ; axe z, tête en haut (z = 0), pointe en z = -L (mm)"""
    if nom in bpy.data.meshes: return bpy.data.meshes[nom]
    n, pas, zf = 56, 1.75, 11.5; a = np.arange(n) * TAU / n; Z = np.r_[0, .25, np.linspace(.5, 3.3, 5), 4., np.linspace(5, zf, 6), np.arange(zf + .12, L - .4, .14), L]; V = []
    for z in Z:
        if z <= 0: r = np.full(n, tete / 2 - .30)
        elif z < .3: r = np.full(n, tete / 2)
        elif z < 4.: r = np.full(n, d / 2 + (tete / 2 - d / 2) * max(0., 1 - (z - .25) / 3.1) ** 1.06)
        elif z <= zf: r = np.full(n, d / 2)
        else:
            k = min(1., (L - z) / 6.5) ** .75; w = np.abs(((z / pas - a / TAU) % 1.) * 2 - 1); c = (d / 2 * .70) * k; r = c + (d / 2 * 1.04 * min(1, k * 1.15) - c) * np.clip((w - .52) / .40, 0, 1) * min(1., (z - zf) / 1.2) + (d / 2 - c) * max(0., 1 - (z - zf) / .8)
        V.append(np.stack([r * np.cos(a), r * np.sin(a), np.full(n, -z)], 1))
    V = np.concatenate([[[0, 0, 0]] * n] + V); V = V.reshape(-1, 3); F = grille(len(Z) + 1, n)[:, ::-1]; o = npmesh(nom, V * 1e-3, F, mat or laiton_vieux("laiton_vis", patine=.45, r=(.16, .36), taille=.05))
    b = box("fente", (.012, .00105, .0028), (0, 0, 0)); md = o.modifiers.new("fente", "BOOLEAN"); md.object, md.operation, md.solver = b, "DIFFERENCE", "EXACT"; dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); mt = o.data.materials[0]; bpy.data.objects.remove(o); bpy.data.objects.remove(b); old = bpy.data.meshes.get(nom)
    if old and old != me: bpy.data.meshes.remove(old)
    me.name = nom
    if not me.materials: me.materials.append(mt)
    q = bpy.data.objects.new("q", me); vif(q, 34); bpy.data.objects.remove(q); return me


def pose_vis(O, x, y, cap, tour_=0., nom="vis", L=27., tete=8.6):
    """vis couchée : elle repose sur le bord de sa tête et sur son filet ; cap : direction de la pointe (degrés)"""
    o = link(bpy.data.objects.new(nom + "_o", vis_bois(nom, L, tete=tete))); t = math.atan2(tete / 2 - 1.5, L - 3.); c = math.radians(cap); o.rotation_euler = (Matrix.Rotation(c, 3, "Z") @ Matrix.Rotation(-math.pi / 2 + t, 3, "Y") @ Matrix.Rotation(math.radians(tour_), 3, "Z")).to_euler(); o.location = Vector(O) + Vector((x, y, tete / 2 * math.cos(t) * 1e-3)); return o


# ------------------------------------------------------------------ sciure, copeaux
def _miettes(mat, n=7, graine=5):
    """grains de sciure : éclats irréguliers de 1 mm environ"""
    g = np.random.default_rng(graine); O = []
    for k in range(n):
        l, w, h = g.uniform(.5, 1.5), g.uniform(.22, .55), g.uniform(.10, .30); V = np.array([(x * l * g.uniform(.6, 1.1), y * w * g.uniform(.5, 1.1), z * h * g.uniform(.5, 1.2)) for x in (-.5, .5) for y in (-.5, .5) for z in (-.5, .5)]) * 1e-3
        o = mesh("miette%d" % k, V, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], mat)
        for q in ("bord", "bout", "al"): attribut(o, q, np.full(8, g.random()))
        o.data.uv_layers.new(name="uv").data.foreach_set("uv", g.uniform(0, 1, 48).astype(np.float32)); O.append(o)
    return O


def mat_sciure(nom="sciure_f04"):
    if nom in bpy.data.materials: return bpy.data.materials[nom]
    m = material(nom, (.66, .43, .27), .85, 0., Specular_IOR_Level=.2); r = N_(m, "ShaderNodeObjectInfo").outputs["Random"]; c = mixc(m, r, (.76, .53, .34), (.50, .27, .145)); wire(m, c, "Base Color"); out = next(q for q in m.node_tree.nodes if q.type == "OUTPUT_MATERIAL"); t = N_(m, "ShaderNodeBsdfTranslucent", {0: c}).outputs[0]; m.node_tree.links.new(N_(m, "ShaderNodeMixShader", {0: .35, 1: principled(m).outputs[0], 2: t}).outputs[0], out.inputs["Surface"]); return m


def sciure(O, n=5000, joints=(), tas=(), etendue=(.55, .60), centre=(0., .12), vides=(), graine=4, nom="sciure", taille=(.35, .55)):
    """sème la sciure sur le bois. joints : [(x, demi-largeur)…] lignes qui la retiennent ; tas : [(x, y, rayon, nombre)…] ; vides : [(x, y, rayon)…] endroits propres"""
    g = np.random.default_rng(graine); O = Vector(O); P = []
    a = g.normal(0, 1, (n, 2)) * np.array(etendue) * .5 + np.array(centre); k = np.sin(a[:, 0] * 31 + 2 * np.sin(a[:, 1] * 17)) * np.sin(a[:, 1] * 23 + 1.3); P.append(a[g.random(n) < np.clip(.30 + .8 * k, .05, 1)])
    for x, w in joints: m = n // 5; P.append(np.stack([x + g.normal(0, w, m), g.uniform(-.30, .80, m)], 1))
    for x, y, r, m in tas: q = g.normal(0, r, (m, 2)) * [1.25, .8]; P.append(q + [x, y])
    P = np.concatenate(P)
    for x, y, r in vides: P = P[np.hypot(P[:, 0] - x, P[:, 1] - y) > r]
    m = len(P); z = np.abs(g.normal(0, .00022, m)) + .00012; e = np.clip(np.exp(g.normal(math.log(taille[0]), taille[1], m)), .10, 1.7); R = np.stack([g.uniform(-.5, .5, m), g.uniform(-.5, .5, m), g.uniform(0, TAU, m)], 1); return scatter(nom, _miettes(mat_sciure()), np.c_[P[:, 0] + O.x, P[:, 1] + O.y, z + O.z], R, e)


def un_copeau(O, x, y, rz=0., graine=1, ech=1., rx=0., z=0., **k):
    """un copeau posé à (x, y) de l'ancre"""
    m = bpy.data.materials.get("copeau_f04") or mat_copeau("copeau_f04"); o = copeau("copeau%d" % graine, graine, m, **k); v = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", v); v = v.reshape(-1, 3); c = np.array([0, (v[:, 1].min() + v[:, 1].max()) / 2, 0]); M = np.array(Matrix.Rotation(rz, 3, "Z") @ Matrix.Rotation(rx, 3, "X")) * ech; w = (v - c) @ M.T; o.rotation_euler = (rx, 0, rz); o.scale = (ech,) * 3; q = M @ c; o.location = Vector(O) + Vector((x - q[0], y - q[1], z - w[:, 2].min() - .0002)); return o


def mat_ruban(nom="ruban_f04", clair=(.78, .53, .30), sombre=(.54, .33, .165)):
    """copeau long d'okoumé : fil du bois dans la longueur, pores en tirets, un peu de lumière au travers"""
    m = material(nom, clair, .55, 0., Specular_IOR_Level=.30); uv = uvco(m); f1 = noise(m, etire(m, uv, (9, 620, 1)), 1., 4, .6); f2 = noise(m, etire(m, uv, (55, 1900, 1)), 1., 2, .5); c = mixc(m, remap(m, f1, .34, .66), clair, sombre); c = mixc(m, math_(m, "MULTIPLY", remap(m, f2, .60, .74), .55), c, (.24, .12, .055)); wire(m, c, "Base Color"); wire(m, bump(m, f1, .00022, .6), "Normal")
    nt = m.node_tree; out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL"); tr = N_(m, "ShaderNodeBsdfTranslucent", {0: mixc(m, 1., c, (1., .80, .55), "MULTIPLY")}); mx = N_(m, "ShaderNodeMixShader", {0: .38, 1: principled(m).outputs[0], 2: tr.outputs[0]}); nt.links.new(mx.outputs[0], out.inputs[0]); return m


def ruban(nom, graine=1, queue=.095, tours=1.25, r0=.027, r1=.016, larg=.028, pas=.011, vrille=.16):
    """copeau de rabot : un long ruban souple, posé à plat puis enroulé d'une boucle ou d'une boucle et demie ; il part de l'origine vers +x et repose sur z = 0"""
    g = np.random.default_rng(graine); Lb = TAU * (r0 + r1) / 2 * tours; n, k = 300, 13; s = np.linspace(0, queue + Lb, n); u = np.clip((s - queue * .45) / (queue * .55), 0, 1); u = u * u * (3 - 2 * u); w = np.clip((s - queue) / Lb, 0, 1); cb = u / (r0 + (r1 - r0) * w) + (1 - u) * (1.6 * np.sin(s * 38 + g.uniform(0, 6)) + .8 * np.sin(s * 91 + g.uniform(0, 6)))
    ds = s[1] - s[0]; th = np.r_[0, np.cumsum((cb[1:] + cb[:-1]) / 2 * ds)]; X = np.r_[0, np.cumsum(np.cos((th[1:] + th[:-1]) / 2) * ds)]; Z = np.r_[0, np.cumsum(np.sin((th[1:] + th[:-1]) / 2) * ds)]; Y = pas * np.clip(th, 0, None) / TAU * (1 + .25 * np.sin(th * .8 + g.uniform(0, 6))) + .004 * np.sin(s * 14 + g.uniform(0, 6))
    N = np.stack([-np.sin(th), 0 * th, np.cos(th)], 1); T = np.stack([np.cos(th), 0 * th, np.sin(th)], 1); a = vrille * np.sin(s * 11 + g.uniform(0, 6)) * np.clip(s / .03, 0, 1); W = np.cos(a)[:, None] * np.array([[0, 1., 0]]) + np.sin(a)[:, None] * N; t = np.linspace(-1, 1, k); bo = lambda q: 1 + .035 * np.sin(s * 210 + q) + .03 * np.sin(s * 77 + 2 * q); lg = np.where(t[None] < 0, bo(g.uniform(0, 6))[:, None], bo(g.uniform(0, 6))[:, None]) * larg / 2
    de = .010 * np.interp(t, np.linspace(-1, 1, 7), g.random(7)); fi = .012 * np.interp(t, np.linspace(-1, 1, 7), g.random(7)); S = de[None] + (s / s[-1])[:, None] * (s[-1] - de - fi)[None]; I = lambda A: np.stack([np.interp(S[:, j], s, A[:, c]) for j in range(k) for c in range(3)], 1).reshape(n, k, 3)      # bouts déchirés de biais
    C = np.stack([X, Y, Z], 1); P = I(C) + I(W) * (t[None] * lg)[..., None] + I(N) * (.0011 * t[None] ** 2 + .0004 * np.sin(S * 60 + 3 * t[None]))[..., None]; P[..., 2] -= P[..., 2].min(); uv = np.stack([S, t[None] * lg + g.uniform(0, 3)], -1); i = np.arange(n - 1)[:, None] * k + np.arange(k - 1); F = np.stack([i, i + k, i + k + 1, i + 1], -1).reshape(-1, 4)
    return npmesh(nom, P.reshape(-1, 3), F, bpy.data.materials.get("ruban_f04") or mat_ruban(), uv=uv.reshape(-1, 2)), np.array([X[-60:].mean(), Y[-60:].mean()])


def un_ruban(O, x, y, cap=0., graine=1, ech=1., rx=0., **k):
    """un copeau long dont la boucle est à (x, y) de l'ancre ; cap (degrés) : direction, vue de dessus, dans laquelle file le ruban de sa queue vers sa boucle"""
    o, c = ruban("ruban%d" % graine, graine, **k); a = math.radians(cap); o.rotation_euler = (math.radians(rx), 0, a); o.scale = (ech,) * 3; o.location = Vector(O) + Vector((x - ech * (c[0] * math.cos(a) - c[1] * math.sin(a)), y - ech * (c[0] * math.sin(a) + c[1] * math.cos(a)), .0001)); return o


def lueur(nom, coul, force, l, h, doux=1.6):
    """panneau aux bords fondus, vu seulement dans les reflets (face vers -z et +z) → (objet, prise de force)"""
    m, out = nu(nom); q = N_(m, "ShaderNodeSeparateXYZ", {0: N_(m, "ShaderNodeTexCoord").outputs["Generated"]}).outputs; u, v = (math_(m, "ABSOLUTE", math_(m, "MULTIPLY_ADD", a, 2., -1.)) for a in (q[0], q[1])); r = math_(m, "SQRT", math_(m, "ADD", math_(m, "MULTIPLY", u, u), math_(m, "MULTIPLY", v, v))); k = math_(m, "POWER", remap(m, r, 1., 0.), doux)
    p = N_(m, "ShaderNodeValue"); p.outputs[0].default_value = force; e = N_(m, "ShaderNodeEmission", {0: coul, 1: math_(m, "MULTIPLY", k, p.outputs[0])}); m.node_tree.links.new(e.outputs[0], out); m.cycles.emission_sampling = "NONE"; return reflet_seul(mesh(nom, [(-l / 2, -h / 2, 0), (l / 2, -h / 2, 0), (l / 2, h / 2, 0), (-l / 2, h / 2, 0)], [(0, 1, 2, 3)], m)), p.outputs[0]


# ------------------------------------------------------------------ monde 1 : l'établi, la nuit
def outil(aid, O, x, y, rz=0., rx=0., ry=0., z=0., ech=1., noms=None):
    """modèle de la bibliothèque posé à (x, y) de l'ancre ; angles en degrés"""
    return _A._ajoute(aid, Vector(O) + Vector((x, y, z)), math.radians(rz), math.radians(rx), math.radians(ry), ech, noms)


def reteinte(e, teinte=.5, sat=1., val=1.):
    """change la couleur d'un modèle de la bibliothèque déjà posé (teinte : .5 = inchangée)"""
    for o in (e.instance_collection.objects if e.instance_collection else [e]):
        for q in o.material_slots:
            if q.material and principled(q.material).inputs["Base Color"].links and "reteinte" not in q.material:
                m = q.material; m["reteinte"] = 1; c = principled(m).inputs["Base Color"].links[0].from_socket; h = m.node_tree.nodes.new("ShaderNodeHueSaturation"); h.inputs["Hue"].default_value, h.inputs["Saturation"].default_value, h.inputs["Value"].default_value = teinte, sat, val; m.node_tree.links.new(c, h.inputs["Color"]); wire(m, h.outputs[0], "Base Color")


def etabli_nuit(O=OE, joints=(-.205, -.062, .094, .238), y0=-.45, y1=1.15, sciure_n=5000, tas=(), vides=(), lampe=(.66, .60, .58, 92.), vise=(-.10, .0, 0.), cone=52., murs_=22., fen=5., plafond=.5, fond=14., taille=(.62, .50), planches_=True, loin=1.):
    """l'atelier la nuit autour de l'ancre. joints : abscisses des joints entre planches ; lampe : baladeuse à abat-jour (x, y, z de l'ancre, W), tournée vers vise, cône en degrés ; murs_ : l'ampoule de l'atelier, au loin (W) ; fen : fenêtre bleue (W) ; plafond : dessous du toit éclairé par l'ampoule, vu seulement dans les reflets ;
    fond : ampoule lointaine, floue ; loin : ce que cette ampoule éclaire vraiment (1 : presque rien, 5 : elle rase le bois et passe sous les objets). → dict d'atelier() + "plateau", "sciure", "lampe" """
    O = Vector(O); R = atelier(avec_etabli=False, outils=False, copeaux=0, planches=False, toit=False, ampoule=False)
    m = bois_etabli(); b = Bois(17); g = np.random.default_rng(8); X = [-.40] + list(joints) + [.40]
    for a, c in zip(X, X[1:]): b.piece((c - a - .0016, y1 - y0 + g.uniform(-.02, .02), .065), (O.x + (a + c) / 2, O.y + (y0 + y1) / 2, O.z - .0325 - (0. if a < .05 < c else g.uniform(.0001, .0006))), 1, .0021, 3)
    R["plateau"] = b.objet("plateau", m); d = Bois(18); d.piece((.80, y1 - y0 - .04, .02), (O.x, O.y + (y0 + y1) / 2, O.z - .068), 1, .001); d.objet("dessous", bois_("dessous", "smoked_walnut_veneer", .8, (.05, .03, .02), (.6, .4)))
    if sciure_n: R["sciure"] = sciure(O, sciure_n, [(x, .0011) for x in joints], tas, vides=vides, taille=taille)
    l = bpy.data.lights.new("lampe", "SPOT"); l.energy, l.color, l.shadow_soft_size, l.spot_size, l.spot_blend = lampe[3], (1., .66, .35), .020, math.radians(cone), 1.; R["lampe"] = link(bpy.data.objects.new("lampe", l)); R["lampe"].location = O + Vector(lampe[:3]); R["lampe"].rotation_euler = (Vector(vise) - Vector(lampe[:3])).to_track_quat("-Z", "Y").to_euler()
    l = bpy.data.lights.new("ampoule", "POINT"); l.energy, l.color, l.shadow_soft_size = murs_, (1., .64, .34), .03; R["ampoule"] = link(bpy.data.objects.new("ampoule", l)); R["ampoule"].location = _A.AMP; R["fenetre"].data.energy = fen; R["fenetre"].visible_glossy = False; bpy.data.objects["cadre"].hide_render = True
    y0_, y1_, z0_, z1_ = R["fenetre_yz"]; q = link(quads("mur_fenetre", [[(_A.GAU + .001, y0_ - .02, z0_ - .02), (_A.GAU + .001, y1_ + .02, z0_ - .02), (_A.GAU + .001, y1_ + .02, z1_ + .02), (_A.GAU + .001, y0_ - .02, z1_ + .02)]], bpy.data.materials["enduit"])); q.visible_diffuse = q.visible_glossy = q.visible_transmission = q.visible_shadow = False   # à l'image, l'ouverture est bouchée par le mur ; sa lumière froide passe quand même
    if plafond: q, R["plafond"] = lueur("reflet_plafond", (1., .60, .30), plafond, 1.5, 1.0); q.location = O + Vector((.25, -.62, .95)); q.rotation_euler = (math.radians(20), 0, 0); q, R["fond_reflet"] = lueur("reflet_fond", (1., .56, .24), plafond * 1.5, 1.3, .42); q.location = O + Vector((.12, 1.3, .50)); q.rotation_euler = (math.radians(75), 0, 0)
    if fond: mt, R["fond"] = emission("ampoule_loin", (1., .58, .26), fond, False); q = tour("ampoule_loin", [(0, -45), (30, -30, 20), (30, 20, 20), (0, 45)], mt, 32); q.location = O + Vector((1.02, 1.95, .30)); R["ampoule_loin"] = q; k = bpy.data.lights.new("lueur_loin", "POINT"); k.energy, k.color, k.shadow_soft_size = 9., (1., .60, .28), .05; k.energy = fond * .22 * loin; link(bpy.data.objects.new("lueur_loin", k)).location = O + Vector((1.05, 1.88, .35))
    if planches_:                                                       # planches appuyées au mur du fond, floues
        b = Bois(61); g = np.random.default_rng(6); x = -.62
        while x < .95:
            w = g.uniform(.13, .25); a = math.radians(g.uniform(3, 7)); r = math.radians(g.uniform(-1.6, 1.6)); h = g.uniform(1.75, 2.3); M = np.array([[math.cos(r), 0, math.sin(r)], [0, 1, 0], [-math.sin(r), 0, math.cos(r)]]) @ np.array([[1, 0, 0], [0, math.cos(a), math.sin(a)], [0, -math.sin(a), math.cos(a)]]); b.piece((w, .027, h), (O.x + x + w / 2, _A.FOND - .05 - math.sin(a) * h / 2, math.cos(a) * h / 2), 2, .002, 2, M); x += w + g.uniform(.0, .16)
        b.objet("planches_fond", okoume("okoume_fond", True))
    return R


def rasant(O, loc, vers, W=36., cone=28., coul=(1., .60, .28), nom="rasant", r=.012):
    """petite lampe basse, hors champ, dans la direction de l'ampoule lointaine : elle rase le bois et passe sous les objets → objet"""
    l = bpy.data.lights.new(nom, "SPOT"); l.energy, l.color, l.shadow_soft_size, l.spot_size, l.spot_blend = W, coul, r, math.radians(cone), 1.; o = link(bpy.data.objects.new(nom, l)); o.location = Vector(O) + Vector(loc); o.rotation_euler = (Vector(vers) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); return o


# ------------------------------------------------------------------ crayon de menuisier (mm) : axe z, pointe en z = 0, large le long de x
def crayon(nom="crayon", L=172., l=14.2, e=7.4, taille_=34., graine=3, mine=(4.6, 2.0), couleur=(.50, .020, .014), trace=(.40, .020, .014)):
    """crayon plat, laqué rouge, taillé au couteau : une quinzaine de coups de lame, la mine plate au bout ; trace : couleur de la mine (rouge, comme les crayons de marquage)"""
    g = np.random.default_rng(graine); c = 2.3; S = np.array([(l / 2, -e / 2 + c), (l / 2, e / 2 - c), (l / 2 - c, e / 2), (-l / 2 + c, e / 2), (-l / 2, e / 2 - c), (-l / 2, -e / 2 + c), (-l / 2 + c, -e / 2), (l / 2 - c, -e / 2)]); n = len(S); V = np.concatenate([np.c_[S, np.full(n, z)] for z in (0., L)]) * 1e-3
    me = bpy.data.meshes.new(nom); me.from_pydata(V.tolist(), [], [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)]); lq = material(nom + "_laque", couleur, .30, 0., Coat_Weight=.5, Coat_Roughness=.12); co = objco(lq); u = noise(lq, co, 90, 5, .62); w = noise(lq, etire(lq, co, (300, 300, 30)), 1., 4, .6); c1 = mixc(lq, remap(lq, u, .35, .7), couleur, tuple(.62 * a for a in couleur)); c1 = mixc(lq, remap(lq, w, .70, .76), c1, (.55, .36, .22)); wire(lq, c1, "Base Color"); wire(lq, remap(lq, u, .3, .7, .22, .44), "Roughness"); wire(lq, bump(lq, w, .00005, .5), "Normal")
    bo = material(nom + "_bois", (.62, .40, .235), .62, 0., Specular_IOR_Level=.3); co = objco(bo); q = N_(bo, "ShaderNodeSeparateXYZ", {0: co}).outputs; fi = noise(bo, etire(bo, co, (900, 900, 26)), 1., 5, .6); c2 = mixc(bo, fi, (.80, .56, .35), (.50, .28, .15))
    ax, ay = math_(bo, "ABSOLUTE", q[0]), math_(bo, "ABSOLUTE", q[1]); mi = math_(bo, "MULTIPLY", math_(bo, "LESS_THAN", ax, mine[0] * .5e-3), math_(bo, "LESS_THAN", ay, mine[1] * .5e-3)); c2 = mixc(bo, mi, c2, trace); wire(bo, c2, "Base Color"); wire(bo, math_(bo, "SUBTRACT", .66, math_(bo, "MULTIPLY", mi, .30)), "Roughness"); wire(bo, math_(bo, "MULTIPLY", mi, .0), "Metallic"); wire(bo, bump(bo, noise(bo, etire(bo, co, (1500, 1500, 90)), 1., 3), .00006, .6), "Normal")
    me.materials.append(lq); me.materials.append(bo); bm = bmesh.new(); bm.from_mesh(me); fl = taille_
    # plans de coupe : chacun passe près du bout de la mine et s'ouvre vers l'arrière ; larges sur les plats, plus raides sur les chants
    A = [(90 + d, .0) for d in (-16, 3, 19)] + [(270 + d, 0) for d in (-20, -2, 15)] + [(d, 1) for d in (-24, 2, 26)] + [(180 + d, 1) for d in (-22, 4, 20)] + [(48, 2), (133, 2), (228, 2), (314, 2)]
    for ang, ty in A:
        t = math.radians(ang + g.uniform(-3, 3)); d = np.array([math.cos(t), math.sin(t)]); R_ = abs(d[0]) * l / 2 + abs(d[1]) * e / 2; r0 = abs(d[0]) * mine[0] * .5 * .72 + abs(d[1]) * mine[1] * .5 * .55; p = (R_ - r0) / (fl * g.uniform(.80, 1.12) * (1. if ty == 0 else .92)); no = Vector((d[0], d[1], -p)).normalized(); ce = Vector((d[0] * r0, d[1] * r0, 0)) * 1e-3
        G = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=ce, plane_no=no, clear_outer=True); E = [x for x in G["geom_cut"] if isinstance(x, bmesh.types.BMEdge)]
        if len(E) > 2:
            for f in bmesh.ops.contextual_create(bm, geom=E)["faces"]: f.material_index = 1
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-6); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(me); bm.free(); o = link(bpy.data.objects.new(nom, me)); md = o.modifiers.new("b", "BEVEL"); md.width, md.segments, md.limit_method, md.angle_limit = .00022, 2, "ANGLE", math.radians(12); md.harden_normals = True; me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); return o


# ------------------------------------------------------------------ cale en biseau (mm) : longue le long de x, bout épais à gauche
def coin(nom, L=92., l=34., h0=11., h1=1.2, mat=None, graine=1, r=.5):
    """cale de bois : dessous plat, dessus en pente de h0 (à x = 0) à h1 (à x = L) ; origine au milieu du bord gauche, sur le bois"""
    g = np.random.default_rng(graine); b = Bois(graine + 40); o = None; n = 26; V = []
    # coque : sections rectangulaires arrondies le long de x
    xs = np.r_[0., .25, .6, 1.2, np.linspace(2.4, L - 2.4, n), L - 1.2, L - .5, L - .15, L]; P, N, U = [], [], []
    for x in xs:
        h = h0 + (h1 - h0) * x / L; k = min(x, L - x); rr = min(r, h * .45); s = rr - math.sqrt(max(0., rr * rr - max(0., rr - k) ** 2)) if k < rr else 0.; S = rect(l - 2 * s, max(.12, h - 2 * s), max(.05, rr - s * .6), 5); P.append(np.c_[np.full(len(S), x), S[:, 0], S[:, 1] + h / 2])
    P = np.array(P); m, q = P.shape[:2]; F = grille(m, q); W = P.reshape(-1, 3) * 1e-3; bouts = [tuple(range(q))[::-1], tuple(range((m - 1) * q, m * q))]; me = bpy.data.meshes.new(nom); me.from_pydata(W.tolist(), [], [tuple(f) for f in F] + bouts); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); bm.to_mesh(me); bm.free(); me.materials.append(mat); o = link(bpy.data.objects.new(nom, me))
    d = g.uniform(0, 7, 2); lay = me.uv_layers.new(name="uv"); idx = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", idx); per = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[m // 2], axis=0), axis=1))] * 1e-3; uv = np.c_[W[:, 0] + d[0], np.tile(per, m) + d[1]]; lay.data.foreach_set("uv", uv[idx].astype(np.float32).ravel()); ke = np.minimum(W[:, 0], L * 1e-3 - W[:, 0]) * 1e3
    a = np.concatenate([np.linspace(0, np.pi / 2, 6) + t for t in (0, np.pi / 2, np.pi, 1.5 * np.pi)]); bd = np.tile(np.abs(np.sin(2 * a)) ** .5, m); attribut(o, "bord", np.clip(bd + (ke < .8), 0, 1)); attribut(o, "bout", (ke < .02).astype(float)); attribut(o, "al", np.full(len(W), g.random())); return vif(o, 40)


# ------------------------------------------------------------------ fiche électrique (mm) : axe z, broches vers +z, face avant en z = 0
def plastique_use(nom, coul=(.030, .029, .028), r=(.34, .62), poussiere=.35, taille=.10):
    """bakélite ou caoutchouc noir d'atelier : arêtes frottées, éraflures claires, poussière de bois dans les creux"""
    m = material(nom, coul, .45, 0., Specular_IOR_Level=.45); co = objco(m); q = etire(m, co, (1 / taille,) * 3); ra = image(m, AC + "/Scratches005/Scratches005_2K-JPG_Opacity.jpg", q, projection="BOX", projection_blend=.2); im = image(m, AC + "/SurfaceImperfections003/SurfaceImperfections003_2K-JPG_Opacity.jpg", etire(m, co, (1 / .07,) * 3, (.4, .9, .2)), projection="BOX", projection_blend=.2)
    a = noise(m, co, 70, 5, .62); b = noise(m, co, 620, 3, .6); bo, cr = attr(m, "bord"), attr(m, "creux"); no = N_(m, "ShaderNodeSeparateXYZ", {0: N_(m, "ShaderNodeNewGeometry").outputs["Normal"]}).outputs[2]
    c = mixc(m, math_(m, "MULTIPLY", bo, remap(m, a, .35, .6, .15, .8)), coul, tuple(min(1, 3.6 * x + .02) for x in coul)); c = mixc(m, math_(m, "MULTIPLY", ra, .75), c, (.20, .18, .16)); du = math_(m, "ADD", math_(m, "MULTIPLY", remap(m, no, .25, .95), remap(m, b, .42, .66)), math_(m, "MULTIPLY", cr, .9), clamp_=True); du = math_(m, "MULTIPLY", math_(m, "MULTIPLY", du, remap(m, a, .34, .62)), poussiere); c = mixc(m, du, c, (.42, .29, .19)); wire(m, c, "Base Color")
    ro = math_(m, "ADD", remap(m, a, .3, .7, *r), math_(m, "MULTIPLY_ADD", im, .35, math_(m, "MULTIPLY", du, .5)), clamp_=True); wire(m, math_(m, "SUBTRACT", ro, math_(m, "MULTIPLY", bo, .12), clamp_=True), "Roughness"); n = bump(m, b, .000030, .5); n = bump(m, ra, -.000025, .7, n); wire(m, bump(m, a, .00010, .35, n), "Normal"); return m


def nickel(nom="nickel"):
    """broches nickelées, rayées par des années de prises ; le laiton revient par endroits"""
    m = material(nom, (.78, .74, .67), .22, 1.); co = objco(m); ra = noise(m, etire(m, co, (2600, 2600, 60)), 1., 3, .6); a = noise(m, co, 130, 5, .62); c = mixc(m, remap(m, a, .56, .70), (.80, .76, .70), (.72, .50, .22)); c = mixc(m, math_(m, "MULTIPLY", remap(m, noise(m, co, 480, 3), .62, .74), .5), c, (.10, .075, .05)); wire(m, c, "Base Color"); wire(m, math_(m, "ADD", remap(m, a, .3, .7, .12, .30), math_(m, "MULTIPLY_ADD", ra, .16, -.08), clamp_=True), "Roughness"); wire(m, bump(m, ra, .0000040, .7), "Normal"); return m


def fiche(nom="fiche"):
    """fiche mâle ronde, deux broches, colerette cannelée, serre-câble annelé → vide (axe z vers les broches, face avant en z = 0, rayon 19 mm)"""
    e = vide(nom); m = plastique_use(nom + "_corps"); P = [(0, -64), (4.5, -64, .7)]
    for k in range(7): z = -62.6 + k * 3.1; r = 5.1 + k * .34; P += [(r, z, .55), (r, z + 1.55, .55), (r - 1.05, z + 1.75, .35), (r - 1.05, z + 2.9, .35)]
    P += [(7.8, -40.4, .8), (8.6, -38.5, 1.), (15.6, -34.6, 5.), (18.0, -29.6, 2.4), (18.0, -26.6, .3), (0, -26.6)]; tour(nom + "_arriere", P, m, 120, parent=e); tour(nom + "_prise", [(0, -26.4), (19., -26.4, .7), (19., -8.4, .7), (0, -8.4)], m, parent=e, cannelures=(44, .85, 17.2)); tour(nom + "_avant", [(0, -8.3), (18.2, -8.3, .4), (19., -7.4, .7), (19., -1.4, .9), (18., -.2, .7), (16.6, -.2, .4), (16.2, -.9, .4), (0, -.9)], m, 144, parent=e)
    nk = nickel()
    for sg in (-1, 1): tour(nom + "_embase", [(0, -1.2), (3.9, -1.2), (3.9, -.35, .3), (2.6, -.35)], m, 48, parent=e, centre=(sg * 9.5, 0)); tour(nom + "_broche", [(0, -2), (2.4, -2), (2.4, 16.8, 1.), (1.35, 18.7, .8), (0, 19.)], nk, 64, parent=e, centre=(sg * 9.5, 0))
    la = laiton_vieux("laiton_terre", patine=.5, taille=.04); noir = material("noir_trou", (.004, .004, .004), .9); tour(nom + "_terre", [(2.5, -1.4), (3.3, -1.4), (3.3, -.55, .25), (2.5, -.55, .2), (2.5, -6)], la, 48, parent=e, centre=(0, 10.2)); tour(nom + "_trou", [(2.6, -5), (0, -5)], noir, 32, parent=e, centre=(0, 10.2))
    v = Solide(); y = 0.; f = grave_vis(v, 3.1); o = v.objet(nom + "_vis", [la, la, la, noir]); o.matrix_world = Matrix(((1, 0, 0, 0), (0, 0, 1, -.0030), (0, -1, 0, -.0009), (0, 0, 0, 1))); o.parent = e; return e


def grave_vis(s, r):
    """petite vis fendue de rayon r (mm), face vers -y"""
    s.vis(0, 0, r * 1e-3, 0., 0, 3, .6, .0004); return s


def cable(nom, P, mat=None, r=3.7, n=26, graine=2):
    """câble rond (mm) le long de points lissés ; menues ondulations, gaine éraflée"""
    P = np.asarray(P, float); A = affine(P, 24); g = np.random.default_rng(graine); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(A, axis=0), axis=1))]; m = int(t[-1] / 1.6); q = np.linspace(0, t[-1], m); C = np.stack([np.interp(q, t, A[:, k]) for k in range(3)], 1); ker = np.ones(9) / 9
    for k in range(3): C[4:-4, k] = np.convolve(C[:, k], ker, "valid")
    ri = r * (1 + .012 * np.sin(q * .21 + 1) * np.sin(q * .063)); o = tige(nom, C, ri, mat or plastique_use("gaine", (.026, .025, .025), (.42, .66), .55, .06), n=n); w = np.zeros(len(o.data.vertices)); attribut(o, "bord", w); attribut(o, "creux", w); return o


# ------------------------------------------------------------------ caisse à outils de menuisier (bois, manche rond) : un de ses pieds est trop court
def caisse(nom="caisse", l=.34, p=.21, h=.048, pied=.030, court=.0165):
    """petit bac à outils fait à la main : origine sur le bois, sous le coin avant DROIT ; il s'étend vers la gauche (-x) et le fond (+y) ; quatre pieds carrés de 40 mm ; court : ce qui manque au pied avant droit (m) → vide"""
    e = vide(nom); m = bois_("caisse_bois", "okoume_veneer", .62, (.29, .155, .080), (.38, .45), .10, .8, 1., .90, .30, 2.4); b = Bois(71); ep = .014; z0 = pied
    b.piece((l, ep, h), (l / 2, ep / 2, z0 + h / 2), 0, .0018, 3); b.piece((l, ep, h), (l / 2, p - ep / 2, z0 + h / 2), 0, .0018, 3)
    for x in (ep / 2, l - ep / 2): b.piece((ep, p - 2 * ep - .001, h + .010), (x, p / 2, z0 + (h + .010) / 2), 1, .0018, 3)
    b.piece((l - 2 * ep, p - 2 * ep, .010), (l / 2, p / 2, z0 + .006), 0, .001)
    for x in (.024, l - .024):
        for y in (.026, p - .026): c = court if x > l / 2 and y < .1 else 0.; b.piece((.040, .040, pied - c), (x, y, z0 - (pied - c) / 2), 2, .0020, 3)
    o = b.objet(nom + "_bois", m); o.parent = e; o.location.x = -l; cl = laiton_vieux("clous", patine=.9, taille=.02)
    for x, z in ((-.0075, .011), (-.0065, .037)): q = tour(nom + "_clou", [(0, 0), (2.4, 0), (2.2, .5, .3), (0, .8)], cl, 20, parent=e); q.location = (x, .0002, z0 + z); q.rotation_euler = (math.pi / 2, 0, 0)
    return e


def outils_du_bac(e):
    """ce qui dépasse du bac : tournevis posé en travers du bord, scie à métaux → rattachés au bac"""
    L = [_A._ajoute("screwdrivers_02", Vector((-.100, .085, .092)), math.radians(-78), math.radians(12), 0., 1., ["screwdrivers_02_a"]), _A._ajoute("rusted_hacksaw", Vector((-.150, .165, .094)), math.radians(176), 0., math.radians(3))]
    for o in L: o.parent = e
    return L


# ------------------------------------------------------------------ poses jumelles : la même fiche, le même câble, la même caméra dans les deux mondes
CAM_FICHE = ((.022, -.196, .058), (.022, .0, .030))                      # caméra du raccord (coordonnées de l'ancre) : place, point visé ; objectif 30
FX, FY, FCAP = -.030, -.014, 226.                                        # face avant de la fiche, direction des broches (degrés)
def pose_fiche(F, O, x=FX, y=FY, cap=FCAP, roulis=22., z=.0190):
    """fiche couchée : broches vers cap ; roulis : tour autour de son axe (0 : la terre en haut)"""
    c = math.radians(cap); d = Vector((math.cos(c), math.sin(c), 0)); a = Vector((-math.sin(c), math.cos(c), 0)); h = d.cross(a); M = Matrix((a, h, d)).transposed(); F.rotation_euler = (M @ Matrix.Rotation(math.radians(roulis), 3, "Z")).to_euler(); F.location = Vector(O) + Vector((x, y, z))


def cable_fiche(O, nom="cable", x=FX, y=FY, cap=FCAP):
    """câble de la fiche : il descend sur le bois puis part vers la droite et sort du cadre"""
    c = math.radians(cap); d = np.array([math.cos(c), math.sin(c)]); p = np.array([x, y]) * 1e3; L = [(-56, 19.), (-66, 18.8), (-82, 15.5), (-104, 8.6), (-128, 4.3)]; P = [(*(p + d * a), z) for a, z in L]; q = P[-1]; P += [(q[0] + 30, q[1] + 20, 3.8), (q[0] + 66, q[1] + 24, 3.7), (q[0] + 104, q[1] + 4, 3.7), (q[0] + 142, q[1] - 26, 3.7), (q[0] + 184, q[1] - 40, 3.7), (q[0] + 240, q[1] - 34, 3.7), (q[0] + 320, q[1] - 10, 3.7)]
    o = cable(nom, P); o.location = Vector(O); return o


def pose_meche(o, O, x, y, cap, r):
    """mèche couchée (r : rayon en mm)"""
    o.rotation_euler = (Matrix.Rotation(math.radians(cap), 3, "Z") @ Matrix.Rotation(math.pi / 2, 3, "Y")).to_euler(); o.location = Vector(O) + Vector((x, y, r * 1e-3)); return o


# ------------------------------------------------------------------ les deux cales (mm) : la première, trop mince ; la seconde, à peine plus haute, glisse tête-bêche sur sa pente
CAM_CALE = ((.026, -.300, .031), (.022, .0, .027))                       # caméra du raccord ; objectif 30
LC, LL = 92., 36.; H1, B1, B2 = 11., 1.2, 5.5; PENTE = (H1 - B1) / LC; XC, YC = -.058, -.012; HTOT = H1 + B2      # longueur, largeur ; bout épais et bout mince de la première ; bout mince de la seconde ; bord gauche de la première ; hauteur des deux ensemble
def bois_cale(nom, teinte, veine=1.5): return bois_(nom, "okoume_veneer", .34, teinte, (.34, .42), .0, .35, 1., .18, .10, veine)
def cale_un(O): o = coin("cale_un", LC, LL, H1, B1, bois_cale("cale_claire", (.62, .40, .245)), 1); o.location = Vector(O) + Vector((XC, YC, 0)); return o
def cale_deux(O):
    """seconde cale : origine à son arête basse de gauche (bout mince) ; à placer par pose_cale_deux"""
    e = vide("cale_deux"); o = coin("cale_deux_bois", LC, LL - 2., B2 + PENTE * LC, B2, bois_cale("cale_rose", (.50, .275, .165)), 2); a = math.atan(PENTE)
    # la pièce est construite dessus en pente ; on la retourne : sa pente en dessous, son plat en dessus, bout mince à gauche
    o.rotation_euler = (math.pi, 0, math.pi); o.location = (LC * 1e-3, 0, B2 * 1e-3); o.parent = e; return e


def pose_cale_deux(e, O, d, dy=0., lacet=0.):
    """d : distance (mm) qui reste à parcourir vers la gauche jusqu'à sa place (0 : les deux cales font un bloc de hauteur HTOT)"""
    t = math.atan(PENTE); xs = B1 / PENTE                               # au-delà de xs, elle traîne encore sur le bois par son bout épais
    if d <= xs: z, r = H1 - PENTE * d, 0.                                # posée à plat sur la pente de la première
    else: z = H1 - PENTE * d if d < LC else B1 * clamp(1 - (d - LC) / 3.) ** 2; r = t - math.asin(min(1., max(0., z / (LC / math.cos(t)))))      # arête de gauche sur la pente (ou sur le bois), bout épais sur le bois
    e.location = Vector(O) + Vector((XC + d * 1e-3, YC + dy, z * 1e-3)); e.rotation_euler = (0, -r, math.radians(lacet))


# ------------------------------------------------------------------ monde 2 : la table, le jour (décor de f03_commun, lot « salle »)
CAM_CHARN = ((.018, -.245, .066), (.018, .0, .034))                     # caméra du raccord de la charnière ; objectif 27
CHARN = dict(x=-.0112, y=.0090, lacet=-22.7)                             # où la charnière s'arrête (coordonnées de l'ancre)
def multiplie(noms, k, prise="Base Color", rasante=None):
    """multiplie la couleur de base des matières dont le nom commence par noms (laiton sous le ciel : trop blanc sinon) ; rasante : teinte du reflet rasant d'un métal"""
    for m in bpy.data.materials:
        if rasante and m.name.startswith(tuple(noms)) and m.node_tree and any(n.type == "BSDF_PRINCIPLED" for n in m.node_tree.nodes): principled(m).inputs["Specular Tint"].default_value = (*rasante, 1.)
        if m.name.startswith(tuple(noms)) and m.node_tree and any(n.type == "BSDF_PRINCIPLED" for n in m.node_tree.nodes): i = principled(m).inputs[prise]; wire(m, mixc(m, 1., i.links[0].from_socket if i.links else tuple(i.default_value[:3]), k, "MULTIPLY"), prise)


def polarise(vernis=.18, spec=.25, nom="table_belle"):
    """comme un filtre polarisant : la table renvoie moins le ciel, le bois garde sa couleur (vues très rasantes)"""
    p = principled(bpy.data.materials[nom])
    for k, v in (("Coat Weight", vernis), ("Specular IOR Level", spec)):
        for l in list(p.inputs[k].links): p.id_data.links.remove(l)
        p.inputs[k].default_value = v


def reflecteur(O, loc, vers, W, taille=(.30, .20), coul=(1., .93, .84), nom="reflecteur"):
    """carton blanc de studio, hors champ : débouche doucement une face à l'ombre (loc et vers en coordonnées de l'ancre)"""
    L = bpy.data.lights.new(nom, "AREA"); L.energy = W; L.color = coul; L.shape = "RECTANGLE"; L.size, L.size_y = taille; o = link(bpy.data.objects.new(nom, L)); o.location = Vector(O) + Vector(loc); o.rotation_euler = (Vector(vers) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); o.visible_camera = False; return o


def drapeau(O, x0, x1, y, z0, z1, sombre=(.030, .016, .008), clair=(.75, .52, .32), u0=-.20, u1=.12, tache=None, filet=None, coul=(1., .80, .50), nom="drapeau"):
    """grand carton dégradé de studio, vu seulement par les reflets : le laiton y prend un côté sombre et un côté clair (sous un ciel uni, une lame plate paraît peinte), et le bois verni garde sa couleur au lieu de renvoyer le ciel. Tout est donné depuis l'ancre, dans le plan du carton.
    u0, u1 : abscisses entre lesquelles on passe du sombre au clair ; tache (x, z, rx, rz, force) : boîte à lumière douce, que reflète le plat de la lame ; filet (x0, x1, z0, z1, force) : bande vive, plus haut, que l'axe rond reflète en un trait"""
    m = material(nom, (0, 0, 0), 1., 0., Specular_IOR_Level=0., Emission_Strength=1.); q = N_(m, "ShaderNodeSeparateXYZ", {0: objco(m)}).outputs; x, z = q[0], q[2]; c = mixc(m, remap(m, x, u0, u1), sombre, clair)
    aj = lambda c, k, f: mixc(m, 1., c, N_(m, "ShaderNodeCombineColor", {i: math_(m, "MULTIPLY", k, f * v) for i, v in enumerate(coul)}).outputs[0], "ADD")
    if tache: xc, zc, rx, rz, f = tache; d = math_(m, "SQRT", math_(m, "ADD", math_(m, "POWER", math_(m, "MULTIPLY_ADD", x, 1 / rx, -xc / rx), 2.), math_(m, "POWER", math_(m, "MULTIPLY_ADD", z, 1 / rz, -zc / rz), 2.))); c = aj(c, remap(m, d, 1., .15), f)
    if filet: xa, xb, za, zb, f = filet; e = .05; k = math_(m, "MULTIPLY", math_(m, "MULTIPLY", remap(m, x, xa, xa + e), remap(m, x, xb, xb - e)), math_(m, "MULTIPLY", remap(m, z, za, za + e), remap(m, z, zb, zb - e))); c = aj(c, k, f)
    wire(m, c, "Emission Color"); m.cycles.emission_sampling = "NONE"; o = npmesh(nom, np.array([[x0, y, z0], [x1, y, z0], [x1, y, z1], [x0, y, z1]], float), np.array([[0, 1, 2, 3]]), m); o.location = O
    for k in ("camera", "diffuse", "shadow", "transmission", "volume_scatter"): setattr(o, "visible_" + k, False)
    return o


def table_jour(places=(), soleil=(20., 58., 26.), **k):
    """la salle de réunion le jour, vide ou avec les personnes de places (voir f03_commun.PLACES) ; soleil : hauteur, azimut depuis la gauche vers la mer (degrés), énergie → dict de decor_salle() + "vers" (direction du soleil)"""
    import f03_commun as S3
    R = S3.decor_salle("jour", gens=bool(places), chaises=bool(places), objets=False, places=list(places), **k); S3.fonce_table(); S3.fil_table(); h, a = math.radians(soleil[0]), math.radians(soleil[1]); v = Vector((-math.cos(h) * math.cos(a), math.cos(h) * math.sin(a), math.sin(h))); R["soleil"].rotation_euler = v.to_track_quat("Z", "Y").to_euler(); R["soleil"].data.energy = soleil[2]; R["vers"] = v; return R


def porte_conteneurs(loc, cap=0., L=235., graine=4, brume=(.60, .69, .78), voile=.30):
    """silhouette d'un porte-conteneurs, pour l'horizon : coque sombre, château blanc, piles de couleurs passées ; aucune marque. cap 0 : l'étrave vers +x → vide. voile : part de brume"""
    g = np.random.default_rng(graine); e = vide("navire", loc); e.rotation_euler = (0, 0, math.radians(cap))
    def mat(nom, c, r=.7):
        m = material(nom, c, r); out = next(q for q in m.node_tree.nodes if q.type == "OUTPUT_MATERIAL"); em = N_(m, "ShaderNodeEmission", {0: brume, 1: .62}).outputs[0]; m.node_tree.links.new(N_(m, "ShaderNodeMixShader", {0: voile, 1: principled(m).outputs[0], 2: em}).outputs[0], out.inputs["Surface"]); return m
    B = 32.; xs = np.linspace(-L / 2, L / 2, 41); V, F = [], []                      # coque : muraille verticale, étrave élancée, tableau arrière, tonture douce
    for x in xs:
        u = (x + L / 2) / L; w = B / 2 * min(1., ((1 - u) / .16) ** .62 if u > .84 else 1.) * (1. if u > .05 else .86 + .14 * u / .05); zt = 11. + 3.6 * max(0., (u - .86) / .14) ** 1.3 + .8 * max(0., (.12 - u) / .12); dx = 7. * max(0., (u - .9) / .1); V += [(x, -w * .92, -1.), (x + dx, -w, zt), (x + dx, w, zt), (x, w * .92, -1.)]
    for i in range(40): a = 4 * i; F += [(a, a + 4, a + 5, a + 1), (a + 1, a + 5, a + 6, a + 2), (a + 2, a + 6, a + 7, a + 3)]
    F += [(0, 1, 2, 3)]; o = mesh("coque", V, F, mat("coque_marine", (.012, .018, .030), .5)); o.parent = e; o = box("ligne", (L * .86, B + .1, 1.5), (-L * .03, 0, .2), mat("rouge_flottaison", (.24, .035, .02))); o.parent = e
    bl = mat("chateau", (.72, .72, .70)); xc = -L * .245
    for d, l, w, z0, h in ((0, 13., 31., 11., 21.), (0, 9., 34., 32., 3.6), (-1, 5., 12., 35.6, 3.), (-10., 7., 9., 11., 22.)): o = box("chateau", (l, w, h), (xc + d, 0, z0 + h / 2), bl if d > -5 else mat("cheminee", (.05, .09, .14))); o.parent = e
    noir = mat("vitres_pont", (.02, .025, .03), .2); o = box("vitres", (9.3, 33., 1.5), (xc, 0, 34.), noir); o.parent = e; o = box("mat", (.8, .8, 11.), (xc, 0, 43.), bl); o.parent = e; o = box("mat_avant", (.8, .8, 13.), (L * .455, 0, 20.), bl); o.parent = e
    C = [mat("boite%d" % i, c, .75) for i, c in enumerate(((.34, .055, .030), (.050, .115, .22), (.40, .17, .035), (.10, .21, .16), (.42, .40, .36), (.17, .045, .035), (.045, .16, .23), (.45, .30, .08)))]; W = [[] for _ in C]
    x = -L * .455
    while x < L * .40:                                                    # baies de 12,6 m ; hauteurs inégales, cinq rangs visibles de côté
        if abs(x + 6. - xc + 3.) > 14.5:
            top = int(np.clip(round(5.2 + 1.3 * math.sin(x * .031 + 1.) + g.normal(0, .9)) - (2 if x > L * .30 else 0), 2, 7))
            for r in range(5):
                n = max(1, top - int(g.integers(0, 2)))
                for k in range(n): W[int(g.choice(len(C), p=(.20, .19, .13, .09, .17, .10, .07, .05)))].append((x + 6.1, -B / 2 + 3.2 + r * 6.4, 12.6 + k * 2.75))
        x += 13.9
    for m, P in zip(C, W):
        if not P: continue
        V, F = [], []
        for x, y, z in P:
            i = len(V); V += [(x + sx * 6.05, y + sy * 3.1, z + sz * 1.3) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]; F += [(i, i + 1, i + 3, i + 2), (i + 4, i + 6, i + 7, i + 5), (i, i + 4, i + 5, i + 1), (i + 2, i + 3, i + 7, i + 6), (i, i + 2, i + 6, i + 4), (i + 1, i + 5, i + 7, i + 3)]
        o = mesh("piles", V, F, m); o.parent = e
    return e


def sans_memoire(_=None):
    """à donner à run(before=…) dans les plans qui ont un flou de bougé. Cycles garde la scène d'une image à l'autre ; avec le flou, il se trompe sur un objet qui vient de s'arrêter (vu à f04_charniere 48 : axe disparu, lame terne, une seule image). Chaque image est donc préparée à neuf (1 à 3 s de plus)."""
    bpy.context.scene.render.use_persistent_data = False


def ventilateur(loc, rz=0., h=1.02, r=.205, teinte=(.62, .70, .72)):
    """ventilateur sur pied, vu de loin et flou : cage de fil, hélice fondue par la vitesse → {"vide", "tour" (prise à animer : tours)} ; il souffle vers -y quand rz = 0"""
    e = vide("ventilateur", loc); e.rotation_euler = (0, 0, rz); cl = material("vent_plastique", teinte, .38, 0., Coat_Weight=.3); mt = material("vent_fil", (.70, .70, .68), .28, .9); R_ = r * 1e3
    tour("vent_socle", [(0, 0), (185, 0, 6), (190, 14, 6), (60, 30, 20), (24, 60, 10), (0, 60)], cl, 64, parent=e); tour("vent_mat", [(0, 50), (13, 50), (13, h * 1e3 - 40), (0, h * 1e3 - 40)], mt, 24, parent=e); t = vide("vent_tete", (0, 0, h)); t.parent = e; t.rotation_euler = (math.radians(-6), 0, 0); X = (math.pi / 2, 0, 0)
    o = tour("vent_moteur", [(0, -150), (40, -146, 14), (62, -110, 20), (62, -40, 10), (0, -40)], cl, 48, parent=t); o.rotation_euler = X; o = tour("vent_moyeu", [(0, 0), (34, 0, 4), (30, 28, 10), (0, 34)], cl, 48, parent=t); o.rotation_euler = X
    for y, k in ((34., 1.), (-34., .98)):
        a = np.linspace(0, TAU, 73); 
        for q in (1., .66, .34): o = tige("vent_cercle", np.stack([np.cos(a) * R_ * k * q, np.full(73, -y * (1.15 - .45 * q)), np.sin(a) * R_ * k * q], 1), 3.4 if q == 1. else 1.5, mt, t, 8)
        for i in range(26): b = i * TAU / 26 + y * .003; s_ = np.linspace(.16, 1., 7); tige("vent_rayon", np.stack([np.cos(b) * R_ * k * s_, -y * (1.15 - .45 * s_), np.sin(b) * R_ * k * s_], 1), 1.25, mt, t, 6)
    m, sf = nu("helice"); q = N_(m, "ShaderNodeSeparateXYZ", {0: objco(m)}).outputs; an = math_(m, "ARCTAN2", q[2], q[0]); ra = math_(m, "SQRT", math_(m, "ADD", math_(m, "MULTIPLY", q[0], q[0]), math_(m, "MULTIPLY", q[2], q[2]))); p = N_(m, "ShaderNodeValue"); w = math_(m, "SINE", math_(m, "MULTIPLY", math_(m, "ADD", an, p.outputs[0]), 3.)); al = math_(m, "MULTIPLY", remap(m, w, -1., 1., .28, .74), math_(m, "MULTIPLY", remap(m, ra, r * .96, r * .84), remap(m, ra, r * .13, r * .2)))
    m.node_tree.links.new(N_(m, "ShaderNodeMixShader", {0: al, 1: N_(m, "ShaderNodeBsdfTransparent").outputs[0], 2: N_(m, "ShaderNodeMixShader", {0: .45, 1: N_(m, "ShaderNodeBsdfDiffuse", {0: (.16, .36, .46)}).outputs[0], 2: N_(m, "ShaderNodeBsdfTranslucent", {0: (.20, .50, .62)}).outputs[0]}).outputs[0]}).outputs[0], sf); a = np.arange(64) * TAU / 64; o = mesh("helice", [(math.cos(b) * r, 0, math.sin(b) * r) for b in a], [tuple(range(64))], m); o.parent = t
    return {"vide": e, "tete": t, "tour": p.outputs[0]}


# ------------------------------------------------------------------ la feuille corrigée (f04c_texte)
def relief_page(x, y, coins=(5., 2.)):
    """hauteur (m) de la feuille en (x, y) mm depuis son centre : à peine gondolée, coins un peu relevés"""
    u, v = np.asarray(x, float) / 105., np.asarray(y, float) / 148.5; return 1e-3 * (.55 + .35 * np.sin(u * 2.1 + .8) * np.cos(v * 1.7) + coins[0] * np.clip(.62 * u + .60 * v - .74, 0, 1) ** 1.6 * 4. + coins[1] * np.clip(-.70 * u - .62 * v - .80, 0, 1) ** 1.6 * 4.)


def page(O, nom="page", image_="page.png", coins=(5., 2.), teinte=(.80, .765, .69), rz=0., decal=(0, 0), retourne=False, trait=True, n=(43, 59), dessous=3):
    """feuille A4 debout, papier épais, faux texte illisible ; O : centre, sur la table → (objet, prise de l'instant tracé 0..1). dessous : feuilles simples glissées dessous"""
    m = material(nom + "_papier", teinte, .82, 0., Specular_IOR_Level=.22); uv = uvco(m); t = image(m, os.path.join(LIB, "f04", image_), uv, True, "CLIP", "Cubic") if image_ else None; po = objco(m); fi = noise(m, po, 900, 4, .7); fi2 = noise(m, etire(m, po, (240, 240, 240)), 1., 5, .65); c = mixc(m, remap(m, fi2, .30, .72), tuple(.93 * x for x in teinte), tuple(min(1, 1.05 * x) for x in teinte)); c = mixc(m, math_(m, "MULTIPLY", remap(m, noise(m, po, 2600, 2, .6), .70, .78), .30), c, (.45, .36, .25)); ins = N_(m, "ShaderNodeValue"); ins.outputs[0].default_value = 0.
    if image_:
        q = N_(m, "ShaderNodeSeparateColor", {0: t}).outputs; c = mixc(m, math_(m, "MULTIPLY", q[0], .80), c, (.060, .058, .062))
        if trait: vu = remap(m, math_(m, "SUBTRACT", ins.outputs[0], q[2]), 0., .010); gr = remap(m, noise(m, po, 5200, 3, .65), .36, .60, .60, .97); k = math_(m, "MULTIPLY", math_(m, "MULTIPLY", q[1], vu), gr); c = mixc(m, k, c, (.50, .012, .008)); wire(m, math_(m, "SUBTRACT", .82, math_(m, "MULTIPLY", k, .28)), "Roughness")
    wire(m, c, "Base Color"); wire(m, bump(m, fi, .00006, .5, bump(m, fi2, .00012, .35)), "Normal"); u, v = np.meshgrid(np.linspace(-1, 1, n[0]), np.linspace(-1, 1, n[1]), indexing="ij"); Z = relief_page(u * 105, v * 148.5, coins); V = np.stack([u * .105, v * .1485, Z], -1).reshape(-1, 3); F = grille(n[0], n[1], False); q = F[0]
    if np.cross(V[q[1]] - V[q[0]], V[q[2]] - V[q[0]])[2] < 0: F = F[:, ::-1]
    UV = np.stack([(u + 1) / 2, (v + 1) / 2], -1).reshape(-1, 2); UV = 1 - UV if retourne else UV; N = normales(V.reshape(n[0], n[1], 3)); N = N * np.sign(N[..., 2:3]); o = npmesh(nom, V, F, m, N.reshape(-1, 3), UV); sd = o.modifiers.new("ep", "SOLIDIFY"); sd.thickness, sd.offset = .00028, -1.; o.location = Vector(O) + Vector((0, 0, .0004 * dessous)); o.rotation_euler = (0, 0, rz); g = np.random.default_rng(len(nom))
    for i in range(dessous): d = box(nom + "_dessous", (.2098, .2968, .00030), (0, 0, .0002 + .0004 * i), material(nom + "_blanc%d" % i, tuple(x * g.uniform(.93, 1.02) for x in teinte), .85)); d.parent = o; d.location = (g.normal(0, .0011), g.normal(0, .0013), .0002 + .0004 * i - .0004 * dessous); d.rotation_euler = (0, 0, g.normal(0, .004))
    return o, ins.outputs[0]


def tenir(cr, pointe_, d=(.58, -.16, .80), roulis=0.):
    """crayon tenu : la pointe en pointe_, le corps dans la direction d ; sa face large regarde vers -y"""
    z = Vector(d).normalized(); y = Vector((0, -1, 0)); y = (y - z * y.dot(z)).normalized(); x = y.cross(z); M = Matrix((x, y, z)).transposed(); cr.rotation_euler = (M @ Matrix.Rotation(roulis, 3, "Z")).to_euler(); cr.location = pointe_
