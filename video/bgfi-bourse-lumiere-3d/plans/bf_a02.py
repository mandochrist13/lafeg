"""A02 « Le fanal au nœud bleu » (5,75 → 9,75 s, 96 images). Voix : « Chaque épargne est une lumière. »
Le fanal (bf_fanal.py) pend à une crosse de fer, au bout d'un ponton ; plaque de laiton « ÉPARGNE » vissée au pieu ; derrière, floue, une famille assise sur le seuil de sa maison éclairée ; à gauche la mer (bf_mer) et, en finition, l'étoile et son reflet.
Repère : z = 0 à la surface de l'eau ; le platelage est à D ; la caméra à D + 1,30 regarde vers +Y ; la mer à gauche, la terre à droite. Horloge : K.temps("a02", f)."""
import sys, os
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")]
from b3d import *
import numpy as np, bf_commun as K
from bf_fanal import *
from bf_mer import mer
D = .50; ACC = Vector((-.206, 0., D + 1.455)); BF = LIB + "/bf/"; ELEC = (1., .74, .44)                     # ACC : point d'accroche du fanal (haut de l'anse)
HP = 1.294; PX, PY = 0.0, .118                                                                                             # axe du pieu, plan de sa face avant
W_F = float(os.environ.get("W", "4.2")); MOR = os.environ.get("MORCEAU", "tout")
s = reset(); s.render.film_transparent = True; rng = np.random.default_rng(7)


def image16(nom, donnee=True): i = bpy.data.images.load(BF + nom, check_existing=True); i.colorspace_settings.name = "Non-Color" if donnee else "sRGB"; return i


# ------------------------------------------------------------------ le pieu
def pieu(l=.24, h0=-1.2, h1=HP):
    """pieu équarri : arêtes usées, fentes et cernes en vrai relief (carte a02_bois_h), fin du grain en bosselage"""
    m = material("pieu", (.3, .27, .22), .82); q = N_(m); uv = q.uv(); c = q.n("ShaderNodeTexImage", dict(image=image16("a02_bois_c.png", False))); h = q.n("ShaderNodeTexImage", dict(image=image16("a02_bois_h.png"))); q.L(uv, c.inputs[0]); q.L(uv, h.inputs[0]); q.met(q.p.inputs["Base Color"], q.mel(1., c.outputs[0], (1.12, 1.03, .92), "MULTIPLY")); q.met(q.p.inputs["Roughness"], q.rampe(h.outputs[0], .25, .75, .95, .66)); b = q.n("ShaderNodeBump", Height=h.outputs[0], Strength=.85, Distance=.0042); q.L(b.outputs[0], q.p.inputs["Normal"]); q.p.inputs["Specular IOR Level"].default_value = .30
    im = image16("a02_bois_h.png"); w, hh = im.size; a = np.empty(w * hh * 4, np.float32); im.pixels.foreach_get(a); H = a.reshape(hh, w, 4)[..., 0]
    n, m_ = 420, 330; t = np.linspace(0, math.tau, n + 1); e = 9.; c_, s_ = np.cos(t), np.sin(t); r = (np.abs(c_) ** e + np.abs(s_) ** e) ** (-1 / e); X0 = np.stack([r * c_, r * s_], 1) * l / 2; no = np.stack([np.sign(c_) * np.abs(c_ * r) ** (e - 1), np.sign(s_) * np.abs(s_ * r) ** (e - 1)], 1); no /= np.linalg.norm(no, axis=1, keepdims=True); pe = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X0, axis=0), axis=1))]; i0 = int(np.argmin(np.abs(t - math.pi * 1.25))); u = (pe - pe[i0]) / l
    z = np.r_[np.linspace(h0, .95, 24)[:-1], np.linspace(.95, h1, m_)]; v = (z - .93) / .48; g = np.random.default_rng(3); U, V_ = np.meshgrid(u, v); hi = H[((V_ % 1) * (hh - 1)).astype(int), ((U % 1) * (w - 1)).astype(int)]; ch = np.exp(-((h1 - z) / .010) ** 1.5)[:, None] * .010 + np.exp(-((h1 - z) / .05))[:, None] * .0025 * np.sin(u[None] * 23 + 2); arr = (hi - .62) * .0050 - ch - (.0035 * np.clip(np.sin(z[:, None] * 47 + u[None] * 9), 0, 1) ** 3) * (np.abs(no[None, :, 0] * no[None, :, 1]) > .2)
    P = np.stack([X0[None, :, 0] + no[None, :, 0] * arr, X0[None, :, 1] + no[None, :, 1] * arr, np.repeat(z[:, None], n + 1, 1)], -1); P[:, -1] = P[:, 0]; pc = Piece(); N = normales(P); N *= np.sign((N[..., :2] * no[None]).sum(-1, keepdims=True)) + 1e-9; pc.plus(P, N, np.stack([U, V_], -1), 0, 0); o = link(bpy.data.objects.new("pieu", pc.maille("pieu", m))); o.location = (PX, PY + l / 2, D)
    k = np.linspace(0, 1, 26)[:, None, None]; T = P[-1][None] * (1 - k) * (1, 1, 0) + np.array([0, 0, 1.]) * (h1 + .0012 * np.sin(k * 60) * (1 - k) - .004 * (np.abs(np.sin(t * 3.5 + 1))[None, :, None] ** 40) * np.sin(k * math.pi)); pc = Piece(); pc.plus(T, normales(T) * -1, np.stack([T[..., 0] / l, T[..., 1] / l], -1), 0, 0); o2 = link(bpy.data.objects.new("bout", pc.maille("bout", material("bout", (.16, .135, .105), .9)))); o2.location = o.location; return o


# ------------------------------------------------------------------ la plaque et ses vis
def plaque_mot(z=1.217):
    m = material("laiton_plaque", (.80, .53, .20), .3, 1.0); q = N_(m); uv = q.uv(); h, u = (q.n("ShaderNodeTexImage", dict(image=image16(n))) for n in ("a02_plaque_h.png", "a02_plaque_u.png")); q.L(uv, h.inputs[0]); q.L(uv, u.inputs[0]); se = q.n("ShaderNodeSeparateColor", _0=u.outputs[0]); fo, cr, ta = se.outputs; ob = q.n("ShaderNodeTexCoord").outputs["Object"]; g = q.bruit(ob, 60, 4., .6)
    c = q.mel(q.rampe(g, .35, .68), (.84, .575, .235), (.66, .40, .130)); c = q.mel(q.f("MULTIPLY", ta, .55), c, (.40, .225, .075)); c = q.mel(q.f("MULTIPLY", cr, .85), c, (.085, .045, .020)); c = q.mel(fo, c, (.012, .010, .009)); q.met(q.p.inputs["Base Color"], c); q.met(q.p.inputs["Metallic"], q.f("SUBTRACT", 1., q.f("MAXIMUM", fo, q.f("MULTIPLY", cr, .5)))); q.met(q.p.inputs["Roughness"], q.f("ADD", q.f("ADD", .34, q.f("MULTIPLY", ta, .14)), q.f("ADD", q.f("MULTIPLY", cr, .2), q.f("MULTIPLY", fo, .25)))); q.p.inputs["Anisotropic"].default_value = .75; q.met(q.p.inputs["Tangent"], q.n("ShaderNodeCombineXYZ", _0=1., _1=0., _2=0.).outputs[0])
    b = q.n("ShaderNodeBump", Height=h.outputs[0], Strength=1., Distance=.00085); q.L(b.outputs[0], q.p.inputs["Normal"]); L, H, E, bi, ra = .214, .060, .0034, .0009, .0035; pc = Piece(); C = []
    for cx, cy, a0 in ((L / 2 - ra, H / 2 - ra, 0), (-L / 2 + ra, H / 2 - ra, 90), (-L / 2 + ra, -H / 2 + ra, 180), (L / 2 - ra, -H / 2 + ra, 270)): C += [(cx + ra * math.cos(math.radians(a0 + k * 15)), cy + ra * math.sin(math.radians(a0 + k * 15))) for k in range(7)]
    M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2] = (1, 0, 0), (0, 0, 1), (0, -1, 0); plaque(pc, C, E, bi, M, 4); pc.U = [(U_ / (L, H)) + .5 for U_ in pc.U]; o = link(bpy.data.objects.new("plaque", pc.maille("plaque", m))); o.location = (PX, PY - .0004, D + z); lv = laiton("laiton_vis", True); pv = Piece()
    for sx in (-1, 1):
        for sz in (-1, 1):
            a = math.radians((38, -52, 12, 77)[(sx > 0) * 2 + (sz > 0)]); R = np.eye(4); ca, sa = math.cos(a), math.sin(a); R[:3, 0], R[:3, 1], R[:3, 2], R[:3, 3] = (ca, 0, sa), (-sa, 0, ca), (0, -1, 0), (sx * (L / 2 - .009), -E + .0002, sz * (H / 2 - .009)); r = .0033; n = 25; x = np.linspace(-r, r, n); X, Y = np.meshgrid(x, x, indexing="xy"); k = np.maximum(np.abs(X), np.abs(Y)) / np.maximum(np.hypot(X, Y), 1e-9); X, Y = X * k, Y * k; rr = np.hypot(X, Y); Z = .0016 * np.sqrt(np.clip(1 - (rr / r) ** 2 * .96, 0, 1)); f_ = np.abs(Y) < .00042; Z = np.where(f_ & (rr < r * .97), np.minimum(Z, .0005), Z); V = np.stack([X, Y, Z], -1); pv.plus(V, -normales(V), np.stack([X, Y], -1), .25 + .8 * ((rr / r) > .7).ravel() * .3, (1.1 * f_).ravel(), R)
    v = link(bpy.data.objects.new("vis", pv.maille("vis", lv))); v.location = o.location; return o


# ------------------------------------------------------------------ la crosse de fer et son crochet
def crosse():
    m = material("fer", (.030, .026, .024), .55, .75); q = N_(m); ob = q.n("ShaderNodeTexCoord").outputs["Object"]; g, f_ = q.bruit(ob, 55, 5., .65), q.bruit(ob, 420, 3.); q.met(q.p.inputs["Base Color"], q.mel(q.rampe(g, .48, .68), (.034, .029, .027), (.115, .050, .022))); q.met(q.p.inputs["Metallic"], q.rampe(g, .5, .66, .85, .1)); q.met(q.p.inputs["Roughness"], q.rampe(g, .42, .66, .40, .85)); b = q.n("ShaderNodeBump", Height=q.f("ADD", q.f("MULTIPLY", g, .0011), q.f("MULTIPLY", f_, .0004)), Strength=.8, Distance=1.); q.L(b.outputs[0], q.p.inputs["Normal"]); pc = Piece()
    A = np.array([PX + .052, PY + .085, D + HP - .03]); z1 = ACC.z + .058; T = np.array([ACC.x, ACC.y, z1]); H = [A, A + (0, 0, .10), A + (-.004, -.002, .19)]; d = T - A; d[2] = 0; L = np.linalg.norm(d); d /= L
    for a in np.linspace(12, 168, 12): H.append(np.array([*(A + d * (L / 2 - L / 2 * math.cos(math.radians(a))))[:2], z1 - .006 + .046 * math.sin(math.radians(a)) ** .9 - .02 * (1 - a / 168)]))
    r = .0085; c = np.array([T[0], T[1], z1 - .0035]) ; e = np.array([d[0], d[1], 0]); H += [c + e * (r * math.sin(a)) * 1.0 + np.array([0, 0, r * math.cos(a)]) for a in np.radians(np.arange(20, 330, 28))]; H = np.array(H); k = np.r_[0, np.cumsum(np.linalg.norm(np.diff(H, axis=0), axis=1))]; t = np.linspace(0, k[-1], 260); P = np.stack([np.interp(t, k, H[:, j]) for j in range(3)], 1)
    for _ in range(14): P[1:-1] = P[1:-1] * .5 + (P[:-2] + P[2:]) * .25
    ra = np.interp(t, [0, k[-1] * .80, k[-1]], [.0062, .0054, .0036]) * (1 + .03 * np.sin(t * 210) * np.sin(t * 57)); tube(pc, P, ra, 18, ar=0)
    za, zb = c[2] - r, ACC.z - .0023; w = .0019; mi = (za + zb) / 2; S = [np.array([0, .0065 * math.sin(a), za + .0052 - .0052 * math.cos(a) - .0018]) for a in np.radians(np.arange(-150, 60, 15))] + [np.array([0, -.0065 * math.sin(a), zb - .0052 + .0052 * math.cos(a) + .0018]) for a in np.radians(np.arange(-60, 150, 15))]; S = np.array(S) + np.array([ACC.x, ACC.y, 0]); tube(pc, S, w, 10, ar=0)
    tour(pc, [(.0062, .0), (.017, .0, .001), (.017, .004, .0015), (.0085, .0055, .001), (.0062, .012)], 40, 2, M=np.array([[1, 0, 0, A[0]], [0, 1, 0, A[1]], [0, 0, 1, D + HP - .0015], [0, 0, 0, 1.]])); return link(bpy.data.objects.new("crosse", pc.maille("crosse", m)))


# ------------------------------------------------------------------ la maison, la cour, le ponton (toujours flous : les grandes formes suffisent)
YM = 12.2; SOL = D + .06; PL = SOL + .34                                                                        # façade, sol de la cour, plancher
def emet(nom, c, e): m = bpy.data.materials.new(nom); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); q = t.nodes.new("ShaderNodeEmission"); q.inputs[0].default_value = (*c, 1); q.inputs[1].default_value = e; o_ = t.nodes.new("ShaderNodeOutputMaterial"); t.links.new(q.outputs[0], o_.inputs[0]); return m
def maison():
    mur = pbr("enduit", "concrete_slab_wall", 3.2, normal=.6, rough=(.1, .9), tint=(1.75, 1.60, 1.32), blend=.1); bas = material("soubassement", (.045, .115, .20), .6); bois = material("bois_maison", (.16, .085, .040), .55); volet = material("volet", (.035, .13, .235), .5); ciment = material("ciment", (.34, .31, .27), .8); tole = material("tole", (.20, .19, .18), .42, .6); inte = material("interieur", (.78, .60, .38), .8); sb = pbr("cour", "dirt_aerial_02", 5., normal=.8, tint=(1.25, 1.02, .78))
    x0, x1, h = .35, 7.2, 2.62; px, pw, ph = 1.80, .94, 2.06; fx, fw, f0, f1 = 3.42, 1.02, .92, 2.02                # porte (centre), fenêtre (centre)
    def pan(n, a, b, z0, z1, m=mur, y=YM, e=.16): return box(n, (b - a, e, z1 - z0), ((a + b) / 2, y + e / 2, PL + (z0 + z1) / 2), m)
    pan("m1", x0, px - pw / 2, -.34, h); pan("m2", px - pw / 2, px + pw / 2, ph, h); pan("m3", px + pw / 2, fx - fw / 2, -.34, h); pan("m4", fx - fw / 2, fx + fw / 2, -.34, f0); pan("m5", fx - fw / 2, fx + fw / 2, f1, h); pan("m6", fx + fw / 2, x1, -.34, h); box("pignon", (.16, 5, h + .34), (x0 + .08, YM + 2.6, PL + h / 2 - .17), mur)
    for a, b in ((x0 - .012, px - pw / 2 - .07), (px + pw / 2 + .07, x1)): pan("b", a, b, -.34, .52, bas, YM - .014, .014)
    for dx in (-1, 1): pan("cp", px + dx * (pw / 2 + .035) - .035, px + dx * (pw / 2 + .035) + .035, 0, ph + .07, bois, YM - .03, .2); pan("cf", fx + dx * (fw / 2 + .03) - .03, fx + dx * (fw / 2 + .03) + .03, f0 - .06, f1 + .06, bois, YM - .03, .1)
    pan("lp", px - pw / 2, px + pw / 2, ph, ph + .07, bois, YM - .03, .2); pan("lf", fx - fw / 2, fx + fw / 2, f1, f1 + .06, bois, YM - .03, .1); pan("sf", fx - fw / 2 - .1, fx + fw / 2 + .1, f0 - .07, f0, ciment, YM - .09, .16); pan("cr", fx - .015, fx + .015, f0, f1, bois, YM + .02, .03); pan("ct", fx - fw / 2, fx + fw / 2, (f0 + f1) / 2 + .12, (f0 + f1) / 2 + .15, bois, YM + .02, .03)
    for dx in (-1, 1): v = pan("volet", -.26, .26, f0 - .02, f1 + .02, volet, 0, .035); v.location = (fx + dx * (fw / 2 + .30), YM - .05, v.location.z); v.rotation_euler[2] = dx * .10
    box("piece", (4.6, 3.4, .04), (2.6, YM + 1.9, PL - .02), material("carreaux", (.42, .30, .20), .35)); pf = pan("fondp", .5, 5, 0, h, inte, YM + 3.4, .05); box("cloison", (.05, 3.3, h), (4.9, YM + 1.8, PL + h / 2), inte); box("cloison2", (.05, 3.3, h), (.55, YM + 1.8, PL + h / 2), inte); box("plafond", (4.6, 3.4, .04), (2.6, YM + 1.9, PL + h), inte); box("buffet", (1.1, .42, .86), (1.62, YM + 3.1, PL + .43), bois); box("cadre", (.62, .03, .46), (1.95, YM + 3.36, PL + 1.52), material("cadre", (.10, .22, .34), .5)); box("etagere", (.9, .3, .05), (3.45, YM + 3.2, PL + 1.45), bois)
    rid = material("rideau", (.70, .62, .50), .9); X = np.linspace(-.5, .5, 60); q = [((fx - .32 + .40 * x, YM + .22 + .025 * math.sin(x * 60), PL + z)) for z in (f0 - .1, f1 + .04) for x in X]; mesh("rideau", q, [(i, i + 1, i + 61, i + 60) for i in range(59)], rid, True)
    box("seuil", (2.7, .46, .34), (px + .32, YM - .23, SOL + .17), ciment, .02); box("dalle", (3.6, 1.1, .03), (px + .32, YM - .95, SOL + .012), ciment, .01)
    n = 180; a = np.linspace(x0 - .5, x1 + .5, n); z = .022 * np.sin(a * math.tau / .076); mesh("toit", [(x, y, zz + dz) for y, zz in ((YM - 1.35, PL + 2.36), (YM + 2.6, PL + 3.75)) for x, dz in zip(a, z)], [(i, i + 1, i + n + 1, i + n) for i in range(n - 1)], tole, True); box("rive", (x1 - x0 + 1, .035, .13), ((x0 + x1) / 2, YM - 1.33, PL + 2.29), bois)
    for x in (x0 - .2, 5.2): box("poteau", (.09, .09, 2.32), (x, YM - 1.2, SOL + 1.32), bois, .01)
    # électricité : une ampoule au-dessus du seuil, une au plafond de la pièce, une lampe dans la chambre
    ab = material("tole_emaillee", (.75, .74, .70), .35); L = []
    def lampe(n, p, w, r, c=ELEC, vue=True):
        l = bpy.data.lights.new(n, "POINT"); l.energy, l.color, l.shadow_soft_size = w, c, r; o = link(bpy.data.objects.new(n, l)); o.location = p; o.visible_camera = False; L.append(o)
        if vue: b = mesh_boule(n + "_b", p, r, emet(n + "_e", c, w / (4 * math.pi ** 2 * r * r) * .55)); b.visible_shadow = b.visible_diffuse = False
        return o
    yl = YM - .85; lampe("seuil", (2.66, yl, PL + 1.98), 46, .045); box("abat", (.30, .30, .02), (2.66, yl, PL + 2.06), ab); box("fil", (.012, .012, .40), (2.66, yl, PL + 2.26), bois); lampe("piece", (2.0, YM + 1.7, PL + 2.25), 60, .06); return L
def mesh_boule(nom, p, r, m):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=r, location=p); o = bpy.context.object; o.name = nom; o.data.materials.append(m); o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons)); return o
def terre():
    """cour de sable et rive basse ; ponton de planches"""
    sable = pbr("sable", "dirt_aerial_02", 4., normal=.8, tint=(1.3, 1.06, .80), blend=.1); g = np.random.default_rng(5); n, m = 90, 60; X = np.linspace(0, 1, n); Y = np.linspace(0, 1, m); V = []
    for v in Y:
        y = 8.6 + 60 * v ** 1.8; bord = -.55 - .030 * (y - 8.6) ** 1.35 + .10 * math.sin(y * 1.3)
        for u in X: x = bord - .8 + 34 * u ** 1.6; d = x - bord; z = SOL - .02 + .018 * math.sin(x * 3.1 + y * 2) * math.sin(y * 2.3) if d > 0 else SOL; k = min(1, max(-.4, (d + .1) / 1.0)); V.append((x, y, -.35 + (z + .35) * (k * (2 - k) if k > 0 else k)))
    mesh("cour", V, [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(m - 1) for i in range(n - 1)], sable, True); pl = pbr("planches", "weathered_planks", 1.6, normal=1., tint=(1.5, 1.4, 1.25), blend=.1); mod = box("planche", (1.55, .138, .042), (0, 0, 0), pl, .005); P = []
    ys = np.arange(.42, 9.4, .150); scatter("ponton", [mod], np.stack([.62 + .035 * (ys - .4) + g.normal(0, .012, len(ys)), ys, np.full(len(ys), D - .021)], 1), np.c_[g.normal(0, .004, (len(ys), 2)), g.normal(0, .008, len(ys))]); mod.hide_render = True
    for y in np.arange(2.2, 9., 2.1):
        for x in (-.12, 1.42): box("pilot", (.13, .13, 1.6), (x + .035 * y, y, D - .72), pl, .012)


# ------------------------------------------------------------------ la famille sur le seuil
def famille():
    """père, enfant, mère assis sur le seuil : lib/bf/a02_g_*.npz (bf_a02_gens.py) ; à défaut, les silhouettes assises de n9a"""
    m = material("gens", (.5, .5, .5), .75); q = N_(m); q.met(q.p.inputs["Base Color"], q.att("c").outputs["Color"]); q.p.inputs["Specular IOR Level"].default_value = .3; base = PL
    if os.path.exists(BF + "a02_g_pere.npz"):
        for nom, p, rz in (("pere", (1.36, YM - .24, base), .10), ("enfant", (1.94, YM - .30, base), -.06), ("mere", (2.46, YM - .24, base), -.16)):
            z = np.load(BF + "a02_g_%s.npz" % nom); me = bpy.data.meshes.new(nom); me.from_pydata(z["v"].tolist(), [], z["f"].tolist()); a = me.attributes.new("c", "FLOAT_COLOR", "POINT"); a.data.foreach_set("color", np.c_[z["c"], np.ones(len(z["c"]))].astype(np.float32).ravel()); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.materials.append(m); o = link(bpy.data.objects.new(nom, me)); o.location, o.rotation_euler[2] = p, rz
        return
    for n_, p, e, c in ((6, (1.36, YM - .20), 1., (.55, .56, .60)), (14, (2.46, YM - .20), .97, (.55, .20, .07)), (12, (1.94, YM - .28), .70, (.60, .50, .16))):
        z = np.load(LIB + "/n9a/g_%02d.npz" % n_); a, h = z["a"], z["h"]; col = np.array((.075, .040, .024)) * a[:, :1] + np.array((.012, .010, .010)) * a[:, 1:2] + np.array((.5, .3, .08)) * a[:, 2:3]; col = np.where(h[:, None], np.array(c) * (.35 + .65 * np.clip(z["c"], 0, 1.2)), col); me = bpy.data.meshes.new("assis"); me.from_pydata((z["v"] * e).tolist(), [], z["f"].tolist()); me.attributes.new("c", "FLOAT_COLOR", "POINT").data.foreach_set("color", np.c_[col, np.ones(len(col))].astype(np.float32).ravel()); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.materials.append(m); o = link(bpy.data.objects.new("assis", me)); o.location = (p[0], p[1], base - .50 * e)
        for sx in (-1, 1): box("jambe", (.15 * e, .16 * e, .46 * e), (p[0] + sx * .12 * e, p[1] - .50 * e, base - .14), material("pant", tuple(x * .4 for x in c), .8), .05); box("cuisse", (.16 * e, .5 * e, .15 * e), (p[0] + sx * .11 * e, p[1] - .27 * e, base + .10 * e), material("pant", tuple(x * .4 for x in c), .8), .05)


F = fanal(tuple(ACC - Vector((0, 0, H_ANSE))), math.radians(8), W_F, True, "haut")
if MOR != "fanal": pieu(); plaque_mot(); crosse()
if MOR == "tout": maison(); terre(); famille(); mer(lambda f: K.temps("a02", f % 1000), force=.6, vent=.6)
# ------------------------------------------------------------------ lumières
w = bpy.data.worlds.new("nuit"); s.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); bg.inputs[0].default_value = (*K.NUIT, 1); bg.inputs[1].default_value = float(os.environ.get("NUIT", ".045"))
VISE = Vector((-.10, .06, D + 1.28)); lune = area((-2.3, -2.6, D + 3.4), VISE, 1.1, float(os.environ.get("LUNE", "30")), (.60, .76, 1.0), "lune")      # ciel de nuit : une grande nappe froide, douce, qui garde le bleu du ruban
ET = float(os.environ.get("ETOILE", "1")); contre = area((-7., 9., D + 3.2), VISE, .5, 1., tuple(K.BLANC), "etoile_contre"); face = area((-5.2, -2.6, D + 1.9), Vector((PX, PY, D + 1.2)), .30, 1., tuple(K.BLANC), "etoile_plaque")                   # l'étoile : contre-jour vrai ; et sa réponse sur la plaque
for o in (lune, contre, face): o.visible_glossy = o.name.startswith("etoile_plaque")
def lie(l, eclaire=None, ombre=None):
    """limite une lumière à quelques objets (eclaire) et aux ombres de quelques objets (ombre)"""
    for k, L in (("receiver_collection", eclaire), ("blocker_collection", ombre)):
        if L is not None:
            c = bpy.data.collections.new(l.name + "_" + k)
            for o in L: c.objects.link(o)
            setattr(l.light_linking, k, c)
lr = area((-2.7, -1.5, D + 2.7), ACC - Vector((.06, 0, .09)), .7, float(os.environ.get("RUBAN", "34")), (.70, .83, 1.0), "lune_ruban"); lr.visible_glossy = False; lie(lr, [o for o in s.objects if o.name.split(".")[0] in ("ruban", "franges")])      # le ruban est le signe du film : un peu plus de ciel sur lui
PRES = [o for o in s.objects if o.name.split(".")[0] in ("laiton", "verre", "ruban", "franges", "meche", "pieu", "bout", "plaque", "vis", "crosse")]
passe = area((-7., 9., D + 3.2), VISE, .5, 1., tuple(K.BLANC), "etoile_passe"); passe.visible_glossy = False; lie(contre, PRES)                      # l'éclat passe aussi, plus doux, sur la maison et la famille
mot = area((PX + .05, PY - .603, D + 1.196), (PX + .015, PY, D + 1.217), .12, 1., tuple(K.BLANC), "etoile_mot", size_y=.26)      # le mot brille quand l'éclat passe : une réponse du laiton, placée là où la plaque la renvoie vers la caméra (invisible, plaque et vis seulement)
if MOR != "fanal": lie(face, [s.objects[n] for n in ("plaque", "vis", "pieu")], [s.objects["vis"]]); lie(mot, [s.objects[n] for n in ("plaque", "vis")], [s.objects["vis"]])
# deux grandes réflexions douces dans le laiton, comme les cartons d'un photographe : elles n'éclairent rien d'autre que ses brillances
cl = [o for o in F["pieces"] if o.name.startswith("laiton")]; CA = []
for n_, p_, sx, sy, e_, c_ in (("carton_froid", (-2.0, -1.3, D + 1.45), .34, 1.5, 9., (.62, .78, 1.)), ("carton_chaud", (1.9, -.9, D + 1.35), .22, 1.1, 5., (1., .72, .42))): o = area(p_, tuple(ACC - Vector((0, 0, .22))), sx, e_, c_, n_, size_y=sy); o.visible_diffuse = o.visible_transmission = False; lie(o, cl); CA.append(o)
for o in s.objects:
    if o.name.startswith("mer"): o.visible_shadow = False
cam = camera(65, 2.8, clip=(.05, 9000)); fam = F["flamme"]


def prise(f): x = (f - 1) / 5.; return min(1., max(0., x)) ** 1.6 * (2.0 - min(1., max(0., x)) ** 1.6 * 1.0) if x < 1 else 1.          # la flamme prend en six images, puis reste fixe
def animate(f):
    v, f = divmod(f, 1000)                                                                                          # essais : 1052 = image 52 sans contre-jour, 2052 = sans l'éclat sur la plaque
    u = (f - 1) / 95.; allume(F, max(.02, prise(f))); fo, fa = K.eclat(K.temps("a02", f)); e = ET * (fo + .42 * fa); contre.data.energy = 1700 * e * (v != 1); passe.data.energy = 650 * e; face.data.energy = 150 * e * (v != 2); mot.data.energy = float(os.environ.get("MOT", ".16")) * e * (v != 2) * (MOR != "fanal"); lune.data.energy = float(os.environ.get("LUNE", "30")) * (1 + .0 * e)
    aim(cam, (.0 + .025 * u, -2.25 + .08 * u, D + 1.300), (.0 + .025 * u, 0, D + 1.306), focus=(0, .030, D + 1.306), lens=65)
if __name__ == "__main__": run("bf_a02", K.images("a02"), animate, [cam, F["flamme"], F["feu"], contre, passe, face, mot, lune], bounces=(12, 3, 4, 10, 12))
