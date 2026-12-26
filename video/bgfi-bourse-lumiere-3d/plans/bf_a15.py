"""A15 « Vingt-quatre hublots » : le flanc du navire de près, vingt-quatre cabines (une lampe, un tissu différent), en trois couches de lumière (ciel, lampes, étoile) à sept places de la caméra : image n° 1 + clé x 3 + couche.
bf_a15_ranger range les couches (lib/bf_a15/) ; bf_a15_fini.py allume les hublots un à un, passe l'éclat, ajoute la mer et ses reflets. Rien à recalculer pour changer un horaire."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bf_navire import *; import bf_navire as N, bf_a15_commun as C, bf_tissus as TI, bf_a14_ranger as G
from bl_gens import _lampe
s = reset(); vl = s.view_layers[0]; rng = np.random.default_rng(24)
w = hdri(C.CIEL["nom"], rot=C.rot_ciel(), strength=C.CIEL["force"], tint=C.CIEL["teinte"]); next(n for n in w.node_tree.nodes if n.type == "MAPPING").inputs["Scale"].default_value = (-1, 1, 1); fond = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); s.render.film_transparent = True
so = sun(tuple(-np.array(C.SOLEIL)), 1.0, tuple(K.BLANC), .5, "etoile"); NV = navire("flanc", nom=False, pays=True, hublots=False, lampes=False)
# ---------------------------------------------------------------- vingt-quatre trous dans la coque (la matière devient transparente dans chaque cercle)
m = bpy.data.materials["coque_navire"]; t = m.node_tree; out = next(n for n in t.nodes if n.type == "OUTPUT_MATERIAL"); ancien = out.inputs[0].links[0].from_socket; o = noeud(t, "ShaderNodeSeparateXYZ", {0: noeud(t, "ShaderNodeTexCoord").outputs["Object"]}); x0 = float(HUB_X[0]); pas = float(HUB_X[1] - HUB_X[0])
i_ = M_(t, "MINIMUM", M_(t, "MAXIMUM", M_(t, "ROUND", M_(t, "DIVIDE", M_(t, "SUBTRACT", o.outputs[0], x0), pas)), 0.0), 11.0); dx = M_(t, "SUBTRACT", M_(t, "SUBTRACT", o.outputs[0], x0), M_(t, "MULTIPLY", i_, pas)); dz = M_(t, "MINIMUM", M_(t, "ABSOLUTE", M_(t, "SUBTRACT", o.outputs[2], float(HUB_Z[0]))), M_(t, "ABSOLUTE", M_(t, "SUBTRACT", o.outputs[2], float(HUB_Z[1]))))
r = M_(t, "SQRT", M_(t, "ADD", M_(t, "MULTIPLY", dx, dx), M_(t, "MULTIPLY", dz, dz))); trou = M_(t, "MULTIPLY", M_(t, "LESS_THAN", r, HUB_R + .015), M_(t, "LESS_THAN", o.outputs[1], 0.0)); mx = t.nodes.new("ShaderNodeMixShader"); t.links.new(trou, mx.inputs[0]); t.links.new(ancien, mx.inputs[1]); t.links.new(noeud(t, "ShaderNodeBsdfTransparent").outputs[0], mx.inputs[2]); t.links.new(mx.outputs[0], out.inputs[0])
# ---------------------------------------------------------------- cercles d'acier peint, boulons, joint, verre
acier = material("cercle_acier", tuple(np.array(K.BLEU_LOGO) * .62), .34, 0, Coat_Weight=.3); boul = material("boulon", (.34, .33, .30), .38, .8); laiton = material("laiton_hublot", (.66, .45, .20), .24, 1.0); ve = vitre("verre_hublot", (.96, .985, .98), .10)
cercle = revol("cercle", [(HUB_R + .004, -.10), (HUB_R + .004, .030), (HUB_R + .012, .040), (HUB_R + .068, .040), (HUB_R + .080, .031), (HUB_R + .084, .0)], acier, 72, 32); lunette = revol("lunette", [(HUB_R - .036, -.02), (HUB_R - .036, .048), (HUB_R - .024, .062), (HUB_R + .002, .062), (HUB_R + .013, .050), (HUB_R + .015, .030)], laiton, 72, 32); verre = revol("verre", [(.0005, .020), (HUB_R - .030, .020)], ve, 48); boulons = tubes("boulons", [((math.cos(a) * (HUB_R + .043), math.sin(a) * (HUB_R + .043), .036), (math.cos(a) * (HUB_R + .043), math.sin(a) * (HUB_R + .043), .058), .0140) for a in np.arange(12) * math.tau / 12 + .13], boul, 6)
col = collection("hublot", [cercle, lunette, verre, boulons]); [s.collection.objects.unlink(q) for q in (cercle, lunette, verre, boulons) if q.name in s.collection.objects]
# ---------------------------------------------------------------- cabines : murs clairs, tablette de bois, tissu tendu derrière la lampe
murs = [material("cabine%d" % k, c, .8) for k, c in enumerate(((.62, .56, .44), (.50, .56, .48), (.60, .50, .40), (.48, .54, .58)))]; tab = pbr("tablette", "okoume_veneer", size=.8, coords="Object", normal=.5, tint=(.7, .55, .45))
def tissu():
    """une seule matière : l'atlas des vingt-quatre tissus, laisse passer un peu la lumière"""
    m = material("tissus", (1, 1, 1), .85, 0, Sheen_Weight=.25); t = m.node_tree; p = principled(m); u = t.nodes.new("ShaderNodeUVMap"); u.uv_map = "uv"; n = t.nodes.new("ShaderNodeTexImage"); n.image = bpy.data.images.load(TI.CH, check_existing=True); t.links.new(u.outputs[0], n.inputs[0]); t.links.new(n.outputs[0], p.inputs["Base Color"]); return m
mt = tissu(); ordre = rng.permutation(24); LUM = []; FEU = []; lan = _lampe("2k")
for i, (x, y, z) in enumerate(HUBLOTS):
    instance(col, (x, y, z), 0).rotation_euler = (math.pi / 2, rng.uniform(0, .5), 0); L, H_, P_ = .73, .76, 1.05; a, b, c, d = x - L, x + L, y + .03, y + P_
    mesh("cabine", [(a, c, z - H_), (b, c, z - H_), (b, c, z + H_), (a, c, z + H_), (a, d, z - H_), (b, d, z - H_), (b, d, z + H_), (a, d, z + H_)], [(4, 5, 6, 7), (0, 4, 7, 3), (1, 2, 6, 5), (0, 1, 5, 4), (3, 7, 6, 2)], murs[i % 4]); box("tablette", (2 * L, .30, .03), (x, y + .25, z - .345), tab, .006)
    # tissu : plis verticaux souples, un bord qui tombe librement
    nx, nz = 90, 12; U, W_ = np.meshgrid(np.linspace(0, 1, nx), np.linspace(0, 1, nz)); ph = rng.uniform(0, 6.28, 4); k = i % 3; larg = (1.36, 1.12, 1.20)[k]; dec = (0, -.10, .10)[k]; X = x + dec + (U - .5) * larg; Y = y + .62 + .030 * np.sin(U * 26 + ph[0]) + .020 * np.sin(U * 47 + ph[1] + W_ * 1.2) + .03 * np.sin(U * 9 + ph[2]) * (1 - W_); Z_ = z - .74 + W_ * 1.46; e = .56; o_ = mesh("tissu", np.stack([X, Y, Z_], -1).reshape(-1, 3).tolist(), [(j * nx + q, j * nx + q + 1, (j + 1) * nx + q + 1, (j + 1) * nx + q) for j in range(nz - 1) for q in range(nx - 1)], mt, True)
    ti = int(ordre[i]); r_, c_ = divmod(ti, TI.COLS); ju, jv = int(rng.integers(0, 44)), int(rng.integers(0, 6)); uv = o_.data.uv_layers.new(name="uv"); vi = np.empty(len(o_.data.loops), int); o_.data.loops.foreach_get("vertex_index", vi); co, li = vi % nx + ju, vi // nx + jv; q0 = vi.reshape(-1, 4).min(1).repeat(4); cu, cv = (q0 % nx + ju) // 44, (q0 // nx + jv) // 6; qu, qv = np.clip((co - cu * 44) / 44, .003, .997), np.clip((li - cv * 6) / 6, .003, .997); data = np.stack([(c_ + qu) / TI.COLS, 1 - (r_ + 1 - qv) / TI.RANGS], -1).reshape(-1); uv.data.foreach_set("uv", data.astype(np.float32))      # un carreau = 44 x 6 facettes : aucune facette à cheval sur deux carreaux
    lx = x + float(rng.uniform(-.12, .12)); ly = y + .25; lz = z - .330; instance(lan, (lx, ly, lz), float(rng.uniform(-.5, .5)), 1.5, "lanterne"); FEU.append((lx, ly, lz + .155)); q = lampe("POINT", (lx, ly, lz + .155), float(os.environ.get("WATTS", "7")), (1.0, .60, .26), "feu", .012); q.visible_glossy = False; LUM.append(q)
np.save(os.path.join(G.C.LIB, "hublots_feux.npy"), np.array(FEU)); next(n for n in m.node_tree.nodes if n.type == "BUMP").inputs["Distance"].default_value = 1.7      # tôle un peu plus gondolée, on la voit de près
EMI = [(n, n.inputs[1].default_value) for m in bpy.data.materials if m.node_tree for n in m.node_tree.nodes if n.type == "EMISSION"]
cam = camera(C.FOC / C.SUR); CL, NC = C.CLES, len(C.COUCHES)
def animate(f): c = C.camera_cle(max(0, min(f, len(CL) * NC) - 1) // NC); cam.location = tuple(np.array(c["matrix"])[:3, 3]); cam.rotation_quaternion = Quaternion((1, 0, 0), math.radians(90)); cam.data.shift_y = c["shift"][1]
def couche(sc, *_):
    k, q = divmod(sc.frame_current - 1, NC); c = C.COUCHES[q]; cam.data.shift_y = C.camera_cle(min(k, len(CL) - 1))["shift"][1]; fond.inputs[1].default_value = C.CIEL["force"] if c == "ciel" else 0.0; so.hide_render = c != "etoile"
    for l in LUM: l.hide_render = c != "lampes"
    for n, v in EMI: n.inputs[1].default_value = v if c == "lampes" else 0.0
bpy.app.handlers.frame_change_post.append(couche); vl.use_pass_diffuse_color = True
run("bf_a15", len(CL) * NC, animate, [cam], bounces=(6, 3, 3, 4, 10), passes=("position", "normal"))
