"""n9a_tete.py : l'orateur vu de dos. Cheveux ras (vraies fibres de 1 à 4 mm, gris argentés sur les côtés et la nuque, plus rares au sommet), et coutures du veston.
Repère : celui de lib/human/homme.blend (attribut « repos »). Les fibres sont reposées sur la peau à chaque image (coiffe.suit)."""
import math, os
import numpy as np, bpy
from b3d import link, principled

NUQUE = 1.597                                           # hauteur de la naissance des cheveux, au milieu de la nuque
lisse = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))


def implantation(p):
    """p (n, 3) : points de la peau au repos → densité 0..1, part du sommet du crâne 0..1. La tête est tournée d'une dizaine de degrés : on se place dans ses axes."""
    x, y, z = p.T; u, v = (x - .037) * .985 + y * .174, (x - .037) * -.174 + y * .985                     # u : vers sa droite, v : vers l'avant
    bas = NUQUE + 1.05 * np.maximum(v - .015, 0) + .004 * np.sin(u * 95) + .003 * np.sin(u * 210 + 1)
    d = lisse(z, bas - .002, bas + .030)
    d = d * (1 - lisse(v, .046, .054) * (1 - lisse(z, 1.688, 1.698)))                                    # oreilles dégagées, bord doux derrière
    d = d * (1 - np.maximum(lisse(-u, .0570, .0600), lisse(u, .0845, .0870)) * (1 - lisse(z, 1.692, 1.702)))      # pas un cheveu sur les pavillons
    d = d * (1 - lisse(v, .085, .115)); haut = lisse(z, 1.725, 1.768); return d * (1 - .45 * haut), haut


def oreilles(tete):
    """les lobes, coupés droit dans le maillage d'origine, sont arrondis"""
    me = tete.data; n = len(me.vertices); co, R = np.empty(n * 3, np.float32), np.empty(n * 3, np.float32); me.vertices.foreach_get("co", co); me.attributes["repos"].data.foreach_get("vector", R); co, R = co.reshape(-1, 3), R.reshape(-1, 3)
    u, v, z = (R[:, 0] - .037) * .985 + R[:, 1] * .174, (R[:, 0] - .037) * -.174 + R[:, 1] * .985, R[:, 2]; w = np.maximum(lisse(-u, .0555, .0590), lisse(u, .0760, .0830)) * lisse(z, 1.600, 1.606) * (1 - lisse(z, 1.632, 1.655)) * lisse(v, .020, .035)
    ed = np.empty(len(me.edges) * 2, np.int32); me.edges.foreach_get("vertices", ed); a, b = ed.reshape(-1, 2).T; nb = np.bincount(ed, minlength=n)[:, None]; q = co.copy()
    for _ in range(int(os.environ.get("LOBES", 14))): m_ = np.zeros_like(q); np.add.at(m_, a, q[b]); np.add.at(m_, b, q[a]); q += (m_ / np.maximum(nb, 1) - q) * (.55 * w)[:, None]
    dv = q - co; print("INFO lobes : %d points, déplacés de %.1f mm au plus" % ((w > .01).sum(), np.linalg.norm(dv, axis=1).max() * 1e3))
    for kb in ([] if not me.shape_keys else me.shape_keys.key_blocks): q = np.empty(n * 3, np.float32); kb.data.foreach_get("co", q); kb.data.foreach_set("co", (q.reshape(-1, 3) + dv).astype(np.float32).ravel())
    me.vertices.foreach_set("co", (co + dv).astype(np.float32).ravel()); me.update()


class Coiffe:
    def __init__(s, tete, n=52000, graine=5, m=4):
        s.tete, s.m = tete, m; dg = bpy.context.evaluated_depsgraph_get(); V, T, R = s._maille(dg, True); r = R[T]; g = np.random.default_rng(graine)
        aire = np.linalg.norm(np.cross(r[:, 1] - r[:, 0], r[:, 2] - r[:, 0]), axis=1); dens, _ = implantation(r.mean(1)); w = aire * np.maximum(dens, 0); t = g.choice(len(T), n, p=w / w.sum()); a, b = g.random((2, n)); k = a + b > 1; a[k], b[k] = 1 - a[k], 1 - b[k]
        s.t, s.b = t, np.stack([1 - a - b, a, b], 1); p = (r[t] * s.b[..., None]).sum(1); d, haut = implantation(p); u = np.clip(d, .08, 1)
        long = (.0010 + .0026 * u) * (1 - .52 * haut) * g.uniform(.72, 1.25, n); s.long = long
        s.dir = np.stack([.62 + .22 * g.normal(size=n), .62 + .25 * g.normal(size=n), .34 * g.normal(size=n)], 1)                       # le long de : normale, bas, côté
        s.dir[:, 0] = np.maximum(s.dir[:, 0], .22); s.pli = g.normal(0, .18, (n, 2))
        gris = g.random(n) < (.66 - .40 * haut) * (.75 + .5 * (np.sin(p[:, 0] * 61) * np.sin(p[:, 2] * 53 + 1) * .5 + .5)); teinte = np.where(gris[:, None], np.array([.56, .55, .54]) * g.uniform(.55, 1.15, (n, 1)), np.array([.030, .025, .022]) * g.uniform(.6, 1.8, (n, 1)))
        c = bpy.data.hair_curves.new("cheveux"); c.add_curves([m] * n); s.c = c; c.set_types(type="POLY") if hasattr(c, "set_types") else None
        ray = np.repeat(.000060 * g.uniform(.75, 1.25, n), m) * np.tile(np.linspace(1, .45, m), n); (c.attributes.get("radius") or c.attributes.new("radius", "FLOAT", "POINT")).data.foreach_set("value", ray.astype(np.float32))
        c.attributes.new("teinte", "FLOAT_COLOR", "CURVE").data.foreach_set("color", np.c_[teinte, np.ones(n)].astype(np.float32).ravel())
        mt = bpy.data.materials.new("cheveux_ras"); mt.use_nodes = True; nt = mt.node_tree; nt.nodes.clear(); h = nt.nodes.new("ShaderNodeBsdfHairPrincipled"); at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = "teinte"; o = nt.nodes.new("ShaderNodeOutputMaterial")
        h.parametrization = "COLOR"; nt.links.new(at.outputs["Color"], h.inputs["Color"]); h.inputs["Roughness"].default_value, h.inputs["Radial Roughness"].default_value = .42, .55; nt.links.new(h.outputs[0], o.inputs[0]); c.materials.append(mt)
        s.o = link(bpy.data.objects.new("cheveux", c)); s.o.parent = tete.parent; s.suit(dg)

    def _maille(s, dg, repos=False):
        e = s.tete.evaluated_get(dg); me = e.to_mesh(); me.calc_loop_triangles(); V = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", V); T = R = None
        if repos: T = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get("vertices", T); T = T.reshape(-1, 3); R = np.empty_like(V); me.attributes["repos"].data.foreach_get("vector", R); R = R.reshape(-1, 3); s.T = T
        e.to_mesh_clear(); return V.reshape(-1, 3), T, R

    def suit(s, dg=None):
        """repose chaque fibre sur la peau telle qu'elle est à l'image courante"""
        V, _, _ = s._maille(dg or bpy.context.evaluated_depsgraph_get()); q = V[s.T]; no = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); N = np.zeros_like(V)
        for j in range(3): np.add.at(N, s.T[:, j], no)
        N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12); q = q[s.t]; p = (q * s.b[..., None]).sum(1); n = (N[s.T[s.t]] * s.b[..., None]).sum(1); n /= np.linalg.norm(n, axis=1, keepdims=True)
        arr = np.array([.17, -.98, 0]) ; bas = np.array([0, 0, -1.0]) + .9 * arr * lisse(p[:, 2:3], 1.72, 1.77) * -1; bas = bas - n * (bas * n).sum(1, keepdims=True); bas /= np.maximum(np.linalg.norm(bas, axis=1, keepdims=True), 1e-6); cote = np.cross(n, bas)
        d = n * s.dir[:, :1] + bas * s.dir[:, 1:2] + cote * s.dir[:, 2:]; d /= np.linalg.norm(d, axis=1, keepdims=True); P = []
        for i in range(s.m):
            t = i / (s.m - 1); P.append(p - n * .00015 + d * (s.long * t)[:, None] + (bas * (.35 + s.pli[:, :1]) + cote * s.pli[:, 1:]) * (s.long * .55 * t * t)[:, None])
        s.c.attributes["position"].data.foreach_set("vector", np.stack(P, 1).astype(np.float32).ravel()); s.c.update_tag()


def veston(veste, col):
    """le veston se lit : gorge des coutures, tête de manche légèrement soutenue, plis de tirage aux aisselles et aux omoplates, surpiqûre le long du col"""
    me = veste.data; n = len(me.vertices); co = np.empty(n * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3); no = np.empty(n * 3, np.float32); me.vertices.foreach_get("normal", no); no = no.reshape(-1, 3); se = np.empty(n, np.float32); me.attributes["seam"].data.foreach_get("value", se); X = .022
    x, z, dos = co[:, 0] - X, co[:, 2], lisse(-no[:, 1], -.2, .3); d = -.0015 * np.exp(-(se / .0030) ** 2) + .0010 * np.exp(-((se - .0075) / .0035) ** 2)
    for sg in (-1, 1):                                                       # emmanchure : de l'épaule (z 1,48) à l'aisselle (z 1,28)
        zz = np.array([1.24, 1.30, 1.36, 1.42, 1.48, 1.52]); xx = np.array([.185, .190, .205, .226, .238, .236]) if sg > 0 else np.array([.185, .192, .200, .212, .222, .222]); e = sg * x - np.interp(z, zz, xx)
        d += .0050 * lisse(e, .001, .012) * (1 - lisse(e, .014, .050)) * lisse(z, 1.36, 1.45) * lisse(se, .001, .006)               # soutien de la tête de manche
        for z0, pente, larg, amp, bout in ((1.335, .62, .0075, .0040, .115), (1.300, .30, .0085, .0046, .135), (1.262, .02, .0095, .0040, .125), (1.375, .95, .0065, .0024, .080)):
            t = -e; ligne = z0 + pente * t - 1.6 * t * t; d += dos * amp * np.exp(-((z - ligne) / larg) ** 2) * lisse(t, .000, .018) * (1 - lisse(t, bout * .35, bout))
    mil = np.exp(-((x + .000) / .030) ** 2) * dos; fin = mil * (se < .02)                          # couture du milieu du dos : fine, presque sans gorge
    d = d * (1 - .80 * fin); me.attributes["seam"].data.foreach_set("value", (se + .0019 * fin).astype(np.float32))
    for z0, amp, l_ in ((1.462, .0016, .012), (1.10, .0030, .014), (1.055, .0028, .016)): d += dos * amp * np.exp(-((z - z0 + .5 * x * x) / l_) ** 2) * (1 - lisse(np.abs(x), .06, .15))
    dv = no * d[:, None]; ed = np.empty(len(me.edges) * 2, np.int32); me.edges.foreach_get("vertices", ed); a, b = ed.reshape(-1, 2).T; nb = np.bincount(ed, minlength=n)[:, None]; base = co + dv; q = base.copy(); w = np.zeros(n)
    for c_ in ((.258, 1.480), (-.202, 1.492)): w = np.maximum(w, 1 - lisse(np.hypot(co[:, 0] - c_[0], (co[:, 2] - c_[1])), .008, .024))       # la pointe où se rejoignent la couture d'épaule et l'emmanchure laissait passer un éclat de lumière : adoucie
    for _ in range(30): m_ = np.zeros_like(q); np.add.at(m_, a, q[b]); np.add.at(m_, b, q[a]); q += (m_ / np.maximum(nb, 1) - q) * (.6 * w)[:, None]
    dv = dv + q - base
    for kb in ([None] if not me.shape_keys else me.shape_keys.key_blocks):
        D = me.vertices if kb is None else kb.data; q = np.empty(n * 3, np.float32); D.foreach_get("co", q); D.foreach_set("co", (q.reshape(-1, 3) + dv).astype(np.float32).ravel())
    me.vertices.foreach_set("co", (co + dv).astype(np.float32).ravel()); me.update()
    c = col.data; n = len(c.vertices); co = np.empty(n * 3, np.float32); c.vertices.foreach_get("co", co); co = co.reshape(-1, 3); a = np.arctan2(co[:, 0] - .030, -(co[:, 1] - .02)); r = np.hypot(co[:, 0] - .030, co[:, 1] - .02); i = np.clip(((a + math.pi) / math.tau * 120).astype(int), 0, 119); bord = np.zeros(120); np.maximum.at(bord, i, r)
    dist = np.interp(a, (np.arange(120) + .5) / 120 * math.tau - math.pi, bord) - r; c.attributes["seam"].data.foreach_set("value", np.maximum(np.abs(dist - .0055), .0004).astype(np.float32))
    for nom, k in (("H_Laine", 2.2), ("H_Laine_col", 1.8)):                  # relief et ombre des coutures un peu plus francs
        m = bpy.data.materials.get(nom)
        if m:
            for b in m.node_tree.nodes:
                if b.type == "BUMP" and b.name in ("Bump.003", "Bump.004"): b.inputs["Distance"].default_value *= k


def carte_plis(p=.0005, graine=11):
    """relief du drap dans le dos (mètres), vu de derrière : il a les mains sur le pupitre, le drap tire des emmanchures vers le milieu du dos, tombe des omoplates et se casse un peu sous le col. Colonnes : x, lignes : z croissant"""
    x0, x1, z0, z1 = -.32, .36, 1.00, 1.54; w, h = int(round((x1 - x0) / p)), int(round((z1 - z0) / p)); g = np.random.default_rng(graine); X, Z = np.meshgrid(x0 + (np.arange(w) + .5) * p - .022, z0 + (np.arange(h) + .5) * p)
    def bruit(l):
        """bruit lisse d'écart-type 1, de longueur d'onde l (mètres)"""
        a = g.normal(size=(int((z1 - z0) / l) + 5, int((x1 - x0) / l) + 5)); u, v = (X + .022 - x0) / l + 1, (Z - z0) / l + 1; i, j = u.astype(int), v.astype(int); u, v = u - i, v - j; W = lambda t: [(1 - t) ** 3 / 6, (3 * t ** 3 - 6 * t ** 2 + 4) / 6, (-3 * t ** 3 + 3 * t ** 2 + 3 * t + 1) / 6, t ** 3 / 6]; U, V = W(u), W(v); r = sum(V[b] * U[a_] * a[j + b, i + a_] for a_ in range(4) for b in range(4)); return r / r.std()
    dx, dz = .0045 * bruit(.055) + .0015 * bruit(.021), .0050 * bruit(.060) + .0016 * bruit(.023); x, z = X + dx, Z + dz; H = .0010 * bruit(.085) + .0004 * bruit(.034)
    profil = lambda q, l: np.where(q > 0, np.exp(-np.abs(q / (1.75 * l)) ** 1.6), np.exp(-np.abs(q / (.62 * l)) ** 1.5))      # un versant doux, un versant vif : un pli, pas une bosse
    zz = np.array([1.24, 1.30, 1.36, 1.42, 1.48, 1.52]); E = {1: np.array([.185, .190, .205, .226, .238, .236]), -1: np.array([.185, .192, .200, .212, .222, .222])}
    for sg, za, ang, long, amp, l, c in ((1, 1.424, 20, .165, .0030, .0080, .30), (1, 1.386, 33, .190, .0048, .0100, .55), (1, 1.344, 47, .160, .0044, .0090, .70), (1, 1.300, 60, .130, .0040, .0085, .80), (-1, 1.436, 16, .150, .0026, .0078, .25), (-1, 1.398, 28, .195, .0046, .0105, .50), (-1, 1.352, 43, .165, .0046, .0092, .65), (-1, 1.310, 57, .130, .0040, .0085, .80)):
        xa = np.interp(za, zz, E[sg]); a_ = math.radians(ang); u, v = xa - sg * x, z - za; t = u * math.cos(a_) - v * math.sin(a_); q = u * math.sin(a_) + v * math.cos(a_) + c * t * np.maximum(t, 0); k = lisse(t, -.004, .030) * (1 - lisse(t, long * .40, long)); H += amp * k * profil(q, l * (1 + 1.6 * np.maximum(t, 0) / long))
    for sg, xa, amp in ((1, .128, .0020), (-1, .118, .0021)): H += amp * profil(sg * (sg * x - xa - .12 * (1.40 - z)) * sg, .0145) * lisse(z, 1.10, 1.24) * (1 - lisse(z, 1.36, 1.47))
    for za, amp, l, b in ((1.466, .0018, .0060, .105), (1.449, .0011, .0055, .080)): H += amp * profil(za - 1.0 * x * x + .06 * x - z, l) * (1 - lisse(np.abs(x - .012), b * .35, b))
    for sg in (1, -1):                                                       # la couture de l'emmanchure fronce un peu le drap
        e = np.interp(z, zz, E[sg]) - sg * x; H += .0004 * np.cos(math.tau * (z + .3 * e) / .0195 + 1.3 * bruit(.05)) * np.exp(-(np.maximum(e, 0) / .013) ** 2) * (e > -.004) * lisse(z, 1.24, 1.30)
    return H.astype(np.float32), (x0, x1, z0, z1)


def plis(nom="H_Laine", force=None):
    """ajoute ce relief à la matière du veston, par-dessus l'armure et les coutures ; repéré sur la position au repos, il suit donc le corps"""
    force = float(os.environ.get("PLIS", 1)) if force is None else force
    if force <= 0: return
    H, (x0, x1, z0, z1) = carte_plis(); h, w = H.shape; im = bpy.data.images.new("plis_dos", w, h, alpha=False, float_buffer=True, is_data=True); a = np.ones((h, w, 4), np.float32); a[..., :3] = (H * 100)[..., None]; im.pixels.foreach_set(a.ravel()); im.update()
    t = bpy.data.materials[nom].node_tree; p = principled(bpy.data.materials[nom]); N = lambda ty, **k: (lambda n: ([setattr(n, a_, b) for a_, b in k.items()], n)[1])(t.nodes.new(ty)); L = t.links.new
    at = N("ShaderNodeAttribute", attribute_name="repos"); se = N("ShaderNodeSeparateXYZ"); L(at.outputs["Vector"], se.inputs[0]); co = N("ShaderNodeCombineXYZ")
    for i, (o, u0, u1) in enumerate((("X", x0, x1), ("Z", z0, z1))): m = N("ShaderNodeMapRange", clamp=False); L(se.outputs[o], m.inputs[0]); m.inputs[1].default_value, m.inputs[2].default_value, m.inputs[3].default_value, m.inputs[4].default_value = u0, u1, 0, 1; L(m.outputs[0], co.inputs[i])
    ti = N("ShaderNodeTexImage", image=im, interpolation="Cubic", extension="EXTEND"); L(co.outputs[0], ti.inputs[0]); dos = N("ShaderNodeMapRange"); L(se.outputs["Y"], dos.inputs[0]); dos.inputs[1].default_value, dos.inputs[2].default_value, dos.inputs[3].default_value, dos.inputs[4].default_value = -.01, -.05, 0, 1      # le dos seulement
    mu = N("ShaderNodeMath", operation="MULTIPLY"); L(ti.outputs[0], mu.inputs[0]); L(dos.outputs[0], mu.inputs[1]); b = N("ShaderNodeBump"); b.inputs["Strength"].default_value, b.inputs["Distance"].default_value = 1.0, .01 * force; L(mu.outputs[0], b.inputs["Height"])
    if p.inputs["Normal"].links: L(p.inputs["Normal"].links[0].from_socket, b.inputs["Normal"])
    L(b.outputs[0], p.inputs["Normal"])
