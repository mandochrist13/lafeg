"""Le nœud de pagne du fanal : une bande de coton déchirée, nouée à la main sur l'anse. Deux petites boucles inégales et deux pans, froncés dans le nœud puis lâchés sous leur poids (simulation de tissu de Blender, posée contre le fanal).
À lancer une fois : blender -b --factory-startup --disable-autoexec --python plans/bf_fanal_noeud.py → lib/bf/noeud.npz (grilles de points, en mètres, repère du fanal). bf_fanal.ruban() s'en sert."""
import sys, os
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")]
from b3d import *
import numpy as np, bf_fanal as B
s = reset(); S = 10.; LR = B.LR; NV = 23; PAS = LR / (NV - 1); FR0, FR1 = 12, 52; g = np.random.default_rng(int(os.environ.get("GRAINE", "8")))
A = B.chemin_anse(401); K = A[int(B.NOEUD["t"] * 400)]; s.gravity = (0, 0, -9.81 * S); s.frame_start, s.frame_end = 1, FR1


def froisse(u, v, a, gr):
    """froissures permanentes du coton : crêtes en biais, à trois échelles (u, v en mètres)"""
    h = 0 * u
    for e, am, n in ((.026, .55, 5), (.013, .32, 7), (.0075, .14, 8)):
        for _ in range(n): t = gr.uniform(0, math.pi); q = (u * math.cos(t) + v * math.sin(t)) / e * math.tau * gr.uniform(.6, 1.3) + gr.uniform(0, 6.3); w = np.sin((u * math.sin(t) - v * math.cos(t)) / e * 1.7 + gr.uniform(0, 6.3)); h = h + am / n ** .5 * (1 - 2 * np.abs(np.sin(q / 2))) * (.5 + .5 * w)
    return h * a


def tissu(nom, C, W, fixe, cible, am=.0009, poids=1., raide=12., contre=None):
    """C (n, 3) ligne médiane, W (n, 3) sens de la largeur (m, repère du nœud) ; fixe : rangs tenus dans le nœud ; cible(i, v) → position froncée"""
    C, W = np.asarray(C, float), np.asarray(W, float); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); W = W - T * (W * T).sum(1, keepdims=True); W /= np.linalg.norm(W, axis=1, keepdims=True); N = np.cross(W, T); n = len(C); v = np.linspace(-.5, .5, NV); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; V = C[:, None] + W[:, None] * (LR * v)[None, :, None] + N[:, None] * froisse(d[:, None], (LR * v)[None], am, g)[..., None]
    P = (V + K) * S; F = B.grille(n, NV); me = bpy.data.meshes.new(nom); me.from_pydata(P.reshape(-1, 3).tolist(), [], F.tolist()); o = link(bpy.data.objects.new(nom, me)); o.shape_key_add(name="base"); k = o.shape_key_add(name="fronce"); Q = P.copy()
    for i in fixe: Q[i] = (np.array([cible(i, x) for x in v]) + K) * S
    k.data.foreach_set("co", Q.astype(np.float32).ravel()); k.value = 0; k.keyframe_insert("value", frame=1); k.value = 1; k.keyframe_insert("value", frame=FR0); vg = o.vertex_groups.new(name="tenu"); vg.add([i * NV + j for i in fixe for j in range(NV)], 1., "REPLACE")
    c = o.modifiers.new("tissu", "CLOTH"); q = c.settings; q.quality = 7; q.mass = float(os.environ.get("MASSE", ".06")); q.tension_stiffness = q.compression_stiffness = 60; q.shear_stiffness = 18; q.bending_stiffness = raide; q.effector_weights.gravity = poids; q.tension_damping = q.compression_damping = 12; q.shear_damping = 8; q.bending_damping = 2.; q.air_damping = 3.; q.vertex_group_mass = "tenu"; q.pin_stiffness = 1.; e = c.collision_settings; e.use_collision = True; e.collection = contre; e.distance_min = .012; e.collision_quality = 2; e.use_self_collision = True; e.self_distance_min = .008; c.point_cache.frame_start, c.point_cache.frame_end = 1, FR1; return o, (n, NV)


def obstacle(o): bpy.context.view_layer.objects.active = o; o.modifiers.new("obstacle", "COLLISION"); o.collision.thickness_outer = .010; o.collision.cloth_friction = 8; o.collision.damping = .6
# obstacles : le fanal (profil réel), l'anse
B.rayon_fanal(0.); Z, R = B.rayon_fanal.brut; k_ = (Z < .2415) & (Z > .10); Z, R = Z[k_][::4], np.maximum.reduceat(R[k_], np.arange(0, k_.sum(), 4)); n = 40; a = np.arange(n) / n * math.tau; V = np.stack([R[:, None] * np.cos(a), R[:, None] * np.sin(a), np.repeat(Z[:, None], n, 1)], -1) * S; fan = mesh("fanal", V.reshape(-1, 3).tolist(), [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(Z) - 1) for j in range(n)]); obstacle(fan)
pc = B.Piece(); B.tube(pc, B.chemin_anse(80) * S, .0026 * S, 10); an = link(bpy.data.objects.new("anse", pc.maille("anse", material("x")))); obstacle(an)
SEUL = bpy.data.collections.new("seul"); s.collection.children.link(SEUL); SEUL.objects.link(fan)
ex, ey, ez = np.array([1., 0, 0]), np.array([0, -1., 0]), np.array([0, 0, 1.]); GR = {}
pli = lambda v, a, n, p: a * math.sin(math.tau * n * v + p)
# boucles : (côté, longueur de tissu, profondeur, pente, torsion)
for nom, sg, L, D, pente, tor, ph in (("b1", 1, .136, .0160, -.10, .42, .4), ("b2", -1, .108, .0145, -.30, -.40, 2.0)):
    n = int(L / PAS) + 1; t = np.linspace(0, 1, 400); x = sg * np.sin(math.pi * t) ** .75; C = np.stack([x, 0 * t, 0 * t], 1); lb = .03
    for _ in range(12):                                                              # longueur exacte
        Q = np.outer(lb * x, ex) + np.outer(D * np.sin(math.tau * t) + .010, ey) + np.outer(pente * lb * np.abs(x), ez); l = np.linalg.norm(np.diff(Q, axis=0), axis=1).sum(); lb *= L / l
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; u = np.linspace(0, d[-1], n); C = np.stack([np.interp(u, d, Q[:, k]) for k in range(3)], 1); s1 = np.sin(math.pi * np.linspace(0, 1, n)); W = ez[None] + np.outer(tor * s1, ey) + np.outer(-pente * sg * .8 * s1, ex); fx = [0, 1, 2, n - 3, n - 2, n - 1]
    cib = lambda i, v, n=n, sg=sg, ph=ph: ex * sg * (.0015 + .0016 * min(i, n - 1 - i)) + ey * (.0080 + (.0042 if i < n / 2 else -.0036) + pli(v, .0020, 1.8, ph + (0 if i < n / 2 else 1.7))) + ez * (v * LR * .42 + pli(v, .0010, 3.5, ph))
    GR[nom] = tissu(nom, C, W, fx, cib, poids=float(os.environ.get("PB", ".12")), raide=14.)      # coton apprêté : les boucles se tiennent un peu
# pans
for nom, L, ang, x0, tor, ph, av, pd in (("p1", .162, -25., -.0070, .26, .9, .04, .45), ("p2", .134, 5., .0085, -.30, 3.1, .20, .80)):
    n = int(L / PAS) + 1; u = np.linspace(0, L, n); a_ = math.radians(ang); C = np.outer(x0 + u * math.sin(a_), ex) + np.outer(.0150 + av * u + .0030 * np.sin(u / .021 + ph), ey) + np.outer(-.004 - u * math.cos(a_), ez); q = tor * np.linspace(1, -.4, n); W = np.outer(np.cos(q), ex) + np.outer(np.sin(q), ey)
    cib = lambda i, v, x0=x0, ph=ph, a_=a_: ex * (x0 + v * LR * .40 * math.cos(a_) + .0015 * i * math.sin(a_)) + ey * (.0095 + pli(v, .0024, 1.6, ph) + .0006 * i) + ez * (.0015 - .0015 * i * math.cos(a_) + v * LR * .40 * math.sin(a_))
    GR[nom] = tissu(nom, C, W, [0, 1, 2, 3], cib, am=.0006, poids=pd * float(os.environ.get("PP", "1")), raide=float(os.environ.get("RP", "9")), contre=SEUL)
import time; t0 = time.time()
for f in range(1, FR1 + 1):
    s.frame_set(f)
    if f % 10 == 0: print("INFO image %d, %.0f s" % (f, time.time() - t0), flush=True)
dg = bpy.context.evaluated_depsgraph_get(); OUT = {}
for nom, (o, (n, m)) in GR.items(): e = o.evaluated_get(dg); me = e.to_mesh(); v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", v); v = v.reshape(n, m, 3) / S; OUT[nom] = v; print("INFO", nom, v.shape, "x %.3f..%.3f y %.3f..%.3f z %.3f..%.3f" % (v[..., 0].min(), v[..., 0].max(), v[..., 1].min(), v[..., 1].max(), v[..., 2].min(), v[..., 2].max())); e.to_mesh_clear()
np.savez_compressed(B.LIB + "/bf/noeud%s.npz" % os.environ.get("SUFF", ""), K=K, **OUT); print("INFO NOEUD TERMINE")
