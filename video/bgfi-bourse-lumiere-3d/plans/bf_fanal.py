"""Le fanal au nœud bleu, l'objet du film BGFIBourse « Le port, la nuit » (A02, A07, A12, A17).
Fanal de bateau en laiton, 34 cm anse levée, verre strié en anneaux (petite lentille de phare), grille, anse, flamme fixe ; ruban de coton bleu et blanc noué sur l'anse (motif original, bf_fanal_motif.py).

    from bf_fanal import fanal, grappe
    F = fanal(loc, rz=0, watts=9., noeud=True, res="haut")        # origine sous le socle ; la face est tournée vers -Y ; accroché par l'anse au point F["anse"] (0, 0, .338)
        res   : "haut" (gros plan, A02), "moyen" (A07, A12, A17), "loin" (quelques centaines de faces, lueur sans calcul de verre)
        watts : puissance de la lumière (None : pas de lumière) ; eclat : brillance de la flamme ; ruban : couleur linéaire du tissu (le blanc reste blanc)
        rend  : {"vide", "feu" (lumière), "flamme" (objet : son échelle allume ou éteint), "anse", "pieces"}
    allume(F, k)                                                   # k de 0 à 1 : flamme et lumière ensemble (à appeler dans animate ; donner F["flamme"] et F["feu"] à run)
    grappe(nom, pts, rot, ech, rubans=(n, 3), force=(n,))          # des centaines ou des milliers de fanaux « loin » en une seule fois, chacun avec la couleur de son ruban et sa force
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from b3d import *
import numpy as np
BLEU, BLANC_T = (.0056, .0320, .250), (.80, .78, .72); H_ANSE, H_FEU = .338, .1025; CH = (1.0, .60, .26); _c = {}
MOTIF = LIB + "/bf/ruban_masque.png"


def _memo(n, f):
    if n not in _c or _c[n].name not in (bpy.data.materials if isinstance(_c[n], bpy.types.Material) else bpy.data.meshes): _c[n] = f()
    return _c[n]


# ------------------------------------------------------------------ nœuds de matière
class N_:
    def __init__(s, m): s.nt = m.node_tree; s.p = principled(m); s.L = s.nt.links.new
    def met(s, i, v):
        if isinstance(v, bpy.types.NodeSocket): s.L(v, i)
        else: i.default_value = (*v, 1) if i.type == "RGBA" and len(v) == 3 else v
    def n(s, ty, props=None, **e):
        o = s.nt.nodes.new(ty)
        for k, v in (props or {}).items(): setattr(o, k, v)
        for k, v in e.items(): s.met(o.inputs[int(k[1:]) if k[1:].isdigit() else k.replace("_", " ")], v)
        return o
    def f(s, op, a, b=0., c=None, borne=False):
        o = s.nt.nodes.new("ShaderNodeMath"); o.operation = op; o.use_clamp = borne; s.met(o.inputs[0], a); s.met(o.inputs[1], b)
        if c is not None: s.met(o.inputs[2], c)
        return o.outputs[0]
    def att(s, nom, ty="GEOMETRY"): return s.n("ShaderNodeAttribute", dict(attribute_name=nom, attribute_type=ty))
    def rampe(s, x, a, b, c=0., d=1.): return s.n("ShaderNodeMapRange", dict(interpolation_type="SMOOTHSTEP"), _0=x, _1=a, _2=b, _3=c, _4=d).outputs[0]
    def mel(s, f, a, b, mode="MIX"): o = s.n("ShaderNodeMix", dict(data_type="RGBA", blend_type=mode)); s.met(o.inputs[0], f); s.met(o.inputs[6], a); s.met(o.inputs[7], b); return o.outputs[2]
    def bruit(s, v, ech, det=3., rug=.5): return s.n("ShaderNodeTexNoise", Vector=v, Scale=ech, Detail=det, Roughness=rug).outputs[0]
    def uv(s): o = s.nt.nodes.new("ShaderNodeUVMap"); o.uv_map = "uv"; return o.outputs[0]
    def ech(s, v, e): return s.n("ShaderNodeMapping", Vector=v, Scale=e).outputs[0]


def laiton(nom="laiton_fanal", fin=True):
    """laiton entretenu : poli sur les arêtes et là où passe la main, patine brune dans les creux, fines rayures de tour"""
    def f():
        m = material(nom, (.80, .53, .20), .24, 1.0); q = N_(m); ar, cr = q.att("ar").outputs["Fac"], q.att("cr").outputs["Fac"]; ob = q.n("ShaderNodeTexCoord").outputs["Object"]; uv = q.uv()
        g, t = q.bruit(ob, 34, 5., .6), q.bruit(ob, 150, 4., .65)
        k = q.f("ADD", q.f("MULTIPLY_ADD", g, 1.5, -.20), q.f("MULTIPLY_ADD", t, .5, -.25)); k = q.f("ADD", k, q.f("MULTIPLY", ar, .95)); k = q.f("SUBTRACT", k, q.f("MULTIPLY", cr, 1.35)); k = q.f("MAXIMUM", q.f("MINIMUM", k, 1.), 0.)      # 0 patine, 1 poli
        c = q.mel(q.rampe(k, .0, .42), (.075, .038, .016), (.46, .27, .088)); c = q.mel(q.rampe(k, .38, .95), c, (.86, .60, .245)); vert = q.f("MULTIPLY", q.rampe(cr, .55, 1.1), q.rampe(q.bruit(ob, 90, 3.), .56, .70)); c = q.mel(q.f("MULTIPLY", vert, .30), c, (.10, .17, .12)); q.met(q.p.inputs["Base Color"], c)
        ta = q.bruit(ob, 46, 3., .7); r = q.f("ADD", q.rampe(k, .05, .95, .52, .17), q.f("MULTIPLY", q.rampe(ta, .50, .66), .11)); q.met(q.p.inputs["Roughness"], r); q.met(q.p.inputs["Metallic"], q.rampe(k, -.05, .25, .70, 1.0))
        if fin:
            ra = q.bruit(q.ech(uv, (14., 5200., 1.)), 1., 2.); ra2 = q.bruit(q.ech(uv, (420., 60., 1.)), 1., 2.); h = q.f("ADD", q.f("MULTIPLY", ra, .00011), q.f("ADD", q.f("MULTIPLY", q.rampe(ra2, .66, .74), -.00007), q.f("MULTIPLY", q.bruit(ob, 420, 3.), .00016))); b = q.n("ShaderNodeBump", Height=h, Strength=.55, Distance=1.); q.L(b.outputs[0], q.p.inputs["Normal"])
        return m
    return _memo(nom, f)


def verre_strie(nom="verre_strie", ondes=True):
    """verre moulé épais, vraie réfraction ; laisse passer la lumière de la flamme en anneaux clairs et sombres (attribut « ra »)"""
    def f():
        m = material(nom, (.965, .985, .970), .0, 0, Transmission_Weight=1.0, IOR=1.50); q = N_(m); out = next(n for n in q.nt.nodes if n.type == "OUTPUT_MATERIAL"); ob = q.n("ShaderNodeTexCoord").outputs["Object"]
        if ondes: b = q.n("ShaderNodeBump", Height=q.bruit(ob, 70, 2.), Strength=.30, Distance=.0011); q.L(b.outputs[0], q.p.inputs["Normal"])
        lp, tr, mx = q.n("ShaderNodeLightPath"), q.n("ShaderNodeBsdfTransparent"), q.n("ShaderNodeMixShader"); q.met(tr.inputs[0], q.mel(q.att("ra").outputs["Fac"], (.62, .60, .56), (1., .99, .96))); q.L(lp.outputs["Is Shadow Ray"], mx.inputs[0]); q.L(q.p.outputs[0], mx.inputs[1]); q.L(tr.outputs[0], mx.inputs[2]); q.L(mx.outputs[0], out.inputs[0]); return m
    return _memo(nom, f)


def coton(couleur=BLEU, instance_=False, fil=False):
    """coton tissé, deux fils (couleur, blanc), un peu translucide ; fil=True : franges (attribut « bl » : 1 = fil blanc)"""
    nom = "coton_%s%s_%s" % ("fil" if fil else "ruban", "_i" if instance_ else "", "_".join("%.4f" % x for x in couleur))
    def f():
        m = material(nom, couleur, .90, 0, Sheen_Weight=.22, Sheen_Roughness=.5, Specular_IOR_Level=.14); q = N_(m); out = next(n for n in q.nt.nodes if n.type == "OUTPUT_MATERIAL"); coul = q.att("ruban", "INSTANCER").outputs["Color"] if instance_ else couleur
        if fil: c = q.mel(q.att("bl").outputs["Fac"], coul, BLANC_T)
        else:
            uv = q.uv(); t = q.n("ShaderNodeTexImage", dict(image=bpy.data.images.load(MOTIF, check_existing=True))); t.image.colorspace_settings.name = "Non-Color"; q.L(uv, t.inputs[0]); c = q.mel(t.outputs[0], coul, BLANC_T); se = q.n("ShaderNodeSeparateXYZ", Vector=uv); k = math.tau * 78
            tis = q.f("MULTIPLY", q.f("SINE", q.f("MULTIPLY", se.outputs[0], k)), q.f("SINE", q.f("MULTIPLY", se.outputs[1], k))); g = q.bruit(uv, 9, 4., .6); fi = q.bruit(q.ech(uv, (3., 110., 1.)), 1., 2.); c = q.mel(1., c, q.n("ShaderNodeCombineColor", _0=(v := q.f("ADD", q.f("MULTIPLY_ADD", g, .34, .74), q.f("ADD", q.f("MULTIPLY", tis, .06), q.f("MULTIPLY", fi, .16)))), _1=v, _2=v).outputs[0], "MULTIPLY")
            b = q.n("ShaderNodeBump", Height=q.f("ADD", q.f("MULTIPLY", tis, .00004), q.f("ADD", q.f("MULTIPLY", g, .0011), q.f("MULTIPLY", q.f("ABSOLUTE", q.f("SUBTRACT", q.bruit(uv, 3.4, 3., .55), .5)), .0032))), Strength=.8, Distance=1.); q.L(b.outputs[0], q.p.inputs["Normal"])
        q.met(q.p.inputs["Base Color"], c); tl = q.n("ShaderNodeBsdfTranslucent"); q.met(tl.inputs[0], c); mx = q.n("ShaderNodeMixShader"); mx.inputs[0].default_value = .24; q.L(q.p.outputs[0], mx.inputs[1]); q.L(tl.outputs[0], mx.inputs[2]); q.L(mx.outputs[0], out.inputs[0]); return m
    return _memo(nom, f)


# ------------------------------------------------------------------ mailles : tout est une grille de points, avec normales exactes et usure (ar : arête, cr : creux)
def grille(m, n, dec=0): i, j = np.meshgrid(np.arange(m - 1), np.arange(n - 1), indexing="ij"); a = (i * n + j).ravel() + dec; return np.stack([a, a + 1, a + n + 1, a + n], 1)


class Piece:
    def __init__(s): s.V, s.F, s.N, s.A, s.U, s.n = [], [], [], [], [], 0
    def plus(s, V, N, U, ar=0., cr=0., M=None, F=None, x=0.):
        """V, N (m, n, 3), U (m, n, 2) ; M : matrice 4x4 ; x : attribut libre"""
        m, n = V.shape[:2]; V, N = V.reshape(-1, 3), N.reshape(-1, 3)
        if M is not None: M = np.asarray(M, float); V = V @ M[:3, :3].T + M[:3, 3]; N = N @ M[:3, :3].T
        s.F.append((grille(m, n) if F is None else F) + s.n); s.V.append(V); s.N.append(N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)); s.U.append(U.reshape(-1, 2)); s.A.append(np.stack([np.broadcast_to(np.asarray(a, float).reshape(-1) if np.ndim(a) else a, len(V)) for a in (ar, cr, x)], 1)); s.n += len(V); return s
    def maille(s, nom, mats, idx=None):
        V, F, N, A, U = (np.concatenate(q) for q in (s.V, s.F, s.N, s.A, s.U)); me = bpy.data.meshes.new(nom); me.vertices.add(len(V)); me.vertices.foreach_set("co", V.astype(np.float32).ravel()); me.loops.add(4 * len(F)); me.loops.foreach_set("vertex_index", F.astype(np.int32).ravel()); me.polygons.add(len(F)); me.polygons.foreach_set("loop_start", np.arange(0, 4 * len(F), 4, dtype=np.int32)); me.update(calc_edges=True); me.polygons.foreach_set("use_smooth", [True] * len(F))
        me.uv_layers.new(name="uv").data.foreach_set("uv", U[F.ravel()].astype(np.float32).ravel())
        for k, a in enumerate(("ar", "cr", "x")): me.attributes.new(a, "FLOAT", "POINT").data.foreach_set("value", A[:, k].astype(np.float32))
        me.attributes.new("custom_normal", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", N.astype(np.float32).ravel())      # normales libres, exactes même aux pôles
        for m in (mats if isinstance(mats, (list, tuple)) else [mats]): me.materials.append(m)
        return me


def conge(P, n=4, ferme=False, fins=(.0004, .0011, .0024, .005)):
    """profil [(r, z, rayon de l'arrondi)] → points, normales, abscisse, usure. Le métal est à gauche du sens de parcours (on tourne dans le sens inverse des aiguilles autour de lui)."""
    P = [(*p, 0.) if len(p) == 2 else p for p in P]; X = np.array([p[:2] for p in P], float); m = len(P); Q, Nn, S, coins, s = [], [], [], [], 0.; arcs = []
    for i in range(m):
        if not ferme and i in (0, m - 1): arcs.append(None); continue
        a, b = X[i - 1] - X[i], X[(i + 1) % m] - X[i]; la, lb = np.linalg.norm(a), np.linalg.norm(b); a, b = a / la, b / lb; th = math.acos(max(-1, min(1, float(a @ b)))); tour = a[1] * b[0] - a[0] * b[1]
        if math.pi - th < .01: arcs.append(None); continue
        d = min(max(P[i][2], 1e-5) / math.tan(th / 2), la * .48, lb * .48); r = d * math.tan(th / 2); w = a + b; w /= np.linalg.norm(w); c = X[i] + w * (r / math.sin(th / 2)); a0 = math.atan2(*(X[i] + a * d - c)[::-1]); a1 = math.atan2(*(X[i] + b * d - c)[::-1]); da = (a1 - a0 + math.pi) % math.tau - math.pi; k = max(1, int(round(n * abs(da) / (math.pi / 2) + .4))); t = a0 + da * np.linspace(0, 1, k + 1); pt = c + r * np.stack([np.cos(t), np.sin(t)], 1); sg = 1. if da > 0 else -1.; arcs.append((pt, np.stack([np.cos(t), np.sin(t)], 1) * sg, da, r))
    fin = X[0] if arcs[0] is None else arcs[0][0][-1]; ordre = list(range(m)) + ([0] if ferme else [])
    for j, i in enumerate(ordre):
        p0 = None if j == 0 else fin; A = arcs[i]; p1 = X[i] if A is None else A[0][0]
        if j:                                                                        # segment droit : points serrés près des coins, pour l'usure
            L = float(np.linalg.norm(p1 - p0)); u = (p1 - p0) / max(L, 1e-9); no = np.array([u[1], -u[0]]); t = sorted({0., L} | {x for f_ in fins for x in (f_, L - f_) if 0 < x < L} | (set(np.linspace(0, L, max(2, int(L / .012) + 1)).tolist()) if fins else set())); t = [x for k, x in enumerate(t) if k == 0 or x - t[k - 1] > 1e-7]
            for x in t: Q.append(p0 + u * x); Nn.append(no); S.append(s + x)
            s += L
        if ferme and j == m: break
        if A is not None:
            la = abs(A[2]) * A[3]; coins.append((s + la / 2, A[2], A[3] + la / 2)); k = len(A[0]) - 1
            for q in range(0 if j == 0 else 1, k + 1): Q.append(A[0][q]); Nn.append(A[1][q]); S.append(s + la * q / k)
            s += la; fin = A[0][-1]
        else: fin = X[i]
    Q, Nn, S = np.array(Q), np.array(Nn), np.array(S); ar = np.zeros(len(S)); cr = np.zeros(len(S))
    for c, da, r in coins:
        e = np.abs(S - c)
        if ferme: e = np.minimum(e, s - e)
        if da > 0: ar += min(da, 1.6) * np.exp(-(e / (.0009 + r * .8)) ** 2)
        else: cr += min(-da, 1.6) * np.exp(-(e / (.0024 + r * .8)) ** 2)
    return Q, Nn, S, ar, cr


def tour(pc, P, n=96, nc=4, ferme=False, M=None, sec=(0., math.tau), x=None, fins=(.0004, .0011, .0024, .005)):
    """pièce tournée : profil (r, z) autour de l'axe z"""
    Q, Nn, S, ar, cr = conge(P, nc, ferme, fins); a = np.linspace(sec[0], sec[1], n + 1); ca, sa = np.cos(a), np.sin(a); V = np.stack([Q[:, :1] * ca, Q[:, :1] * sa, np.repeat(Q[:, 1:], n + 1, 1)], -1); N = np.stack([Nn[:, :1] * ca, Nn[:, :1] * sa, np.repeat(Nn[:, 1:], n + 1, 1)], -1); U = np.stack(np.broadcast_arrays(a[None] * .05, S[:, None]), -1)
    pc.plus(V, N, U, np.repeat(ar, n + 1), np.repeat(cr, n + 1), M, x=0. if x is None else np.repeat(x(Q), n + 1)); return pc


def repere(P, ferme=False, haut=None):
    P = np.asarray(P, float); T = (np.roll(P, -1, 0) - np.roll(P, 1, 0)) if ferme else np.gradient(P, axis=0); T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-12); a = np.array(haut if haut is not None else (.13, .99, .08)); a = a - T[0] * (a @ T[0]); a /= np.linalg.norm(a); A = [a]
    for i in range(1, len(P)): v = A[-1] - T[i] * (A[-1] @ T[i]); A.append(v / max(np.linalg.norm(v), 1e-9))
    A = np.array(A); return T, A, np.cross(T, A)


def tube(pc, P, r, n=12, M=None, ar=.35, cr=0., bouts=True, x=0.):
    """fil de rayon r (nombre ou liste) le long de P"""
    P = np.asarray(P, float); T, A, B = repere(P); r = np.broadcast_to(np.asarray(r, float), len(P)); a = np.linspace(0, math.tau, n + 1); D = A[:, None] * np.cos(a)[None, :, None] + B[:, None] * np.sin(a)[None, :, None]; V = P[:, None] + D * r[:, None, None]; N = D
    if bouts: V = np.concatenate([np.repeat(P[:1, None] - T[:1, None] * r[0] * .35, n + 1, 1), V, np.repeat(P[-1:, None] + T[-1:, None] * r[-1] * .35, n + 1, 1)]); N = np.concatenate([np.repeat(-T[:1, None], n + 1, 1), N, np.repeat(T[-1:, None], n + 1, 1)])
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(V[:, 0], axis=0), axis=1))]; pc.plus(V, N, np.stack(np.broadcast_arrays(s[:, None], a[None] * .01), -1), ar, cr, M, x=x if np.ndim(x) == 0 else np.repeat(np.asarray(x), n + 1)); return pc


def boule(pc, c, r, n=14, m=8, ar=.5, cr=0., ech=(1, 1, 1), M=None):
    t = np.linspace(0, math.pi, m); a = np.linspace(0, math.tau, n + 1); D = np.stack([np.sin(t)[:, None] * np.cos(a), np.sin(t)[:, None] * np.sin(a), np.broadcast_to(np.cos(t)[:, None], (m, n + 1))], -1)[::-1]; e = np.asarray(ech, float); pc.plus(np.asarray(c, float) + D * r * e, D / e, D[..., :2] * r, ar, cr, M); return pc


def tore(pc, R, r, z, n=96, k=12, torsade=0, prof=.0, ar=.35, cr=0.):
    a = np.linspace(0, math.tau, n + 1); b = np.linspace(0, math.tau, k + 1); u = np.cos(b)[:, None] * np.ones(n + 1); w = np.sin(b)[:, None] * np.ones(n + 1); g = np.cos(torsade * a[None] + b[:, None]) if torsade else 0 * u; ry = r + prof * g; V = np.stack([(R + ry * u) * np.cos(a), (R + ry * u) * np.sin(a), z + ry * w], -1); du, dv = np.gradient(V, axis=1), np.gradient(V, axis=0); N = np.cross(du, dv); ce = np.stack([R * np.cos(a), R * np.sin(a), 0 * a + z], -1); N *= np.sign((N * (V - ce)).sum(-1, keepdims=True)) + 1e-9
    pc.plus(V, N, np.stack(np.broadcast_arrays(a[None] * R, b[:, None] * r), -1), ar + (.75 * np.clip(g, 0, 1)).ravel() if torsade else ar, cr + (.9 * np.clip(-g, 0, 1)).ravel() if torsade else cr); return pc


def percee(pc, r, z0, z1, n, la, ha, ep=.0011, k=24):
    """bande de tôle percée de n fentes arrondies (demi-largeur la, demi-hauteur ha)"""
    zc, hz, w = (z0 + z1) / 2, (z1 - z0) / 2, math.pi / n * r; t = np.linspace(0, math.tau, k + 1); c, s_ = np.cos(t), np.sin(t); e = .45; tr = np.stack([la * np.sign(c) * np.abs(c) ** e, ha * np.sign(s_) * np.abs(s_) ** e], 1); f = np.minimum(w / np.maximum(np.abs(c) * 1., 1e-9), hz / np.maximum(np.abs(s_), 1e-9)); ca = np.stack([c * f, s_ * f], 1)
    for j in range(n):
        a0 = (j + .5) / n * math.tau
        def pos(q, rr): a = a0 + q[..., 0] / r; return np.stack([rr * np.cos(a), rr * np.sin(a), zc + q[..., 1]], -1), np.stack([np.cos(a), np.sin(a), 0 * a], -1)
        L = [ca * (1 - u) + (tr * 1.0) * u for u in (0, .7, 1.)]; Vp = [pos(q, r) for q in L]; V = np.stack([v for v, _ in Vp]); N = np.stack([v for _, v in Vp]); V2 = np.stack([pos(tr, r)[0], pos(tr, r - ep)[0]]); no = -np.stack([-np.sin(a0) * c, np.cos(a0) * c, s_], -1)
        U = np.stack([a0 * .05 + np.stack(L)[..., 0], np.stack(L)[..., 1]], -1); pc.plus(V[:, ::-1], N[:, ::-1], U[:, ::-1], np.repeat([0., .1, .9], k + 1)); pc.plus(V2[:, ::-1], np.stack([no, no])[:, ::-1], np.stack([tr, tr])[:, ::-1], .2, .5)
    return pc


# ------------------------------------------------------------------ profils (r, z, arrondi), en mètres
RESERVOIR = [(0, .0022), (.0545, .0022, .001), (.0568, 0, .0008), (.0672, 0, .0030), (.0672, .0062, .0030), (.0624, .0062, .0010), (.0624, .0148, .0003), (.0617, .0153, .0002), (.0624, .0158, .0003), (.0624, .0352, .0003), (.0617, .0357, .0002), (.0624, .0362, .0003), (.0624, .0426, .0008), (.0650, .0426, .0021), (.0650, .0470, .0021), (.0618, .0470, .0008), (.0600, .0500, .0040), (.0505, .0560, .0050), (.0478, .0568, .0010), (.0478, .0596, .0005), (.0, .0596)]
GALERIE = [(.0460, .0588), (.0612, .0588, .0008), (.0632, .0602, .0012), (.0632, .0650, .0012), (.0612, .0664, .0010), (.0578, .0664, .0006), (.0578, .0642, .0006), (.0420, .0642)]
COURONNE = [(.0480, .1604), (.0574, .1604, .0005), (.0574, .1566, .0006), (.0614, .1566, .0010), (.0636, .1580, .0012), (.0636, .1636, .0012), (.0614, .1652, .0010), (.0560, .1652)]
CHAPEAU = [(.0560, .1650), (.0622, .1650, .0006), (.0622, .1676, .0010), (.0560, .1722, .010), (.0412, .1836, .014), (.0340, .1926, .004), (.0340, .1948, .0004), (.0356, .1948, .0010), (.0356, .1976, .0010), (.0322, .1976, .0004), (.0315, .1980)]
COLLET = [(.0300, .2150), (.0332, .2150, .0008), (.0332, .2176, .0008), (.0290, .2176)]
COIFFE = [(.0290, .2174), (.0424, .2168, .0008), (.0440, .2184, .0013), (.0434, .2204, .0013), (.0330, .2262, .012), (.0150, .2306, .010), (.0084, .2314, .002), (.0084, .2334, .0008), (.0058, .2348, .0012), (.0064, .2378, .0024), (.0045, .2408, .0024), (0, .2414)]
BEC = [(.0400, .0640), (.0300, .0642, .001), (.0290, .0668, .0010), (.0180, .0686, .003), (.0150, .0750, .004), (.0168, .0806, .002), (.0150, .0856, .003), (.0085, .0892, .004), (.0056, .0896, .001), (.0052, .0880)]
Z0V, Z1V, ZC = .0646, .1584, H_FEU


def profil_verre():
    """anneaux d'une petite lentille de phare : ceinture bombée à la hauteur de la flamme, puis prismes au-dessus et au-dessous"""
    env = lambda z: .0532 - .0034 * ((z - .110) / .047) ** 2; P = [(.0455, Z0V, .0006), (env(Z0V) - .0010, Z0V, .0008)]; hc = .0098; bas = np.linspace(Z0V + .0016, ZC - hc, 5); haut = np.linspace(ZC + hc, Z1V - .0016, 7)
    for a, b in zip(bas[:-1], bas[1:]): P += [(env(a) - .0016, a + .0003, .0005), (env(b) + .0011, b - .0009, .0007)]                         # sous la flamme : plus épais vers le haut
    P += [(env(ZC - hc) - .0010, ZC - hc, .0005)] + [(env(ZC) + .0024 - .0030 * u * u, ZC + hc * u, .02) for u in (-.86, -.5, 0., .5, .86)] + [(env(ZC + hc) - .0010, ZC + hc, .0005)]
    for a, b in zip(haut[:-1], haut[1:]): P += [(env(a) + .0011, a + .0009, .0007), (env(b) - .0016, b - .0003, .0005)]
    return P + [(env(Z1V) - .0010, Z1V, .0008), (.0450, Z1V, .0006), (.0446, .110, .05)]


def chemin_anse(n=90):
    t = np.linspace(0, math.pi, n); c, s_ = np.cos(t), np.sin(t); return np.stack([.0690 * np.sign(c) * np.abs(c) ** .86, 0 * t, .1800 + (H_ANSE - .1800) * np.abs(s_) ** .80], 1)


FIN = {"haut": dict(n=132, nc=5, nv=176, ncv=4, rod=14, anse=110, kt=16, fente=28, ru=170, rv=25), "moyen": dict(n=44, nc=2, nv=64, ncv=2, rod=8, anse=40, kt=8, fente=12, ru=54, rv=11)}


def laitons(res):
    """tout le métal du fanal en un seul maillage"""
    q = FIN[res]; pc = Piece(); n, nc = q["n"], q["nc"]
    for P in (RESERVOIR, GALERIE, COURONNE, CHAPEAU, COLLET, COIFFE): tour(pc, P, n, nc)
    tour(pc, BEC, n // 2, nc); tore(pc, .0634, .0021, .0098, n * 3 if res == "haut" else n * 2, q["kt"], 88 if res == "haut" else 44, .00055); percee(pc, .0318, .1974, .2154, 18, .0029, .0058, .0011, q["fente"])
    for k in range(6):                                                               # grille : six tiges, aucune devant la flamme
        a = math.radians(60 * k); z = np.linspace(0, 1, q["rod"] * 2); rr = .0628 + .0036 * np.sin(np.pi * z) ** .6; P = np.stack([rr * math.cos(a), rr * math.sin(a), .0626 + (.1614 - .0626) * z], 1); tube(pc, P, .00165, q["rod"])
        for zz, rs in ((.0626, .0640), (.1609, .0644)): boule(pc, (rs * math.cos(a), rs * math.sin(a), zz), .0027, q["rod"], q["rod"] // 2 + 2, .7, .25)
        for zz in (.0846, .1372): u = (zz - .0626) / (.1614 - .0626); rs = .0628 + .0036 * math.sin(math.pi * u) ** .6 + .0010; boule(pc, (rs * math.cos(a), rs * math.sin(a), zz), .0025, q["rod"], q["rod"] // 2 + 2, .45, .35)
    for zz in (.0846, .1372): u = (zz - .0626) / (.1614 - .0626); tore(pc, .0628 + .0036 * math.sin(math.pi * u) ** .6 + .0021, .0014, zz, n, q["rod"])
    for s_ in (1, -1):                                                               # oreilles, rivets et bout de l'anse
        M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = (0, s_, 0), (0, 0, 1), (s_, 0, 0), (s_ * .0618, 0, 0); H = [(-.0085, .1590), (.0085, .1590), (.0085, .1770), (.0060, .1850), (0, .1880), (-.0060, .1850), (-.0085, .1770)]; plaque(pc, H, .0034, .0011, M, nc)
        for zz, y in ((.1650, -.0045), (.1650, .0045)): boule(pc, (s_ * .0655, y, zz), .0019, q["rod"], q["rod"] // 2 + 2, .8, .1, (.7, 1, 1))
        tube(pc, [(s_ * x, 0, .1800) for x in (.0600, .0640, .0690, .0700)], .0024, q["rod"]); boule(pc, (s_ * .0712, 0, .1800), .0036, q["rod"], q["rod"] // 2 + 2, .8, .1)
    P = chemin_anse(q["anse"]); P[0], P[-1] = (.0690, 0, .1800), (-.0690, 0, .1800); tube(pc, P, .0023, q["rod"], ar=.55)
    a = math.radians(-38); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = (0, 0, 1), (-math.sin(a), math.cos(a), 0), (math.cos(a), math.sin(a), 0), (0, 0, .0533)       # molette de la mèche
    tube(pc, [(0, 0, z) for z in (.048, .056, .072)], .0016, q["rod"], M); molette(pc, .0076, .0710, .0752, 26 if res == "haut" else 12, M); a = math.radians(-138); u = np.array([math.cos(a) * .5, math.sin(a) * .5, .866]); e = np.array([-math.sin(a), math.cos(a), 0]); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = e, np.cross(u, e), u, (.0560 * math.cos(a), .0560 * math.sin(a), .0508); tube(pc, [(0, 0, 0), (0, 0, .004)], .0052, q["rod"] * 2, M); molette(pc, .0068, .0036, .0078, 22 if res == "haut" else 10, M)      # bouchon de remplissage
    return pc.maille("fanal_laiton_" + res, laiton("laiton_fanal_" + res, res == "haut"))


def plaque(pc, C, ep, bi, M, nc=3):
    """plaque découpée (contour C dans le plan local xy, sens direct), épaisseur ep, chanfrein bi"""
    C = np.array(C, float); n = len(C); c = C.mean(0); D = np.roll(C, -1, 0) - C; no = np.stack([D[:, 1], -D[:, 0]], 1); no /= np.linalg.norm(no, axis=1, keepdims=True); L = []
    for i in range(n): L += [(C[i], no[i - 1]), ((C[i] + 1e-9), no[i])]
    P = np.array([q[0] for q in L] + [L[0][0]]); N2 = np.array([q[1] for q in L] + [L[0][1]]); mi = N2 / 2 + np.roll(N2, 1, 0) / 2; k = len(P); R = [(P, 0., N2, 0), (P, ep - bi, N2, 0)]
    for t in np.linspace(0, math.pi / 2, nc + 1): R.append((P - (P - c) / np.linalg.norm(P - c, axis=1, keepdims=True) * bi * (1 - math.cos(t)), ep - bi + bi * math.sin(t), N2 * math.cos(t), math.sin(t)))
    R.append((np.repeat(c[None], k, 0), ep, N2 * 0, 1.)); V = np.stack([np.c_[p, np.full(k, z)] for p, z, _, _ in R]); N = np.stack([np.c_[a, np.full(k, b)] for _, _, a, b in R]); pc.plus(V, N, V[..., :2], np.repeat([0, .5] + [.9] * (nc + 1) + [.1], k), np.repeat([.6, .1] + [0] * (nc + 2), k), M); return pc


def molette(pc, r, z0, z1, dents, M):
    k = dents * 4; a = np.linspace(0, math.tau, k + 1); g = .5 + .5 * np.cos(a * dents); rr = r - .0006 + .0006 * g; b = .0005; R = [(.0001, z0, 0, -1), (r - .0012, z0, 0, -1), (None, z0 + b, 1, 0), (None, z1 - b, 1, 0), (r - .0012, z1, 0, 1), (.0001, z1, 0, 1)]; V = np.stack([np.stack([(rr if x is None else x) * np.cos(a), (rr if x is None else x) * np.sin(a), 0 * a + z], -1) for x, z, _, _ in R]); N = np.stack([np.stack([u * np.cos(a), u * np.sin(a), 0 * a + w], -1) for _, _, u, w in R]); ar = np.stack([0 * g + (.15 if x is not None else 0) + (.9 * g if x is None else 0) for x, *_ in R]); cr = np.stack([(.8 * (1 - g) if x is None else 0 * g) for x, *_ in R]); pc.plus(V, N, V[..., :2], ar.ravel(), cr.ravel(), M); return pc


# ------------------------------------------------------------------ le ruban
LR = .0420                                                                           # largeur du ruban (m)
pas_ = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))


def bande(C, W, dist, nv, plis=3.0, ph=0., creux=0., serre=.34, l0=.030, u0=0., frise=None):
    """ruban : ligne médiane C (n, 3), sens de la largeur W (n, 3), dist (n) = distance au nœud le long du tissu ; froncé près du nœud, plis qui s'ouvrent en s'éloignant"""
    C, W = np.asarray(C, float), np.asarray(W, float); T = np.gradient(C, axis=0); ds = np.linalg.norm(T, axis=1); T /= np.maximum(ds[:, None], 1e-12); W = W - T * (W * T).sum(1, keepdims=True); W /= np.linalg.norm(W, axis=1, keepdims=True); Nn = np.cross(W, T); v = np.linspace(-.5, .5, nv); g = pas_(dist, .002, l0)[:, None]; la = LR * (serre + (1 - serre) * g)
    am = .0046 * (1 - g) ** .70 + .0021 * (1 - pas_(dist, .02, .060))[:, None]; h = am * np.sin(math.tau * plis * v[None] * (1 - .25 * g) + ph + 9 * dist[:, None]) * (1 - .3 * np.abs(2 * v)) + creux * np.cos(math.pi * v)[None] * g
    if frise is not None: h = h + frise(dist[:, None], v[None])
    V = C[:, None] + W[:, None] * (la * v)[..., None] + Nn[:, None] * h[..., None]; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; U = np.stack(np.broadcast_arrays(u0 + s[:, None] / LR, v[None] + .5), -1); return V, U


def normales(V): du, dv = np.gradient(V, axis=0), np.gradient(V, axis=1); N = np.cross(dv, du); return N / np.maximum(np.linalg.norm(N, axis=-1, keepdims=True), 1e-12)


def rayon_fanal(z):
    """rayon extérieur du fanal à la hauteur z : le tissu se pose dessus sans entrer"""
    if not hasattr(rayon_fanal, "t"):
        Z = np.linspace(0, .245, 491); R = np.zeros(491)
        for P in (RESERVOIR, GALERIE, COURONNE, CHAPEAU, COLLET, COIFFE):
            Q = conge(P, 4)[0]
            for a, b in zip(Q[:-1], Q[1:]):
                lo, hi = sorted((a[1], b[1])); k = (Z >= lo - 3e-4) & (Z <= hi + 3e-4); R[k] = np.maximum(R[k], max(a[0], b[0]) if hi - lo < 1e-6 else a[0] + (b[0] - a[0]) * np.clip((Z[k] - a[1]) / (b[1] - a[1]), 0, 1))
        R[(Z > .066) & (Z < .157)] = .0682; R[(Z > .1975) & (Z < .2155)] = .0322; rayon_fanal.brut = (Z, R.copy()); A_ = np.maximum.accumulate(R[::-1])[::-1]; A_[Z > .2168] = np.where(R[Z > .2168] > 0, R[Z > .2168], 0); rayon_fanal.t = (Z, A_)
    return np.interp(z, *rayon_fanal.t, right=0.)


def poser_sur(V, jeu=.0016, fois=0):
    """repousse le tissu hors du chapeau et de la grille ; fois : pan qui pend DEVANT (poussé vers nous seulement, puis adouci)"""
    V = V.copy(); V0 = V.copy()
    for i in range(fois + 1):
        z = V[..., 2]; r = np.hypot(V[..., 0], V[..., 1]); R = rayon_fanal(z) + jeu; dedans = (r < R) & (z < .2425)
        if fois: V[..., 1] = np.where(dedans, np.minimum(V[..., 1], -np.sqrt(np.maximum(R * R - V[..., 0] ** 2, 0))), V[..., 1])
        else: k = np.where(dedans, R / np.maximum(r, 1e-6), 1.); V[..., 0] *= k; V[..., 1] *= k
        if i < fois: D = V - V0; D[1:-1] = D[1:-1] * .4 + (D[:-2] + D[2:]) * .3; D[:, 1:-1] = D[:, 1:-1] * .6 + (D[:, :-2] + D[:, 2:]) * .2; V = V0 + D
    return V


NOEUD = dict(t=.785, roulis=12., lacet=-12.)                                         # place du nœud sur l'anse (part du tour, depuis la droite ; .735 = épaule gauche vue de face), inclinaison


def dense(V, k, axe=0):
    """grille de points resserrée k fois le long d'un axe (courbes de Catmull-Rom)"""
    if k == 1: return V
    V = np.moveaxis(np.asarray(V, float), axe, 0); n = len(V); t = np.linspace(0, n - 1, (n - 1) * k + 1); i = np.minimum(t.astype(int), n - 2); f = (t - i).reshape(-1, *[1] * (V.ndim - 1)); P = lambda d: V[np.clip(i + d, 0, n - 1)]; a, b, c, d = P(-1), P(0), P(1), P(2)
    return np.moveaxis(b + .5 * f * (c - a + f * (2 * a - 5 * b + 4 * c - d + f * (3 * (b - c) + d - a))), 0, axe)


def lisse(V, k):
    """le coton garde ses plis, pas les bosses d'un point à l'autre"""
    for _ in range(k):
        W = V.copy(); W[1:-1] = V[1:-1] * .5 + (V[:-2] + V[2:]) * .25; V = W.copy(); V[:, 1:-1] = W[:, 1:-1] * .5 + (W[:, :-2] + W[:, 2:]) * .25
    return V


def ruban(res="haut", graine=5):
    """le nœud de pagne : une bande de coton déchirée, nouée à la main. Les deux boucles et les deux pans viennent de la simulation (bf_fanal_noeud.py → lib/bf/noeud.npz) ; le cœur du nœud et le tour d'anse sont tournés ici. Rend (Piece tissu, Piece fils)"""
    haut = res == "haut"; g = np.random.default_rng(graine); pc, fr = Piece(), Piece(); Z = np.load(LIB + "/bf/noeud.npz"); K = Z["K"]; A = chemin_anse(401); i = int(NOEUD["t"] * 400); tg = A[i + 1] - A[i - 1]; tg /= np.linalg.norm(tg); ex, ey, ez = np.array([1., 0, 0]), np.array([0, -1., 0]), np.array([0, 0, 1.]); EP = .00026
    def drap(V, u0, du=1., v0=.5, dv=1.):
        """une épaisseur de tissu : deux faces et la tranche"""
        m, n = V.shape[:2]; N = normales(V); d = np.linalg.norm(np.diff(V, axis=0), axis=2).mean(1); s_ = np.r_[0, np.cumsum(d)]; U = np.stack(np.broadcast_arrays(u0 + du * s_[:, None] / LR, v0 + dv * np.linspace(-.5, .5, n)[None]), -1); e = np.abs(np.linspace(-1, 1, n)); ar = np.tile(e, m); T = np.concatenate([V + N * EP, (V - N * EP)[:, ::-1], (V + N * EP)[:, :1]], 1); NT = np.concatenate([N, -N[:, ::-1], N[:, :1]], 1); UT = np.concatenate([U, U[:, ::-1], U[:, :1]], 1)
        pc.plus(T, NT, UT, np.concatenate([np.tile(e, (m, 1))] * 2 + [np.ones((m, 1))], 1).ravel()); return V, U, N
    LISIERE = []; BOUTS = []
    for nom, u0 in (("p2", .80), ("p1", .30), ("b2", .15), ("b1", .55)):
        V = lisse(Z[nom].astype(float), 3 if nom[0] == "p" else 2); V = dense(dense(V, 3, 0), 3, 1) if haut else V[::2, ::2] if (len(V) - 1) % 2 == 0 else np.concatenate([V[::2, ::2], V[-1:, ::2]]); v = np.linspace(-1, 1, V.shape[1]); m = len(V)
        q = np.r_[0, np.cumsum(np.linalg.norm(np.diff(V, axis=0), axis=2).mean(1))]; dech = [.00055 * np.sin(q * 900 + k) * np.sin(q * 2300 + 2 * k) + .0007 * np.sin(q * 310 + 3 * k) for k in (1, 4)]                         # bords déchirés : jamais tout à fait droits
        L_ = V[:, -1] - V[:, 0]; L_ /= np.linalg.norm(L_, axis=1, keepdims=True); V = V + L_[:, None] * ((dech[1][:, None] * np.clip(v, 0, 1)[None] ** 4 - dech[0][:, None] * np.clip(-v, 0, 1)[None] ** 4))[..., None]
        if nom[0] == "p": T = V[-1] - V[-3]; T /= np.linalg.norm(T, axis=1, keepdims=True); bi = (.0032 * v + .0010 * np.sin(v * 7 + 1) + .0006 * np.sin(v * 19)) * (1 if nom == "p1" else -1); V = V + (pas_(q, q[-1] * .72, q[-1])[:, None] * bi[None])[..., None] * T[None]
        V, U, N = drap(V, u0); LISIERE.append((V, U, N, nom)); BOUTS += [(V, U)] if nom[0] == "p" else []
    # cœur du nœud : la bande qui serre passe en biais par-dessus une première, froncée ; ni l'une ni l'autre n'est ronde
    for tilt, ry, rz, dx, dy, dz, lar, ph, u0 in ((40, .0150, .0118, .0020, .0098, -.0040, .0092, 2.2, .10), (-18, .0158, .0136, -.0004, .0108, .0010, .0108, .3, .02)):
        m, k = (84, 29) if haut else (26, 9); a = np.linspace(math.pi - .15, 3 * math.pi + .2, m); v = np.linspace(-1, 1, k); r_ = 1 + .07 * np.cos(v[None] * 9.4 + .8 * np.sin(a + ph)[:, None] + ph) + .045 * np.sin(v[None] * 17 + 2.1 * a[:, None] + ph) - .16 * np.abs(v[None]) ** 3 + .06 * np.sin(2 * a + ph)[:, None] + .03 * np.sin(3 * a + 2 * ph)[:, None]
        X = lar * (1 + .16 * np.cos(a + ph))[:, None] * v[None] + .0011 * np.sin(2 * a + ph)[:, None]; Y = ry * np.cos(a)[:, None] * r_; Zz = rz * np.sin(a)[:, None] * r_; ti = math.radians(tilt); V = K + ex * dx + ey * dy + ez * dz + (X * math.cos(ti) - Zz * math.sin(ti))[..., None] * ex + Y[..., None] * ey + (X * math.sin(ti) + Zz * math.cos(ti))[..., None] * ez; drap(V[::-1], u0, .8, .5, .62)
    # tour d'anse : deux spires serrées de chaque côté
    for sg in (1, -1):
        m, k = (70, 9) if haut else (24, 5); a = np.linspace(0, math.tau * 1.35, m); v = np.linspace(-.5, .5, k); e1 = np.cross(tg, ey); e1 /= np.linalg.norm(e1); e2 = np.cross(tg, e1); al = sg * (.0062 + a / math.tau * .0066); rr = .0031 + .0008 * (1 - np.abs(2 * v)) + .0004 * np.cos(v * 17); V = K + tg * (al[:, None, None] + v[None, :, None] * .0108) + rr[None, :, None] * (e1 * np.cos(a)[:, None, None] + e2 * np.sin(a)[:, None, None]) * (1 + .10 * a[:, None, None] / math.tau); drap(V if sg > 0 else V[::-1], sg * .3, .5, .5, .9)
    # fils : franges au bout des pans, chacune de la couleur du motif à cet endroit ; quelques fils tirés le long des bords déchirés
    im = _masque(); teinte = lambda u, v: float(im[int(np.clip(v, 0, 1) * (im.shape[0] - 1)), int((u % 1) * (im.shape[1] - 1))]); rf = .00016 if haut else .0004
    for V, U in BOUTS:
        E, T = V[-1], V[-1] - V[-4 if haut else -2]; T /= np.linalg.norm(T, axis=1, keepdims=True); Lt = E[-1] - E[0]; Lt /= np.linalg.norm(Lt); nf = 90 if haut else 18
        for j in range(nf): x = (j + g.uniform(.05, .95)) / nf * (V.shape[1] - 1); b = int(x); h = x - b; p = E[b] * (1 - h) + E[b + 1] * h; l = g.uniform(.0025, .0085) * (1.7 if g.random() < .12 else 1); di = Lt * g.normal(0, .38) + ey * g.normal(0, .30) - ez * .35; w = np.linspace(0, 1, 6)[:, None]; tube(fr, p - T[b] * .0010 + T[b] * (l * w) + di * (l * w ** 2) + Lt * (.0005 * np.sin(w * g.uniform(4, 12) + g.random() * 6)) * w, rf * np.linspace(1, .6, 6), 4, ar=0, bouts=False, x=teinte(U[-1, b, 0], U[-1, b, 1]))
    if haut:
        for V, U, N, nom in LISIERE:
            for k in (0, -1):
                for j in range(int(len(V) * .62)): i = int(g.integers(4 if nom[0] == "p" else 9, len(V) - (2 if nom[0] == "p" else 9))); so = V[i, k] - V[i, 1 if k == 0 else -2]; so /= np.linalg.norm(so); t = V[min(i + 1, len(V) - 1), k] - V[i - 1, k]; t /= np.linalg.norm(t); l = g.uniform(.0008, .0026) * (2.6 if g.random() < .07 else 1); w = np.linspace(0, 1, 5)[:, None]; tube(fr, V[i, k] - so * .0006 + so * (l * w) + (t * g.normal(0, .8) + N[i, k] * g.normal(0, .6) - ez * .25) * (l * w ** 2), .00011, 3, ar=0, bouts=False, x=teinte(U[i, k, 0], U[i, k, 1]))
    return pc, fr


def _masque():
    if "im" not in _c: im = bpy.data.images.load(MOTIF, check_existing=True); w, h = im.size; a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a); _MASQUE.append(a.reshape(h, w, 4)[..., 0]); _c["im"] = im
    return _MASQUE[-1]


_MASQUE = []


# ------------------------------------------------------------------ le fanal
def _maille_verre(res):
    q = FIN[res]; pc = Piece(); env = lambda Q: np.where(Q[:, 0] < .047, 1., np.clip((Q[:, 0] - (.0532 - .0034 * ((Q[:, 1] - .110) / .047) ** 2) + .0014) / .0024, 0, 1)); tour(pc, profil_verre(), q["nv"], q["ncv"], True, x=env); me = pc.maille("fanal_verre_" + res, verre_strie("verre_strie_" + res, res == "haut")); a = me.attributes["x"]; a.name = "ra"; return me


def _fil(res, coul):
    p, f = ruban(res); a = p.maille("fanal_ruban_" + res, coton(coul)); b = f.maille("fanal_franges_" + res, coton(coul, fil=True)); b.attributes["x"].name = "bl"; return a, b


def _maille_ampoule(r=.0094, col=.0047, h=.0030):
    """globe de rayon r sur un col de rayon col ; origine à la base du col"""
    n, m = 44, 40; V, F = [], []; zc = r + h
    for i in range(n + 1):
        z = zc - (r + h) * math.cos(math.pi * i / n) if i <= n // 2 else zc + r * math.sin(math.pi * (i / n - .5)); q = math.sqrt(max(0., r * r - (z - zc) ** 2)); q = max(q, col) if z < zc else q
        for j in range(m): b = j / m * math.tau; V.append((q * math.cos(b), q * math.sin(b), z))
    for i in range(n):
        for j in range(m): F.append((i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j))
    me = bpy.data.meshes.new("ampoule"); me.from_pydata(V, [], F); me.polygons.foreach_set("use_smooth", [True] * len(F)); me.update(); return me


def ampoule(eclat=45.):
    """ampoule à globe dépoli, lumière fixe : pas de flamme, pour qu'on ne lise jamais « bougie » ni « veillée » (traitement, partie 6). Rend l'objet, l'entrée de force à régler, la force à plein feu."""
    m = bpy.data.materials.new("ampoule"); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes, nt.links; p = next(n for n in N if n.type == "BSDF_PRINCIPLED"); ly = N.new("ShaderNodeLayerWeight"); ly.inputs[0].default_value = .5; r = N.new("ShaderNodeValToRGB"); L.new(ly.outputs["Facing"], r.inputs[0])
    E = r.color_ramp.elements; E[0].position, E[0].color = 0, (1, .78, .45, 1); E[1].position, E[1].color = 1, (.34, .155, .050, 1); q = E.new(.45); q.color = (.80, .53, .26, 1)                                      # plus clair au centre, doux au bord : verre dépoli éclairé de l'intérieur
    p.inputs["Base Color"].default_value = (.62, .57, .49, 1); p.inputs["Roughness"].default_value = .45; L.new(r.outputs[0], p.inputs["Emission Color"]); f = .45 * eclat; p.inputs["Emission Strength"].default_value = f
    o = link(bpy.data.objects.new("ampoule", _memo("ampoule", _maille_ampoule).copy())); o.data.materials.append(m); o.visible_shadow = o.visible_diffuse = o.visible_glossy = False; return o, p.inputs["Emission Strength"], f


def fanal(loc=(0, 0, 0), rz=0., watts=9., noeud=True, res="haut", eclat=45., ruban=None, col=None):
    """pose un fanal (voir l'en-tête du fichier). Les maillages sont partagés d'un exemplaire à l'autre."""
    coul = tuple(ruban or BLEU); e = link(bpy.data.objects.new("fanal", None), col); R = {"vide": e, "pieces": [], "anse": Vector((0, 0, H_ANSE)), "watts": watts, "flamme": None, "feu": None}
    def objet(nom, me): o = link(bpy.data.objects.new(nom, me), col); o.parent = e; R["pieces"].append(o); return o
    if res == "loin":
        me = _memo("loin", _loin); o = objet("fanal_loin", me); o["ruban"] = [*coul, 1.]; o["force"] = 1.
    else:
        objet("laiton", _memo("laiton_" + res, lambda: laitons(res))); objet("verre", _memo("verre_" + res, lambda: _maille_verre(res)))
        me = box("meche", (.0100, .0026, .0046), (0, 0, 0), _memo("meche", lambda: material("meche", (.016, .010, .008), .9)), .0006, 2); me.location = (0, 0, .0904); me.parent = e; R["pieces"].append(me)
        if noeud:
            k = "ruban_%s_%s" % (res, coul); _c.setdefault(k, None); r = _c[k]
            if r is None or r[0].name not in bpy.data.meshes: r = _c[k] = _fil(res, coul)
            objet("ruban", r[0]); objet("franges", r[1])
        f, R["ampoule"], R["eclat"] = ampoule(eclat); f.location = (0, 0, .0912); f.parent = e; R["flamme"] = f; link(f, col) if col and f.name not in col.objects else None
    if watts is not None:
        l = bpy.data.lights.new("feu", "POINT"); l.energy, l.color, l.shadow_soft_size = watts, CH, .0050 if res != "loin" else .03; o = link(bpy.data.objects.new("feu", l), col); o.location = (0, 0, H_FEU); o.parent = e; o.visible_transmission = False; R["feu"] = o
    e.location, e.rotation_euler[2] = loc, rz; return R


def allume(F, k):
    """k : 0 éteint (globe dépoli, pâle), 1 plein feu"""
    if F.get("ampoule"): F["ampoule"].default_value = F["eclat"] * max(k, 0.) ** 1.3
    if F["feu"]: F["feu"].data.energy = F["watts"] * k


# ------------------------------------------------------------------ version lointaine : un seul maillage de quelques centaines de faces, sans texture
def _mat_loin(quoi):
    if quoi == "laiton": return laiton("laiton_fanal_loin", False)
    if quoi == "ruban":
        m = material("ruban_loin", BLEU, .85); q = N_(m); a = q.att("ruban", "INSTANCER"); b = q.att("ruban", "OBJECT"); bl = q.att("cr").outputs["Fac"]; c = q.n("ShaderNodeVectorMath", dict(operation="ADD"), _0=a.outputs["Color"], _1=b.outputs["Color"]).outputs[0]; q.met(q.p.inputs["Base Color"], q.mel(bl, c, BLANC_T)); return m
    m = bpy.data.materials.new("verre_fanal_loin"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); n = nt.nodes.new; L = nt.links.new; e, t, x, lp, o, g, ra, fo, fi, ad, mu = (n("ShaderNode" + k) for k in ("Emission", "BsdfTransparent", "MixShader", "LightPath", "OutputMaterial", "NewGeometry", "ValToRGB", "Attribute", "Attribute", "Math", "Math"))
    z = n("ShaderNodeAttribute"); z.attribute_name = "cr"; L(z.outputs["Fac"], ra.inputs[0]); E = ra.color_ramp.elements; E[0].position, E[0].color = 0, (.22, .075, .016, 1); E[1].position, E[1].color = 1, (1, .70, .34, 1); fo.attribute_type, fo.attribute_name = "INSTANCER", "force"; fi.attribute_type, fi.attribute_name = "OBJECT", "force"; ad.operation = "ADD"; L(fo.outputs["Fac"], ad.inputs[0]); L(fi.outputs["Fac"], ad.inputs[1]); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = 6.; L(ad.outputs[0], mu.inputs[0]); L(ra.outputs[0], e.inputs[0]); L(mu.outputs[0], e.inputs[1])
    vu = n("ShaderNodeMath"); vu.operation = "MAXIMUM"; L(lp.outputs["Is Camera Ray"], vu.inputs[0]); L(lp.outputs["Is Glossy Ray"], vu.inputs[1]); L(vu.outputs[0], x.inputs[0]); L(t.outputs[0], x.inputs[1]); L(e.outputs[0], x.inputs[2]); L(x.outputs[0], o.inputs[0]); return m


def _loin(n=10):
    """≈ 420 faces : socle, verre lumineux, montants, chapeau, coiffe, anse, nœud à deux boucles et deux pans rayés"""
    pc = Piece(); F, mat = [], []
    def fin(k): c = sum(len(f) for f in pc.F); mat.extend([k] * (c - len(mat)))
    for P in ([(0, .001), (.066, .001, .002), (.064, .046, .004), (.050, .058, .004), (.062, .062, .002), (.050, .066)], [(.050, .157), (.063, .158, .002), (.060, .168, .002), (.036, .192, .004), (.033, .216, .001), (.043, .218, .002), (.030, .228, .003), (0, .240)]): tour(pc, P, n, 1, fins=())
    # points serrés inutiles ici : profils simples
    for k in range(4): a = math.radians(45 + 90 * k); tube(pc, [(.064 * math.cos(a), .064 * math.sin(a), z) for z in (.062, .160)], .0022, 3, bouts=False)
    P = chemin_anse(11); P[0], P[-1] = (.069, 0, .178), (-.069, 0, .178); tube(pc, P, .0026, 3, bouts=False); fin(0)
    a = np.linspace(0, math.tau, n + 1); zz = np.array([.0650, .0820, .0930, .1120, .1250, .1580]); w = np.array([.0, .35, 1., 1., .35, .0]); r = .0515; V = np.stack([np.outer(np.full(6, r), np.cos(a)), np.outer(np.full(6, r), np.sin(a)), np.repeat(zz[:, None], n + 1, 1)], -1); N = V * (1, 1, 0); pc.plus(V, N, V[..., :2], 0, np.repeat(w, n + 1)); fin(1)
    A = chemin_anse(401); K = A[int(NOEUD["t"] * 400)] + np.array([0, -.005, 0])
    def tissu(C, W, la, bl): C, W = np.array(C, float), np.array(W, float); v = np.linspace(-.5, .5, 5); V = K + C[:, None] + W[:, None] * (np.asarray(la)[:, None] * v)[..., None]; V = poser_sur(V); pc.plus(V, normales(V), V[..., :2], 0, bl)
    raies = lambda m: np.tile(np.array([.10, .72, .10, .72, .10]), (m, 1)).ravel()
    for sg, Lb in ((1, .048), (-1, .038)): t = np.linspace(0, 1, 9); s1 = np.sin(np.pi * t); tissu(np.stack([sg * Lb * s1 ** .8, -.016 * np.sin(2 * np.pi * t) - .004, -.012 * s1 ** 2 - .22 * sg * Lb * s1], 1), np.stack([.1 * s1, .45 * s1, 1 - .2 * s1], 1), .012 + .027 * s1 ** .6, raies(9))
    for sg, L_, dx in ((1, .128, .002), (-1, .155, -.020)): t = np.linspace(0, 1, 6); tissu(np.stack([dx * t ** .5, -.006 - .010 * np.sin(3 * t), -.006 - L_ * t], 1), np.stack([np.cos(.5 * sg * (t - .4)), np.sin(.5 * sg * (t - .4)), 0 * t], 1), .014 + .024 * np.minimum(1, t * 3), raies(6))
    boule(pc, K + np.array([0, -.004, 0]), .0125, 6, 4, 0, 0); fin(2); me = pc.maille("fanal_loin", [_mat_loin("laiton"), _mat_loin("verre"), _mat_loin("ruban")]); me.polygons.foreach_set("material_index", np.array(mat, np.int32)); print("INFO fanal loin : %d faces" % len(mat)); return me


def grappe(nom, pts, rot=None, ech=None, rubans=None, force=None):
    """n fanaux « loin » en instances : pts (n, 3) = POINT D'ACCROCHE de l'anse (le fanal pend dessous), rot (n, 3) radians, ech (n,), rubans (n, 3) couleurs linéaires, force (n,) éclat du verre. Aucun n'éclaire le décor : ajouter une ou deux grandes lumières chaudes."""
    pts = np.asarray(pts, float); n = len(pts); rng = np.random.default_rng(n); rot = np.c_[rng.normal(0, .05, (n, 2)), rng.random(n) * math.tau] if rot is None else np.asarray(rot, float); ech = np.ones(n) if ech is None else np.asarray(ech, float); rubans = np.tile(BLEU, (n, 1)) if rubans is None else np.asarray(rubans, float); force = np.ones(n) if force is None else np.asarray(force, float)
    base = bpy.data.objects.new(nom + "_modele", _memo("loin", _loin)); src = bpy.data.collections.new(nom + "_src"); src.objects.link(base); me = bpy.data.meshes.new(nom); me.vertices.add(n); me.vertices.foreach_set("co", pts.astype(np.float32).ravel())
    for k, ty, v, f in (("rot", "FLOAT_VECTOR", rot, "vector"), ("ech", "FLOAT", ech, "value"), ("ruban", "FLOAT_COLOR", np.c_[rubans, np.ones(n)], "color"), ("force", "FLOAT", force, "value")): me.attributes.new(k, ty, "POINT").data.foreach_set(f, v.astype(np.float32).ravel())
    o = link(bpy.data.objects.new(nom, me)); g = bpy.data.node_groups.new(nom, "GeometryNodeTree")
    for d in ("INPUT", "OUTPUT"): g.interface.new_socket("Geometry", in_out=d, socket_type="NodeSocketGeometry")
    N, L = g.nodes.new, g.links.new; i, out, oi, ins, e2r, tr = N("NodeGroupInput"), N("NodeGroupOutput"), N("GeometryNodeObjectInfo"), N("GeometryNodeInstanceOnPoints"), N("FunctionNodeEulerToRotation"), N("GeometryNodeTransform"); oi.inputs["Object"].default_value = base; tr.inputs["Translation"].default_value = (0, 0, -H_ANSE)
    def att(k, ty): a = N("GeometryNodeInputNamedAttribute"); a.data_type = ty; a.inputs["Name"].default_value = k; return a.outputs["Attribute"]
    L(oi.outputs["Geometry"], tr.inputs[0]); L(tr.outputs[0], ins.inputs["Instance"]); L(i.outputs[0], ins.inputs["Points"]); L(att("rot", "FLOAT_VECTOR"), e2r.inputs[0]); L(e2r.outputs[0], ins.inputs["Rotation"]); L(att("ech", "FLOAT"), ins.inputs["Scale"]); L(ins.outputs[0], out.inputs[0]); o.modifiers.new("grappe", "NODES").node_group = g; return o
