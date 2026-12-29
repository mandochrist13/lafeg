"""f08_commun.py : le panneau d'outils de f08_mur : même peinture, mêmes outils que mur_outils() de ch_outils.py, mais rangés plus serré autour de la place du téléphone, et une petite coulisse de bois qui le porte.
Repère du panneau : u vers la droite de l'écran, v vers le haut, depuis son centre (m)."""
import sys, os
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")]
from f02_decor import *
from ch_outils import _repere
TEL = (.43, -.03); LT, HT, ET = .0715, .1467, .0078                      # place du téléphone ; ses dimensions


def panneau_outils(A, tel=None, peinture=(.62, .50, .20), fond=(.030, .105, .050), px_mm=1.4):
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
    modele("handsaw_wood", "+x", "+z", -.46, .40, 6, .022); modele("rusted_hacksaw", "-y", "+z", .30, .345, -3, .020); e = equerre(); met(e, "-y", "+z", .70, .245, 0, .012); pose.append(e); modele("pipe_wrench", "+y", "+z", .905, .335, 0, .022)
    # rangée du milieu
    modele("hand_plane_no4", "+z", "+x", -.86, .02, 0, .002); modele("wooden_hammer_01", "-y", "+z", -.60, -.05, 0, .014); modele("cross_pein_hammer", "-y", "+z", -.44, -.05, 0, .012); modele("vintage_hand_drill", "-y", "+z", -.215, -.02, 0, .052)
    for i, l in enumerate((8, 14, 20, 28)): e = ciseau(l, "ciseau%d" % i); met(e, "-y", "+z", .005 + i * .076, -.005 - .004 * i, 0, .016); pose.append(e)
    b = Bois(61); mb = A["vieux"]; b.piece((.034, .345, .020), (x0 - .017, yc - .119, zc + .110), 1, .0015); b.objet("rateau", mb)
    # rangée basse
    modele("hatchet", "+x", "+z", -.06, -.42, 0, .012); modele("screwdrivers_02", "+z", "+y", -.45, -.39, 0, .016); modele("pliers", "-y", "+z", .175, -.300, 0, .010); modele("combination_wrench", "+z", "+y", .325, -.325, 0, .010); modele("adjustable_wrench", "+y", "+z", .545, -.345, 0, .020); modele("measuring_tape_01", "+x", "+z", .74, -.245, 0, .020)
    U, V_ = TEL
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


def coulisse(A, mat, fin=1.045):
    """tasseau rainuré vissé sous la place du téléphone : semelle, lèvre avant, butée à gauche ; → hauteur (v) du dessus de la semelle"""
    x0, yc, zc, pw, ph = A["panneau"]; b = Bois(88); u0 = TEL[0] - LT / 2 - .014; v = TEL[1] - HT / 2; L = fin - u0; y = yc - (u0 + fin) / 2
    b.piece((.026, L, .013), (x0 - .013, y, zc + v - .0065), 1, .0012); b.piece((.0055, L, .0125), (x0 - .02325, y, zc + v - .0005), 1, .0010); b.piece((.0255, .0125, .030), (x0 - .01275, yc - (u0 + .00625), zc + v + .0085), 2, .0016); o = b.objet("coulisse", mat)
    lai = laiton_("laiton_vis", (.74, .52, .22), (.30, .17, .06), (.18, .36))
    for u in (u0 + .045, u0 + .30, fin - .05): t = tour("vis", [(0, 1.0), (2.1, .9, .3), (3.0, .2, .3), (3.1, -1)], lai, 28); t.rotation_euler = (0, -math.pi / 2, 0); t.location = (x0 - .02605, yc - u, zc + v - .0062)
    return v
