"""L'épargnante (toujours vue de dos ou de loin) et sa lampe tempête, prêtes à poser dans un décor.
dame(loc, rz, pose, lampe=puissance) : elle regarde vers +Y quand rz = 0. Renvoie {"vide", "lampe", "feu", ...}"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from b3d import *
import numpy as np
from bl_foulard import foulard, crane, grille
PAGNE = LIB + "/bl/pagne.png"; PEAU = os.path.join(LIB, "..", "dl/sysassets/skins/young_african_female/young_darkskinned_female_diffuse.png"); _c = {}


def _memo(n, f):
    if n not in _c or _c[n].name not in bpy.data.materials: _c[n] = f()
    return _c[n]


def tissu(nom="pagne", teinte=(1, 1, 1), taille=.37):
    """coton imprimé : couleur, trame fine, duvet"""
    def f():
        m = material(nom, (1, 1, 1), .72, 0, Sheen_Weight=.25, Sheen_Roughness=.4, Specular_IOR_Level=.28); nt = m.node_tree; N, L = nt.nodes, nt.links; p = principled(m); uv = N.new("ShaderNodeUVMap"); uv.uv_map = "uv"; mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1 / taille,) * 3; L.new(uv.outputs[0], mp.inputs[0])
        t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(PAGNE, check_existing=True); L.new(mp.outputs[0], t.inputs[0]); mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1; L.new(t.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (*teinte, 1); L.new(mx.outputs[2], p.inputs["Base Color"])
        w = N.new("ShaderNodeTexNoise"); w.inputs["Scale"].default_value = 60; w.inputs["Detail"].default_value = 4; L.new(uv.outputs[0], w.inputs["Vector"]); b = N.new("ShaderNodeBump"); b.inputs["Strength"].default_value = .35; b.inputs["Distance"].default_value = .0015; L.new(w.outputs[0], b.inputs["Height"]); L.new(b.outputs[0], p.inputs["Normal"]); return m
    return _memo(nom, f)


def peau():
    def f():
        m = material("peau", (1, 1, 1), .46, 0, Subsurface_Weight=.10, Subsurface_Scale=.004, Specular_IOR_Level=.42); nt = m.node_tree; N, L = nt.nodes, nt.links; p = principled(m); uv = N.new("ShaderNodeUVMap"); uv.uv_map = "uv"; t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(PEAU, check_existing=True); L.new(uv.outputs[0], t.inputs[0])
        mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1; L.new(t.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (.62, .52, .47, 1); L.new(mx.outputs[2], p.inputs["Base Color"]); p.inputs["Subsurface Radius"].default_value = (1, .35, .18)
        tc = N.new("ShaderNodeTexCoord"); w = N.new("ShaderNodeTexVoronoi"); w.inputs["Scale"].default_value = 900; L.new(tc.outputs["Object"], w.inputs["Vector"]); b = N.new("ShaderNodeBump"); b.inputs["Strength"].default_value = .18; b.inputs["Distance"].default_value = .0006; L.new(w.outputs[0], b.inputs["Height"]); L.new(b.outputs[0], p.inputs["Normal"]); return m
    return _memo("peau", f)


def verre_lampe():
    def f():
        m = material("verre lampe", (1, 1, 1), .03, 0, Transmission_Weight=1.0, IOR=1.45, Thin_Wall=True); nt = m.node_tree; N, L = nt.nodes, nt.links; p = principled(m); out = next(n for n in N if n.type == "OUTPUT_MATERIAL")
        lp, tr, mx = N.new("ShaderNodeLightPath"), N.new("ShaderNodeBsdfTransparent"), N.new("ShaderNodeMixShader"); tr.inputs[0].default_value = (.94, .92, .88, 1); L.new(lp.outputs["Is Shadow Ray"], mx.inputs[0]); L.new(p.outputs[0], mx.inputs[1]); L.new(tr.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs[0]); return m
    return _memo("verre lampe", f)


def flamme(eclat=45., h=.021, l=.0070, e=.0032):
    n, m = 28, 24; V = []; F = []
    for i in range(n + 1):
        t = i / n; r = math.sin(math.pi * min(1, t ** .62)) ** .85 * (1 - .28 * t) + .02 * (1 - t)
        for j in range(m): a = j / m * math.tau; V.append((l * r * math.cos(a) + .0009 * math.sin(t * 5), e * r * math.sin(a), h * t))
    for i in range(n):
        for j in range(m): F.append((i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j))
    def mat():
        em = bpy.data.materials.new("flamme"); em.use_nodes = True; nt = em.node_tree; N, L = nt.nodes, nt.links; N.clear(); tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Generated"], sp.inputs[0]); r = N.new("ShaderNodeValToRGB"); L.new(sp.outputs[2], r.inputs[0]); E = r.color_ramp.elements
        E[0].position, E[0].color = 0, (.05, .10, .5, 1); E[1].position, E[1].color = 1, (1, .30, .04, 1)
        for p_, c in ((.10, (.55, .28, .12, 1)), (.24, (1, .60, .22, 1)), (.55, (1, .74, .36, 1)), (.80, (1, .55, .16, 1))): q = E.new(p_); q.color = c
        ly = N.new("ShaderNodeLayerWeight"); ly.inputs[0].default_value = .35; e_ = N.new("ShaderNodeEmission"); L.new(r.outputs[0], e_.inputs[0]); e_.inputs[1].default_value = eclat; tr = N.new("ShaderNodeBsdfTransparent"); mx = N.new("ShaderNodeMixShader"); L.new(ly.outputs["Facing"], mx.inputs[0]); L.new(e_.outputs[0], mx.inputs[1]); L.new(tr.outputs[0], mx.inputs[2]); o_ = N.new("ShaderNodeOutputMaterial"); L.new(mx.outputs[0], o_.inputs[0]); return em
    o = mesh("flamme", V, F, _memo("flamme", mat), True); o.visible_shadow = False; o.visible_diffuse = False; return o


def lampe(loc=(0, 0, 0), rz=0., watts=9., eclat=45., res="4k"):
    """lampe tempête (Poly Haven, CC0) allumée ; origine au sol de la lampe, anse à .294 m"""
    e = link(bpy.data.objects.new("lampe", None)); O = ph_model("Lantern_01", res)
    for o in O.values():
        link(o); o.parent = e
        if "glass" in o.name: o.data.materials[0] = verre_lampe()
    f = flamme(eclat); f.location = (0, 0, .0775); f.parent = e; l = bpy.data.lights.new("feu", "POINT"); l.energy, l.color, l.shadow_soft_size = watts, (1.0, .60, .26), .006; q = link(bpy.data.objects.new("feu", l)); q.location = (0, 0, .090); q.parent = e
    e.location, e.rotation_euler[2] = loc, rz; return e, q


def _maillage(nom, V, F, uvF, mat, lisse=True):
    F = np.asarray(F); me = bpy.data.meshes.new(nom); tri = F[:, 3] == F[:, 2]; me.from_pydata(np.asarray(V, float).tolist(), [], [tuple(q[:3]) if t else tuple(q) for q, t in zip(F.tolist(), tri)]); o = link(bpy.data.objects.new(nom, me)); me.materials.append(mat); me.polygons.foreach_set("use_smooth", [lisse] * len(me.polygons))
    if uvF is not None: u = me.uv_layers.new(name="uv"); q = np.concatenate([w[:3] if t else w for w, t in zip(np.asarray(uvF, np.float32), tri)]) if tri.any() else np.asarray(uvF, np.float32).reshape(-1, 2); u.data.foreach_set("uv", q.ravel())
    return o


def uv_robe(D):
    """corsage : cylindre ; jupe : six panneaux coupés dans le biais, comme une vraie jupe évasée (motif sans déformation)"""
    F, th, n, m, nb = D["robe_f"], D["th"], int(D["n_tour"]), int(D["n_rangs"]), int(D["n_corsage"]); V0 = D["robe_0"]; z0 = D["z0"]; r0, r1, L = D["rayons"]; N = len(V0); t = np.arctan2(V0[:, 1] - V0[:, 1].mean(), V0[:, 0]); s = np.zeros(N); sk = np.zeros(N, bool); sk[nb:] = True
    if N - nb == n * m: s[nb:] = np.repeat(np.arange(1, m + 1), n) / m * L; t[nb:] = np.tile(th, m)
    k = max((r1 - r0) / L, .05); U = np.zeros((len(F), 4, 2), np.float32); tf = t[F]; ref = tf[:, :1]; tf = ref + (tf - ref + math.pi) % math.tau - math.pi; jupe = sk[F].any(1); pan = np.floor((tf.mean(1) + math.pi) / (math.tau / 6)); tp = -math.pi + (pan + .5) * math.tau / 6
    ph = (tf - tp[:, None]) * k; ro = r0 / k + s[F]; U[..., 0] = ro * np.sin(ph) + pan[:, None] * .31; U[..., 1] = -ro * np.cos(ph) + r0 / k + pan[:, None] * .17; c = ~jupe; U[c, :, 0] = tf[c] * .155; U[c, :, 1] = z0[F][c]; return U


def dame(loc=(0, 0, 0), rz=0., pose="debout", watts=9., eclat=45., anse=True, res="4k", teinte=(1, 1, 1)):
    D = np.load(LIB + "/bl/dame_%s.npz" % pose); e = link(bpy.data.objects.new("dame", None)); R = {"vide": e, "D": D}
    # corps : on ne garde que ce qui dépasse de la robe (cou, bras, pieds)
    V, F = D["corps_v"], D["corps_f"]; z = V[:, 2]; o = _maillage("corps", V, F, D["corps_uv"], peau()); o.parent = e; R["corps"] = o
    o = _maillage("robe", D["robe_v"], D["robe_f"], uv_robe(D), tissu("pagne", teinte)); o.parent = e; m = o.modifiers.new("s", "SUBSURF"); m.levels = m.render_levels = 1; m = o.modifiers.new("ep", "SOLIDIFY"); m.thickness = .0016; m.offset = 1; R["robe"] = o
    # ceinture nouée du même tissu, qui cache la couture de la taille
    Vr = D["robe_v"]; H = float(D["H"]); zt = 1.035 * H / 1.75; k = np.abs(Vr[:, 2] - zt) < .012; Q = Vr[k][:, :2]; Q = Q[np.abs(Q[:, 0]) < .19]; c = Q.mean(0); a = np.linspace(0, math.tau, 140, endpoint=False); S = np.stack([np.cos(a), np.sin(a)], 1); sup = ((Q - c) @ S.T).max(0); r = np.array([(sup / np.maximum(S @ S[i], .05))[S @ S[i] > .3].min() for i in range(140)]) - .001
    w = np.linspace(0, math.tau, 18, endpoint=False); P = np.zeros((140, 18, 3)); lar, ep = .019, .0030
    for i in range(140):
        for j in range(18): q = r[i] + ep * math.sin(w[j]) + .0012 * math.sin(3.2 * math.pi * math.cos(w[j]) + 2 * math.sin(a[i] * 2)); P[i, j] = (c[0] + q * S[i, 0], c[1] + q * S[i, 1], zt + lar * math.cos(w[j]) + .004 * math.sin(a[i] + 1))
    v_, f_ = grille(P); u = np.stack(np.broadcast_arrays((a * .155)[:, None], (lar * np.cos(w))[None] + .4), -1).reshape(-1, 2); o = _maillage("ceinture", v_, f_, u[f_], tissu("pagne", teinte)); o.parent = e
    # foulard, dans le repère de la tête
    M = D["tete_m"]; pt = lambda v: v @ M[:3, :3].T + M[:3, 3]; v_, f_, u = foulard(D["repos_v"]); o = _maillage("foulard", pt(v_), f_, u[f_] , tissu("pagne", teinte)); o.parent = e; m = o.modifiers.new("s", "SUBSURF"); m.levels = m.render_levels = 1; R["foulard"] = o
    # boucles d'oreilles : petits anneaux dorés
    Vt = D["repos_v"]; top = Vt[:, 2].max(); or_ = _memo("or", lambda: material("or", (.95, .62, .22), .22, 1))
    for s in (1, -1):
        q = Vt[(Vt[:, 0] * s > .066) & (Vt[:, 2] > top - .175) & (Vt[:, 2] < top - .085)]
        if len(q): b = q[q[:, 2].argmin()]; bpy.ops.mesh.primitive_torus_add(major_radius=.0125, minor_radius=.0011, major_segments=48, minor_segments=10, location=tuple(pt(b + np.array([.001 * s, 0, -.012]))), rotation=(math.pi / 2, 0, .35 * s)); t = bpy.context.object; t.data.materials.append(or_); t.parent = e
    # sandales : semelle et deux brides
    cuir = _memo("cuir", lambda: material("cuir", (.10, .045, .02), .5, 0))
    for s in (1, -1):
        p_ = V[(z < .045) & (V[:, 0] * s > 0)][:, :2]; c = p_.mean(0); a = np.linspace(0, math.tau, 60, endpoint=False); S = np.stack([np.cos(a), np.sin(a)], 1); sup = ((p_ - c) @ S.T).max(0) + .004; q = np.array([(sup / np.maximum(S @ S[i], .05))[S @ S[i] > .3].min() for i in range(60)]); C = c + S * q[:, None]
        v_ = np.concatenate([np.c_[C, np.full(60, .001)], np.c_[C, np.full(60, -.013)]]); j = np.arange(60); f_ = [tuple(j), tuple(j[::-1] + 60)] + [(int(i), int(i + 60), int((i + 1) % 60 + 60), int((i + 1) % 60)) for i in j]; o = mesh("semelle", v_.tolist(), f_, cuir); o.parent = e
    if watts is not None:
        g = D["poing"]; l, q = lampe((0, 0, 0), .9, watts, eclat, res); l.parent = e; l.location = (float(g[0]), float(g[1]), float(g[2]) - .286); R["lampe"], R["feu"] = l, q
    e.location = (loc[0], loc[1], loc[2] + .013); e.rotation_euler[2] = rz + math.pi; return R
