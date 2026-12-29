"""ch_outils.py : outils du menuisier, téléphone, tablette, mur d'outils (à importer après b3d.reset()). Mètres.
  meche(d, L)            mèche à bois hélicoïdale (mm), pointe en z = 0 vers le bas, axe +z → objet
  ciseau(largeur)        ciseau à bois, tranchant en bas (z = 0), manche en haut → vide
  equerre()              équerre de menuisier : semelle le long de x, lame vers +z → vide
  telephone(image, ...)  téléphone debout, écran vers -y, dos (lampe torche) vers +y, centre en (0, 0, 0) → dict
  tablette(image, ...)   idem, en grand
  mur_outils(A, tel=…)   garnit le panneau du décor : outils accrochés et leurs silhouettes peintes
  cle(prise, valeur, f)  pose une clé sur un réglage de matière (à appeler dans animate(f))"""
import sys, os
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")]
from ch_atelier import *
import ch_atelier as _A
ECRANS = "/tmp/claude-0/s/484716051818/scratchpad/feg26/ecrans/"


def cle(prise, valeur, f):
    prise.default_value = valeur; prise.keyframe_insert("default_value", frame=f)


def vif(o, angle=32):
    """arêtes vives au-delà de l'angle, lisse ailleurs"""
    o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons)); o.data.set_sharp_from_angle(angle=math.radians(angle)); o.data.update(); return o


def vide(nom, loc=(0, 0, 0)): e = link(bpy.data.objects.new(nom, None)); e.location = loc; return e


def acier(nom="acier", clair=(.62, .60, .56), r=(.20, .46), rouille=.25, brosse=(60, 60, 1400)):
    """acier d'outil : poli par l'usage, piqué de brun par endroits"""
    if nom in bpy.data.materials: return bpy.data.materials[nom]
    m = material(nom, clair, .3, 1.); co = objco(m); a = noise(m, co, 38, 6, .62); b = noise(m, co, 1., 3, .6, scl=brosse); c = mixc(m, math_(m, "MULTIPLY", remap(m, a, .52, .74), rouille), clair, (.16, .085, .045)); wire(m, c, "Base Color"); wire(m, math_(m, "ADD", remap(m, a, .3, .75, *r), math_(m, "MULTIPLY_ADD", b, .14, -.07), clamp_=True), "Roughness"); wire(m, bump(m, b, .000006, .6), "Normal"); return m


def meche(nom="meche", d=12., L=96., pas=27., queue=36., mat=None, prof=.60):
    R = d / 2; n = 120; a = np.linspace(0, TAU, n + 1); mat = mat or acier("acier_meche", (.66, .63, .58), (.16, .34), .10)
    q = np.minimum(np.abs((a % math.pi) - math.pi / 2), 1.) / 1.; w = np.abs((a % math.pi) - math.pi / 2) / .98; p = np.where(w < 1, 1 - prof * np.cos(np.clip(w, 0, 1) * math.pi / 2) ** 1.4, 1.); V = []
    for z, r in ((0., .05), (1.2, .55), (2.6, 1.15), (3.8, 1.55)): V.append(np.stack([r * np.cos(a), r * np.sin(a), np.full(n + 1, z)], 1))
    ep = 1.9 * np.exp(-(((a % math.pi) - 2.62) / .16) ** 2); z0 = 3.9
    for z in np.r_[np.linspace(z0, L, 300)]:
        ph = TAU * (z - z0) / pas; rr = R * p; zz = np.full(n + 1, z) - (ep if z == z0 else 0.); V.append(np.stack([rr * np.cos(a + ph), rr * np.sin(a + ph), zz], 1))
    ph = TAU * (L - z0) / pas
    for z, r in ((L + 3, R * .80), (L + 3.4, R * .74), (L + queue, R * .74), (L + queue + .8, R * .60), (L + queue + .8, .01)): V.append(np.stack([r * np.cos(a + ph), r * np.sin(a + ph), np.full(n + 1, z)], 1))
    V = np.array(V); o = npmesh(nom, V.reshape(-1, 3) * 1e-3, grille(len(V), n + 1, False), mat); return vif(o, 30)


def ciseau(largeur=20., nom="ciseau", manche=None, L=132.):
    """ciseau à bois : lame L mm, virole de laiton, manche tourné. Tranchant en z = 0"""
    e = vide(nom); m = manche or bois_("manche", "okoume_veneer", .5, (.52, .30, .14), (.10, .55), .55, .7, .8, .5, .35, 1.6); l, h = largeur / 2, 2.1; ac = acier()
    P = [(l, 0), (l, L - 26), (l * .82, L - 16), (3.4, L - 6), (3.4, L + 8)]; V, F = [], []
    for sx in (1, -1):
        for x, z in P: V += [(sx * x, -h if z > .1 else h - .15, z), (sx * x, h, z)]
    V = np.array(V, float); n = len(P)
    for k in range(n - 1): a, b = 2 * k, 2 * n + 2 * k; F += [(a, a + 2, b + 2, b), (a + 1, b + 1, b + 3, a + 3), (a, a + 1, a + 3, a + 2), (b, b + 2, b + 3, b + 1)]
    F += [(0, 2 * n, 2 * n + 1, 1)]; z = 26.; V = np.concatenate([V, [(l, -h, z), (-l, -h, z)]]); i, j = len(V) - 2, len(V) - 1
    F = [f for f in F if f != (0, 2, 2 * n + 2, 2 * n)] + [(0, i, j, 2 * n), (i, 2, 2 * n + 2, j), (0, 1, 3, 2, i), (2 * n, j, 2 * n + 2, 2 * n + 3, 2 * n + 1)]; me = bpy.data.meshes.new(nom + "_lame"); me.from_pydata((V * 1e-3).tolist(), [], [f for f in F]); me.materials.append(ac); me.update(); bm = __import__("bmesh"); B_ = bm.new(); B_.from_mesh(me); bm.ops.recalc_face_normals(B_, faces=B_.faces); B_.to_mesh(me); B_.free(); o = link(bpy.data.objects.new(nom + "_lame", me)); o.parent = e
    z = L + 2; v = tour(nom + "_virole", [(0, z), (8.4, z, .6), (9.4, z + 16, .8), (0, z + 16)], laiton_("laiton_virole"), 64, parent=e); g = tour(nom + "_manche", [(0, z + 15), (9.2, z + 15, 1), (12.5, z + 30, 14), (14.8, z + 62, 26), (12.6, z + 96, 18), (13.6, z + 118, 7), (0, z + 122, 5)], m, 72, parent=e, uv=None)
    U = np.zeros(len(g.data.vertices) * 3); g.data.vertices.foreach_get("co", U); U = U.reshape(-1, 3); uv = np.stack([U[:, 2], np.arctan2(U[:, 1], U[:, 0]) * .013], 1); lay = g.data.uv_layers.get("uv") or g.data.uv_layers.new(name="uv"); idx = np.empty(len(g.data.loops), np.int32); g.data.loops.foreach_get("vertex_index", idx); lay.data.foreach_set("uv", uv[idx].astype(np.float32).ravel()); return e


def equerre(nom="equerre", L=.26, H=.15):
    e = vide(nom); b = Bois(7); b.piece((H, .020, .030), (H / 2 - .015, 0, .015), 0, .002); o = b.objet(nom + "_semelle", bois_("palissandre", "smoked_walnut_veneer", .5, (.23, .11, .06), (.1, .5), .4, .6, .8, .4, .2, 1.4)); o.parent = e
    s = Solide(); s.bloc(rect(.036, L, .0008, 2, .006, L / 2 + .004), .0007, -.0007, .0002, 0, 2); p = s.objet(nom + "_lame", [acier()]); p.parent = e; s = Solide()
    for x in (-.004, .006, .016): s.bloc(cercle(.0022, 18, x, .016), 0., -.0104, .0003, 0, 2, False)
    p = s.objet(nom + "_rivets", [laiton_("laiton_virole")]); p.parent = e; return e


# ------------------------------------------------------------------ téléphone et tablette
def ecran(nom, chemin, vue=None, force=.9):
    """image d'écran lumineuse. vue : (y0, h) en pixels de l'image : fenêtre visible (défilement : animer sockets["y"]) → matière, réglages"""
    im = bpy.data.images.load(chemin, check_existing=True); W, H = im.size; y0, h = vue or (0, H); m = material(nom, (.004, .004, .005), .07, 0., Specular_IOR_Level=.5, Coat_Weight=0.); u = uvco(m); q = N_(m, "ShaderNodeSeparateXYZ", {0: u}).outputs; y = N_(m, "ShaderNodeValue"); y.outputs[0].default_value = y0
    v = math_(m, "SUBTRACT", 1., math_(m, "DIVIDE", math_(m, "ADD", y.outputs[0], math_(m, "MULTIPLY", math_(m, "SUBTRACT", 1., q[1]), float(h))), float(H))); t = N_(m, "ShaderNodeTexImage", {0: N_(m, "ShaderNodeCombineXYZ", {0: q[0], 1: v}).outputs[0]}); t.image = im; t.interpolation = "Cubic"; t.extension = "EXTEND"; k = N_(m, "ShaderNodeValue"); k.outputs[0].default_value = force
    p = principled(m); m.node_tree.links.new(t.outputs[0], p.inputs["Emission Color"]); m.node_tree.links.new(t.outputs[0], p.inputs["Base Color"]); m.node_tree.links.new(k.outputs[0], p.inputs["Emission Strength"]); return m, {"y": y.outputs[0], "force": k.outputs[0], "image": t}


def _appareil(nom, L, H, EP, R, image, vue, force, bord, coque, pastille, dos):
    e = vide(nom); s = Solide(); s.bloc(rect(L, H, R, 10), EP / 2, -EP / 2, .0013, 0, 4, False); s.bloc(rect(L, H, R, 10), EP / 2 - .0014, EP / 2 - .0001, .0010, 0, 2, False) if False else None; c = s.objet(nom + "_coque", [coque]); c.parent = e
    D = Solide(); D.plan([rect(L - .0002, H - .0002, R, 10)], [D.anneau(rect(L - .0002, H - .0002, R, 10), EP / 2)], 1, 0); o = D.objet(nom + "_dos", [coque]); o.parent = e
    noir = material(nom + "_vitre", (.003, .003, .0035), .06, 0., Specular_IOR_Level=.5); s = Solide(); s.bloc(rect(L - .0020, H - .0020, R - .0010, 10), -EP / 2 + .0004, -EP / 2 - .00022, .0003, 0, 3, False); o = s.objet(nom + "_vitre", [noir]); o.parent = e
    m, S = ecran(nom + "_ecran", image, vue, force); l, h, r = L - 2 * bord, H - 2 * bord, max(R - bord, .002); P = rect(l, h, r, 12); V = np.array([[0, 0]] + P.tolist()); n = len(P); F = [(0, 1 + (k + 1) % n, 1 + k) for k in range(n)]; me = bpy.data.meshes.new(nom + "_ecran"); me.from_pydata([(x, -EP / 2 - .00030, z) for x, z in V], [], [f if True else f[::-1] for f in F]); me.materials.append(m); idx = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", idx); me.uv_layers.new(name="uv").data.foreach_set("uv", (V[idx] / (l, h) + .5).astype(np.float32).ravel()); me.update(); o = link(bpy.data.objects.new(nom + "_ecran", me)); o.parent = e
    if (me.polygons[0].normal @ Vector((0, -1, 0))) < 0: me.flip_normals()
    if pastille: s = Solide(); s.plan([rect(.0190, .0056, .0028, 8, 0, h / 2 - .0050)], [s.anneau(rect(.0190, .0056, .0028, 8, 0, h / 2 - .0050), -EP / 2 - .00034)], -1, 0); o = s.objet(nom + "_pastille", [noir]); o.parent = e
    R_ = {"vide": e, "ecran": o, "reglages": S, "L": L, "H": H, "EP": EP}
    if dos:
        s = Solide(); P = rect(.0365, .0385, .0095, 10, L / 2 - .0225, H / 2 - .0240); s.V = []; b = Solide(); b.bloc(P * (-1, 1) if False else P, 0., -.0014, .0006, 0, 3, False); o = b.objet(nom + "_bloc", [coque]); o.parent = e; o.rotation_euler = (0, 0, math.pi); o.location = (0, EP / 2, 0)
        lent = material(nom + "_lentille", (.004, .005, .010), .04, 0., Coat_Weight=1., Coat_Roughness=.02); cx, cz = -(L / 2 - .0225), H / 2 - .0240
        for x, z in ((-.0085, .0090), (-.0085, -.0090), (.0088, 0.)): t = tour(nom + "_l", [(0, 0), (6.4, 0, .1), (6.4, 1.5, .3), (5.5, 1.5, .2), (5.2, .9, .2), (0, .9)], lent, 48, parent=e); t.rotation_euler = (-math.pi / 2, 0, 0); t.location = (cx + x, EP / 2 + .0014, cz + z)
        R_["torche"] = Vector((cx + .0088, EP / 2 + .0018, cz + .0130)); mt, sf = nu(nom + "_torche"); em = N_(mt, "ShaderNodeEmission", {0: (1., .93, .82), 1: 0.}); mt.node_tree.links.new(em.outputs[0], sf); t = tour(nom + "_led", [(0, 0), (2.0, 0, .1), (2.0, .35, .2), (0, .35)], mt, 32, parent=e); t.rotation_euler = (-math.pi / 2, 0, 0); t.location = R_["torche"]; t.visible_shadow = False; R_["led"] = em.inputs[1]
    return R_


def telephone(image, vue=None, force=.9, nom="tel"):
    c = material(nom + "_metal", (.055, .060, .064), .34, .75); return _appareil(nom, .0715, .1467, .0078, .0118, image, vue, force, .0031, c, True, True)
def tablette(image, vue=None, force=.9, nom="tab", couchee=False):
    c = material(nom + "_metal", (.16, .165, .17), .32, .9); L, H = (.2476, .1785) if couchee else (.1785, .2476); return _appareil(nom, L, H, .0060, .0105, image, vue, force, .0076, c, False, False)
def cale(nom="cale", mat=None, l=.092, p=.062, h=.030):
    """cale d'okoumé fendue où tient le téléphone ; fente le long de x, fond de fente à 0,012 du sol"""
    b = Bois(3); m = mat or okoume("okoume_brut", True); f = .0098; b.piece((l, p, .012), (0, 0, .006), 0, .0008); b.piece((l, p * .40 - f / 2, h - .0118), (0, -p / 2 + (p * .40 - f / 2) / 2, .0118 + (h - .0118) / 2), 0, .0010); b.piece((l, p * .60 - f / 2, h - .0118), (0, p / 2 - (p * .60 - f / 2) / 2, .0118 + (h - .0118) / 2), 0, .0010); return b.objet(nom, m)


def note_ecrans(d, appareils, derniere, bord={"tel": .0031, "tab": .0076}):
    """écrit <d>/ecrans.json : place de chaque appareil à chaque image, pour poser la capture nette en finition (tools/ecrans.py). appareils : {nom: dict de telephone() ou tablette()}"""
    import json; s = bpy.context.scene; J = {}
    for n, T in appareils.items():
        b = .0031 if T["L"] < .1 else .0076; R = .0118 if T["L"] < .1 else .0105; J[n] = {"l": T["L"] - 2 * b, "h": T["H"] - 2 * b, "r": max(R - b, .002), "y": -T["EP"] / 2 - .00030, "pastille": T["L"] < .1, "M": {}}
    for f in range(1, derniere + 1):
        s.frame_set(f); bpy.context.view_layer.update()
        for n, T in appareils.items(): J[n]["M"][str(f)] = [list(r) for r in T["vide"].matrix_world]
    json.dump(J, open(os.path.join(d, "ecrans.json"), "w"))


# ------------------------------------------------------------------ mur d'outils
_AX = {"+x": (1, 0, 0), "-x": (-1, 0, 0), "+y": (0, 1, 0), "-y": (0, -1, 0), "+z": (0, 0, 1), "-z": (0, 0, -1)}
def _repere(dehors, haut):
    """matrice qui tourne un objet pour que son axe « dehors » sorte du mur de droite (-x) et que « haut » monte (+z)"""
    o, u = Vector(_AX[dehors]), Vector(_AX[haut]); d = u.cross(o); L = Matrix((o, d, u)).transposed(); W = Matrix(((-1, 0, 0), (0, -1, 0), (0, 0, 1))).transposed(); return W @ L.transposed()


def mur_outils(A, tel=None, peinture=(.62, .50, .20), fond=(.030, .105, .050), px_mm=1.4):
    """garnit A["panneau"] ; u : position vers la droite de l'écran (m), v : hauteur (m) depuis le centre du panneau. tel : dict du téléphone à accrocher, ou None (sa silhouette reste vide)"""
    x0, yc, zc, pw, ph = A["panneau"]; pose = []
    def met(o, dehors, haut, u, v, ang=0., ecart=.0, ech=1.):
        """accroche un objet (ou un vide et ses enfants) : u, v du centre de son origine"""
        M = Matrix.Translation((x0 - ecart, yc - u, zc + v)) @ Matrix.Rotation(math.radians(ang), 4, (-1, 0, 0)) @ _repere(dehors, haut).to_4x4() @ Matrix.Scale(ech, 4); o.matrix_world = M; return o
    def modele(aid, dehors, haut, u, v, ang=0., ecart=0., noms=None, ech=1.):
        O = ph_model(aid, names=noms); e = vide("mur_" + aid)
        for n, o in O.items():
            if o.type == "MESH" and not n.startswith("wdg"): link(o); o.parent = e if o.parent is None or o.parent.name.startswith("wdg") or o.parent.name not in O else o.parent
        met(e, dehors, haut, u, v, ang, ecart, ech); pose.append(e); return e
    # rangée haute
    modele("handsaw_wood", "+x", "+z", -.50, .37, 6, .022); modele("rusted_hacksaw", "-y", "+z", .23, .385, -3, .020)
    # rangée du milieu
    modele("hand_plane_no4", "+z", "+x", -.93, -.01, 0, .002); modele("wooden_hammer_01", "-y", "+z", -.755, -.04, 0, .014); modele("cross_pein_hammer", "-y", "+z", -.615, -.05, 0, .012); modele("vintage_hand_drill", "-y", "+z", -.43, -.03, 0, .070)
    for i, l in enumerate((8, 14, 20, 28)): e = ciseau(l, "ciseau%d" % i); met(e, "-y", "+z", -.245 + i * .076, -.005 - .004 * i, 0, .016); pose.append(e)
    b = Bois(61); mb = A["vieux"]; b.piece((.034, .345, .020), (x0 - .017, yc + .131, zc + .110), 1, .0015); b.objet("rateau", mb)
    e = equerre(); met(e, "-y", "+z", .62, .26, 0, .012); pose.append(e)
    modele("pipe_wrench", "+y", "+z", .86, .20, 0, .022); modele("adjustable_wrench", "+y", "+z", .985, .10, 0, .020)
    # rangée basse
    modele("pliers", "-y", "+z", -.90, -.36, 0, .010); modele("combination_wrench", "+z", "+y", -.775, -.375, 0, .010); modele("trowel_01", "+z", "+y", -.60, -.36, 0, .062); modele("screwdrivers_02", "+z", "+y", -.30, -.37, 0, .016); modele("hatchet", "+x", "+z", .02, -.43, 0, .012); modele("measuring_tape_01", "+x", "+z", .26, -.42, 0, .020)
    U, V_ = .43, -.03
    if tel: met(tel["vide"], "-y", "+z", U, V_, 0, tel["EP"] / 2 + .004); pose.append(tel["vide"])
    bpy.context.view_layer.update(); W, H = int(pw * 1000 * px_mm), int(ph * 1000 * px_mm); K = np.zeros((H, W), np.float32); dg = bpy.context.evaluated_depsgraph_get()
    def enfants(o):
        yield o
        for c in o.children: yield from enfants(c)
    T = []
    for e in pose:
        for o in enfants(e):
            if o.type != "MESH": continue
            me = o.data; me.calc_loop_triangles(); n = len(me.vertices); P = np.empty(n * 3, np.float32); me.vertices.foreach_get("co", P); P = P.reshape(-1, 3); M = np.array(o.matrix_world); P = P @ M[:3, :3].T + M[:3, 3]; t = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get("vertices", t); u = ((yc + pw / 2 - P[:, 1]) * 1000 * px_mm, (P[:, 2] - zc + ph / 2) * 1000 * px_mm); T.append(np.stack(u, 1)[t.reshape(-1, 3)])
    P = rect(.0715, .1467, .0118, 8, U, V_); u = np.stack([(P[:, 0] + pw / 2) * 1000 * px_mm, (P[:, 1] + ph / 2) * 1000 * px_mm], 1); T.append(np.stack([np.broadcast_to(u.mean(0), u.shape), u, np.roll(u, -1, 0)], 1)); T = np.concatenate(T)
    for a, b_, c in T:                                                   # remplit les triangles dans le masque
        x_, X_ = int(max(0, min(a[0], b_[0], c[0]))), int(min(W - 1, max(a[0], b_[0], c[0]))) + 1; y_, Y_ = int(max(0, min(a[1], b_[1], c[1]))), int(min(H - 1, max(a[1], b_[1], c[1]))) + 1
        if X_ <= x_ or Y_ <= y_: continue
        if X_ - x_ <= 2 and Y_ - y_ <= 2: K[y_:Y_, x_:X_] = 1; continue
        xx, yy = np.meshgrid(np.arange(x_, X_) + .5, np.arange(y_, Y_) + .5); f = lambda p, q: (q[0] - p[0]) * (yy - p[1]) - (q[1] - p[1]) * (xx - p[0]); d0, d1, d2 = f(a, b_), f(b_, c), f(c, a); K[y_:Y_, x_:X_] = np.maximum(K[y_:Y_, x_:X_], ((d0 >= 0) & (d1 >= 0) & (d2 >= 0)) | ((d0 <= 0) & (d1 <= 0) & (d2 <= 0)))
    sg = 4.6 * px_mm; fy, fx = np.fft.fftfreq(H)[:, None], np.fft.rfftfreq(W)[None]; G = np.exp(-2 * (math.pi * sg) ** 2 * (fx ** 2 + fy ** 2)); D = np.fft.irfft2(np.fft.rfft2(K) * G, (H, W)); D = np.clip((D - .06) / .10, 0, 1); im = bpy.data.images.new("silhouettes", W, H, float_buffer=False, is_data=True); im.pixels.foreach_set(np.repeat(D[..., None], 4, -1).astype(np.float32).ravel()); im.pack()
    m = bois_("panneau_peint", "smoked_walnut_veneer", .9, (.30, .19, .115), (.45, .45), 0., .5, 1.1, .7, .25, 1.3); p = principled(m); bois = p.inputs["Base Color"].links[0].from_socket; po = monde_(m); q = N_(m, "ShaderNodeSeparateXYZ", {0: po}).outputs; uv = N_(m, "ShaderNodeCombineXYZ", {0: math_(m, "DIVIDE", math_(m, "SUBTRACT", yc + pw / 2, q[1]), pw), 1: math_(m, "DIVIDE", math_(m, "SUBTRACT", q[2], zc - ph / 2), ph)}).outputs[0]; t = N_(m, "ShaderNodeTexImage", {0: uv}); t.image = im; t.extension = "CLIP"
    a, b_ = noise(m, po, 5.5, 6, .66), noise(m, etire(m, po, (1, 7, 90)), 1.6, 5, .62); us = math_(m, "ADD", math_(m, "MULTIPLY", a, .55), math_(m, "MULTIPLY", b_, .45)); tient = remap(m, us, .60, .54); bord = attr(m, "bord"); tient = math_(m, "MULTIPLY", tient, math_(m, "SUBTRACT", 1., math_(m, "MULTIPLY", bord, .8))); cf = mixc(m, remap(m, a, .3, .7), fond, tuple(1.5 * x for x in fond)); c = mixc(m, tient, bois, cf); s_ = math_(m, "MULTIPLY", t.outputs[0], remap(m, us, .66, .585)); cs = mixc(m, remap(m, b_, .3, .7), peinture, tuple(.74 * x for x in peinture)); wire(m, mixc(m, s_, c, cs), "Base Color"); wire(m, mixc(m, math_(m, "MAXIMUM", tient, s_), (.62,) * 3, (.40,) * 3), "Roughness")
    pan = next(o for o in bpy.data.objects if o.name.startswith("panneau") and o.type == "MESH"); pan.data.materials.clear(); pan.data.materials.append(m); clou = material("clou", (.12, .11, .10), .4, 1.); return {"tel_uv": (U, V_), "poses": pose, "masque": im}
