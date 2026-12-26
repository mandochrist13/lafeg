"""A03 : la rive, l'usine, la route, les logements, vus de l'eau. Blender ne calcule que la clarté de la nuit, les vitres allumées et la forme des choses ; les lampes, leurs lueurs sur les murs et leurs reflets sont ajoutés en finition (bf_a03_fini.py)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import b3d; from b3d import *; import numpy as np; import bf_commun as K; import bf_a03_commun as A; from bf_mer import mer; import bf_a18_arbres as AR
_c = b3d.cycles
def cycles(**k):
    _c(**k); vl = bpy.context.scene.view_layers[0]; vl.use_pass_normal = True; vl.use_pass_diffuse_color = True
b3d.cycles = cycles
s = reset(); rng = np.random.default_rng(12); NB = K.images("a03"); ch = np.array((1, .66, .34)); fr = np.array((.82, .93, 1.0)); relief, rive = A.relief, A.rive
# ---------------------------------------------------------------- vitres : couleur et heure d'allumage par face
def lumineuse(nom):
    m = bpy.data.materials.new(nom); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; N.clear(); c, h, t = N.new("ShaderNodeAttribute"), N.new("ShaderNodeAttribute"), N.new("ShaderNodeValue"); c.attribute_name, h.attribute_name = "coul", "heure"
    for f in (1, NB): t.outputs[0].default_value = K.temps("a03", f); t.outputs[0].keyframe_insert("default_value", frame=f)
    for fc in fcurves_of(nt): 
        for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
    r = N.new("ShaderNodeMath"); r.operation = "SUBTRACT"; L.new(t.outputs[0], r.inputs[0]); L.new(h.outputs["Fac"], r.inputs[1]); q = N.new("ShaderNodeMath"); q.operation = "MULTIPLY"; q.inputs[1].default_value = 8.0; L.new(r.outputs[0], q.inputs[0]); k = N.new("ShaderNodeClamp"); L.new(q.outputs[0], k.inputs[0])
    e, o = N.new("ShaderNodeEmission"), N.new("ShaderNodeOutputMaterial"); L.new(c.outputs["Color"], e.inputs[0]); L.new(k.outputs[0], e.inputs[1]); L.new(e.outputs[0], o.inputs[0]); m.cycles.emission_sampling = "NONE"; return m
def fcurves_of(nt):
    a = nt.animation_data.action
    try: return a.fcurves
    except AttributeError: return [fc for l in a.layers for st in l.strips for cb in st.channelbags for fc in cb.fcurves]
Q, C, H = [], [], []
def vitre(q, c, h): Q.append(q); C.append(c); H.append(h)
# ---------------------------------------------------------------- sol
yy = np.concatenate([np.linspace(-190, 720, 420), np.geomspace(724, 5200, 150)]); xx = np.concatenate([-np.geomspace(3200, 521, 60), np.linspace(-515, 1000, 480), np.geomspace(1006, 4200, 70)]); X, Y = np.meshgrid(xx, yy); Z = relief(X, Y); n, m_ = X.shape; idx = np.arange(n * m_).reshape(n, m_)
sol = pbr("terre", "dirt_aerial_03", 11.0, normal=1.0, rough=(.0, 1), tint=(.50, .54, .46), blend=.2); mesh("terre", np.c_[X.ravel(), Y.ravel(), Z.ravel()].tolist(), np.stack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], -1).reshape(-1, 4).tolist(), sol, True)
mer(lambda f: K.temps("a03", f), force=.55, vent=.6)
bet = material("beton", (.40, .39, .37), .8); asph = pbr("bitume", "clean_asphalt", 5.0, normal=.7, rough=(-.10, .90), tint=(.42, .43, .46)); acier = material("acier", (.30, .31, .33), .45, .8); bois = material("bois", (.30, .235, .17), .8)
# muret de bord de mer, par tronçons, et enrochement
for k in range(150):
    x = -470 + k * 8.2
    if x > 900 or abs(x + 180) < 4: continue
    y0, y1 = float(rive(x)) + 1.5, float(rive(x + 8.2)) + 1.5; o = box("muret", (math.hypot(8.2, y1 - y0) + .1, .5, 1.5), (x + 4.1, (y0 + y1) / 2, 1.05), bet); o.rotation_euler[2] = math.atan2(y1 - y0, 8.2)
# route : ruban posé sur la colline
def ruban(a, b, dz, mat):
    P, P2 = A.R + A.RN * a, A.R + A.RN * b; k = len(A.R); mesh("ruban", np.concatenate([np.c_[P, A.RZ + dz], np.c_[P2, A.RZ + dz]]).tolist(), [(i, i + 1, i + 1 + k, i + k) for i in range(k - 1)], mat, True)
ruban(-3.8, 3.8, .05, asph); blanc = material("ligne", (.75, .75, .72), .55); ruban(-.08, .08, .075, blanc); ruban(-4.4, -3.8, .16, bet); ruban(3.8, 4.4, .16, bet)
for a, b, z, i, c, h in A.MATS:
    p = A.R[i] + A.RN[i] * c * 5.0; box("mat", (.16, .16, 9.0), (p[0], p[1], z - 4.4), acier); q = box("crosse", (1.3, .08, .08), ((p[0] + a) / 2, (p[1] + b) / 2, z + .1), acier); q.rotation_euler[2] = math.atan2(b - p[1], a - p[0]); q.scale.x = 1.0
# ---------------------------------------------------------------- pontons et poteaux
def ponton(x, L, w=2.2):
    y0 = float(rive(x)) + 3; box("tablier", (w, L, .16), (x, y0 - L / 2, 1.55), bois)
    for k in range(int(L / 4) + 1):
        for c in (-1, 1): bpy.ops.mesh.primitive_cylinder_add(vertices=10, radius=.13, depth=4.6, location=(x + c * w * .45, y0 - k * 4 - .4, .35 + rng.uniform(0, .25))); bpy.context.object.data.materials.append(bois)
ponton(-180, 28.5)
for x, L in ((-268, 22), (-96, 26), (8, 34), (104, 24), (322, 30)): ponton(x, L)
# ---------------------------------------------------------------- usine : halle à toit en dents de scie, silos, cheminée
bard = pbr("bardage", "blue_metal_plate", 3.0, normal=.8, rough=(.1, .9), tint=(.95, .98, 1.0)); toit = material("toit", (.23, .24, .26), .6, .3); ux, uy, LX, LY, HU, z_ = A.UX, A.UY, A.UL, A.UP, A.UH, A.UZ; box("dalle", (LX + 130, LY + 90, 3), (ux - 22, uy - 8, z_ - 1.5), asph); box("halle", (LX, LY, HU), (ux, uy, z_ + HU / 2), bard); nb = 9; hu = lambda k: 17.42 + .035 * k
for k in range(nb):
    x0 = ux - LX / 2 + k * LX / nb; x1 = x0 + LX / nb; y0, y1 = uy - LY / 2, uy + LY / 2; z0, z1 = z_ + HU, z_ + HU + 5.6; mesh("scie", [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y1, z0), (x1, y1, z0), (x1, y1, z1)], [(0, 1, 2), (3, 5, 4), (0, 2, 5, 3)], toit)
    for j in range(4): xa = x0 + LX / nb * (.30 + .17 * j); xb = xa + LX / nb * .14; zt = z0 + (xa - x0) / (x1 - x0) * 5.6 - .55; vitre([(xa, y0 - .04, z0 + .25), (xb, y0 - .04, z0 + .25), (xb, y0 - .04, zt + .5), (xa, y0 - .04, zt)], ch * rng.uniform(1.6, 3.0), hu(k))
    vitre([(x0 + .8, y0 - .05, z_ + 8.4), (x1 - .8, y0 - .05, z_ + 8.4), (x1 - .8, y0 - .05, z_ + 11.0), (x0 + .8, y0 - .05, z_ + 11.0)], ch * rng.uniform(1.3, 2.6), hu(k)); xa, xb = x0 + 3.0, x1 - 3.0; ouvert = k in (1, 2, 5, 7); vitre([(xa, y0 - .05, z_ + .2), (xb, y0 - .05, z_ + .2), (xb, y0 - .05, z_ + 6.2), (xa, y0 - .05, z_ + 6.2)], ch * (3.2 if ouvert else .10), hu(k) + .05)
met = material("silo", (.62, .63, .64), .34, .9)
for k in range(4): bpy.ops.mesh.primitive_cylinder_add(vertices=72, radius=5.4, depth=25, location=(ux - LX / 2 - 9 - k * 11.6, uy + 2, z_ + 12.5)); o = bpy.context.object; o.data.materials.append(met); o.data.polygons.foreach_set("use_smooth", [len(p.vertices) == 4 for p in o.data.polygons]); bpy.ops.mesh.primitive_cone_add(vertices=72, radius1=5.6, radius2=.8, depth=3.2, location=(ux - LX / 2 - 9 - k * 11.6, uy + 2, z_ + 26.6)); bpy.context.object.data.materials.append(met)
bpy.ops.mesh.primitive_cone_add(vertices=64, radius1=2.7, radius2=1.75, depth=46, location=(ux + 34, uy + LY / 2 + 12, z_ + 23)); bpy.context.object.data.materials.append(bet)
for (x, y, z) in A.PROJ: box("mat", (.28, .28, z - z_), (x, y, (z + z_) / 2), acier)
# ---------------------------------------------------------------- logements et maisons
crepi = [pbr("crepi%d" % k, "concrete_slab_wall", 6.0, normal=.3, rough=(.2, .8), tint=c, blend=.2) for k, c in enumerate(((.95, .88, .74), (.90, .91, .92), (.86, .70, .58), (.72, .82, .84)))]; tole = [material("tole%d" % k, c, .5, .5) for k, c in enumerate(((.30, .13, .09), (.26, .30, .33), (.12, .22, .30)))]
def teinte():
    u = rng.random(); return np.array((1, .60, .27)) * rng.gamma(2.4, .50) if u < .76 else np.array((1, .84, .62)) * rng.gamma(2.2, .46) if u < .95 else np.array((.45, .65, 1)) * rng.uniform(.3, .8)
def immeuble(x, y, a, n, et, prof=13.):
    z = float(relief(x, y)) - .6; L = n * 5.2; h = et * 3.05 + .9; o = box("immeuble", (L, prof, h + 6), (x, y, z + h / 2 - 3), crepi[int(rng.integers(4))]); o.rotation_euler[2] = a; c, s_ = math.cos(a), math.sin(a); W = lambda u, v, w: (x + u * c - v * s_, y + u * s_ + v * c, z + w); box("acro", (L + .5, prof + .5, .35), (x, y, z + h + .17), bet).rotation_euler[2] = a; d = y - float(rive(x))
    for e in range(et):
        for k in range(n):
            u0 = -L / 2 + k * 5.2; v = -(prof / 2 + .03); z0 = .9 + e * 3.05
            if rng.random() < .80: b = box("balcon", (4.2, 1.2, .14), W(u0 + 2.6, -(prof / 2 + .6), z0 - .02), bet); b.rotation_euler[2] = a; b = box("garde", (4.2, .07, .85), W(u0 + 2.6, -(prof / 2 + 1.18), z0 + .45), bet); b.rotation_euler[2] = a
            for w0, w1, zb, zh in ((.7, 2.2, .1, 2.2), (3.0, 4.4, .9, 2.2)):
                if rng.random() < .66: vitre([W(u0 + w0, v, z0 + zb), W(u0 + w1, v, z0 + zb), W(u0 + w1, v, z0 + zh), W(u0 + w0, v, z0 + zh)], teinte() * 1.5, 18.52 + .45 * np.clip((d - 200) / 220, 0, 1) + rng.uniform(0, .32))
def maison(x, y, a, L, l, h, he):
    z = float(relief(x, y)); c, s_ = math.cos(a), math.sin(a); W = lambda u, v, w: (x + u * c - v * s_, y + u * s_ + v * c, z + w); o = box("maison", (L, l, h + 2.6), (x, y, z + h / 2 - 1.3), crepi[int(rng.integers(4))]); o.rotation_euler[2] = a; k = 1.35; mesh("toit", [W(-L / 2 - .7, -l / 2 - 1.9, h - .45), W(L / 2 + .7, -l / 2 - 1.9, h - .45), W(L / 2 + .7, 0, h + k), W(-L / 2 - .7, 0, h + k), W(-L / 2 - .7, l / 2 + .8, h - .1), W(L / 2 + .7, l / 2 + .8, h - .1)], [(0, 1, 2, 3), (3, 2, 5, 4)], tole[int(rng.integers(3))]); mesh("pignon", [W(-L / 2, -l / 2, h), W(-L / 2, l / 2, h), W(-L / 2, 0, h + k - .1), W(L / 2, -l / 2, h), W(L / 2, l / 2, h), W(L / 2, 0, h + k - .1)], [(0, 1, 2), (3, 5, 4)], crepi[1])
    for u in (-L / 2 - .4, -L / 6, L / 6, L / 2 + .4): b = box("poteau", (.13, .13, h - .4), W(u, -l / 2 - 1.75, (h - .4) / 2), bois); b.rotation_euler[2] = a
    for i, u in enumerate(np.arange(-L / 2 + 1.2, L / 2 - 1.2, 2.5)):
        if rng.random() < .55: porte = i == 1; vitre([W(u, -l / 2 - .03, .05 if porte else 1.0), W(u + 1.1, -l / 2 - .03, .05 if porte else 1.0), W(u + 1.1, -l / 2 - .03, 2.15), W(u, -l / 2 - .03, 2.15)], teinte() * .8, he + rng.uniform(0, .5))
for m, he in zip(A.MAISONS, A.HEURE_MAISON):
    j = len(C); maison(*m, he)
    if he < 0: C[j:] = [c * .10 for c in C[j:]]                                                        # la maison de la lampe seule : à peine une lueur, il n'y a qu'UN point de lumière
for i in A.IMMEUBLES: immeuble(*i)
# lointain : quartiers au pied des collines, un peu avant la fin
for _ in range(34):
    cx, cy, a_, n_ = rng.uniform(-500, 1700), rng.uniform(760, 1900), rng.uniform(0, 3.14), int(rng.integers(12, 46))
    for j in range(n_):
        r_, v_ = rng.normal(0, 95), rng.normal(0, 22); x, y = cx + r_ * math.cos(a_) - v_ * math.sin(a_), cy + (r_ * math.sin(a_) + v_ * math.cos(a_)) * .8
        if y < 700: continue
        z = float(relief(x, y)) + rng.uniform(2, 7); t_ = y / 900 * rng.uniform(.16, .30); vitre([(x - t_, y, z), (x + t_, y, z), (x + t_, y, z + t_ * 1.6), (x - t_, y, z + t_ * 1.6)], (np.array((1, .60, .28)) if rng.random() < .8 else np.array((.9, .95, 1))) * rng.gamma(1.6, 4), 16.4 + (cx + 500) / 1100 + rng.uniform(0, .9))
o = link(quads("vitres", np.asarray(Q, float), lumineuse("vitres"))); me = o.data; a = me.color_attributes.new("coul", "FLOAT_COLOR", "CORNER"); a.data.foreach_set("color", np.repeat(np.c_[np.array(C), np.ones(len(C))], 4, 0).astype(np.float32).ravel()); b = me.attributes.new("heure", "FLOAT", "FACE"); b.data.foreach_set("value", np.asarray(H, np.float32)); o.visible_shadow = o.visible_diffuse = False
# ---------------------------------------------------------------- végétation
g = np.random.default_rng(9); pts, pal = [], []
for _ in range(12000):
    x = g.uniform(-520, 1000); d = 8 + 640 * g.random() ** 1.5; y = float(rive(x)) + d
    if len(pts) < 620 and A._libre(x, y, 4.5, A.OCC) and all((x - a) ** 2 + (y - b) ** 2 > 45 for a, b, _ in pts[-70:]): pts.append((x, y, float(relief(x, y)) - .2))
for _ in range(4000):
    x = g.uniform(-470, 860); y = float(rive(x)) + g.uniform(4.5, 34)
    if len(pal) < 88 and np.min(np.linalg.norm(A.R - (x, y), axis=1)) > 9 and all((x - a) ** 2 + (y - b) ** 2 > (c * .62) ** 2 for a, b, c in A.OCC) and all((x - a) ** 2 + (y - b) ** 2 > 16 for a, b, _ in pal): pal.append((x, y, float(relief(x, y)) - .1))
MOD = ph_model("jacaranda_tree", "2k"); TR = [o for o in MOD.values() if o.type == "MESH" and o.name.startswith("jacaranda_tree_LOD1")]; pts = np.array(pts); pal = np.array(pal)
scatter("arbres", TR, pts, np.c_[np.zeros((len(pts), 2)), g.uniform(0, 6.28, len(pts))], g.uniform(.45, 1.0, len(pts)))
fo, k_ = [], 0
while len(fo) < 5200 and k_ < 60000:
    k_ += 1; y = 520 + 2100 * g.random() ** .8; x = g.uniform(-.75, 1.05) * (y + 440) + 30
    if relief(x, y) > 14 and np.min(np.linalg.norm(A.R[::12] - (x, y), axis=1)) > 13 and all(np.min(np.linalg.norm(A.R[::12] - (x, y + e), axis=1)) > 11 for e in (22, 40, 58)): fo.append((x, y, float(relief(x, y)) - 1.0))
fo = np.array(fo); scatter("foret", TR, fo, np.c_[np.zeros((len(fo), 2)), g.uniform(0, 6.28, len(fo))], g.uniform(.9, 1.9, len(fo)))
CO = [AR.palmier("coco%d" % i, 60 + i, h, n, lg, pe) for i, (h, n, lg, pe) in enumerate([(12.4, 27, (4.3, 5.2), (-1.0, -1.3)), (9.2, 25, (4.0, 4.9), (1.2, -.6)), (13.2, 28, (4.4, 5.3), (-1.8, -.4)), (10.6, 26, (4.2, 5.0), (.6, -1.6))])]
scatter("cocotiers", CO, pal, np.c_[np.zeros((len(pal), 2)), g.uniform(-.7, .7, len(pal))], g.uniform(.72, 1.12, len(pal)))
# ---------------------------------------------------------------- le phare, au bout de la baie
px, py = A.PHARE; blc = material("phare", (.80, .80, .77), .6); zb = float(relief(px, py)); bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=4.0, radius2=2.6, depth=A.HF - 3 - zb, location=(px, py, (A.HF - 3 + zb) / 2)); o = bpy.context.object; o.data.materials.append(blc); bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=3.6, depth=.6, location=(px, py, A.HF - 2.9)); bpy.context.object.data.materials.append(blc); bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=2.5, radius2=.2, depth=2.0, location=(px, py, A.HF + 3.0)); bpy.context.object.data.materials.append(acier); box("maison du phare", (20, 9, 5), (px - 13, py + 3, zb + 2.0), blc)
# ---------------------------------------------------------------- nuit
w = bpy.data.worlds.new("nuit"); s.world = w; w.use_nodes = True; nt = w.node_tree; bg = next(n for n in nt.nodes if n.type == "BACKGROUND"); ge, sp, mr, mx = nt.nodes.new("ShaderNodeNewGeometry"), nt.nodes.new("ShaderNodeSeparateXYZ"), nt.nodes.new("ShaderNodeMapRange"), nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
nt.links.new(ge.outputs["Incoming"], sp.inputs[0]); mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value, mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = 0.0, -.55, 1.0, 0.0; mr.interpolation_type = "SMOOTHERSTEP"; nt.links.new(sp.outputs["Z"], mr.inputs["Value"]); mx.inputs[6].default_value = (*(K.NUIT * .62), 1); mx.inputs[7].default_value = (*(K.NUIT * np.array((1.5, 1.35, 1.15))), 1); nt.links.new(mr.outputs[0], mx.inputs[0]); nt.links.new(mx.outputs[2], bg.inputs[0]); bg.inputs[1].default_value = K.NUIT_FORCE
sun((.55, -.45, .52), .10, (.62, .78, 1.0), 1.0)
print("INFO vitres", len(Q), "arbres", len(pts), "cocotiers", len(pal), "maisons", len(A.MAISONS), "immeubles", len(A.IMMEUBLES))
cam = camera(A.FOC)
def animate(f): p, c, foc = A.camera(K.temps("a03", f)); aim(cam, tuple(p), tuple(c), foc)
run("bf_a03", NB, animate, [cam], bounces=(3, 1, 2, 2, 8))
