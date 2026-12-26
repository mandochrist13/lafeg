"""Les nœuds de tissu des jetons (A09) : huit façons de nouer une bande de coton dans la fente d'un jeton de laiton, lâchées sous leur poids (simulation de tissu de Blender), le long de la plaque.
À lancer une fois : blender -b --factory-startup --disable-autoexec --python plans/bf_a09_noeuds.py -- [numéros] → lib/bf/a09_noeuds/n0.npz … (grilles de points en mètres ; origine = le cœur du nœud, au-dessus du bord haut du jeton ; x à droite, y vers le fond, z en haut).
Méthode reprise de bf_fanal_noeud.py (même coton, même façon de nouer que le fanal)."""
import sys, os, time
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")]
from b3d import *
import numpy as np
S, FR0, FR1 = 10., 14, 46; ex, ey, ez = np.array([1., 0, 0]), np.array([0, -1., 0]), np.array([0, 0, 1.])                      # ey : vers la caméra
JL, JH, JE, JZ = .072, .044, .0020, -.0085                                          # jeton : largeur, hauteur, épaisseur, hauteur de son bord haut par rapport au nœud
SOL = -.093                                                                          # le fond du casier (tablette), au plus bas
# coton amidonné : les boucles se tiennent, les pans tombent.
# Pans derrière la plaque et boucles un peu relevées : un pan large devant, des boucles tombantes, et l'on voit une petite chemise ou une cravate dans le casier (seules 3 et 7 gardent un pan étroit devant).
# numéro : (largeur du ruban, boucles [(côté, longueur de tissu, profondeur, pente, torsion, phase)], pans [(longueur, angle en degrés, devant +1 / derrière -1, départ x, torsion, phase)], (raideur, part de la pesanteur, masse par point))
FACONS = {
    0: (.0250, [(1, .094, .0100, .10, .30, .4), (-1, .084, .0095, .04, -.35, 2.0)], [(.084, -19., -1, -.0060, .30, .9), (.074, 22., -1, .0060, -.35, 3.1)], (150, .60, .006)),
    1: (.0230, [(1, .094, .0105, .20, .25, 1.4), (-1, .082, .0100, .28, -.30, .3)], [(.080, -4., -1, -.0050, .30, .2), (.068, 24., -1, .0055, -.30, 2.1)], (160, .55, .006)),
    2: (.0250, [(1, .092, .0110, .30, .30, .1), (-1, .092, .0110, .26, -.25, 1.2)], [(.076, -30., -1, -.0050, .25, 2.6), (.084, 8., -1, .0045, -.35, .7)], (180, .50, .005)),
    3: (.0220, [(1, .104, .0110, -.05, .35, 2.4)], [(.088, -8., -1, -.0045, .20, 1.1), (.056, -30., 1, .0045, -.30, .4)], (90, .8, .008)),
    4: (.0230, [(1, .088, .0105, .20, .30, .1), (-1, .098, .0110, .10, -.25, 1.2)], [(.092, 14., -1, -.0045, .25, 2.6), (.078, -18., -1, .0045, -.35, .7)], (140, .60, .006)),
    5: (.0240, [(1, .084, .0105, .32, .25, .8), (-1, .100, .0110, .16, -.30, 2.9)], [(.088, 6., -1, -.0050, .30, 1.6), (.066, 30., -1, .0060, -.30, .2)], (180, .50, .005)),
    6: (.0260, [(1, .102, .0110, .10, .25, .8), (-1, .080, .0100, .24, -.30, 2.9)], [(.070, -10., -1, -.0055, .30, 1.6), (.086, 24., -1, .0060, -.30, .2)], (150, .60, .006)),
    7: (.0170, [(1, .088, .0095, .20, .30, 1.9), (-1, .096, .0100, .12, -.30, .6)], [(.094, -9., 1, -.0040, .20, .3), (.104, 12., -1, .0040, -.20, 1.3)], (70, .8, .008)),
}
def froisse(u, v, a, gr):
    """froissures permanentes du coton : crêtes en biais, à trois échelles"""
    h = 0 * u
    for e, am, n in ((.030, .62, 5), (.017, .30, 6)):
        for _ in range(n): t = gr.uniform(0, math.pi); q = (u * math.cos(t) + v * math.sin(t)) / e * math.tau * gr.uniform(.6, 1.3) + gr.uniform(0, 6.3); w = np.sin((u * math.sin(t) - v * math.cos(t)) / e * 1.7 + gr.uniform(0, 6.3)); h = h + am / n ** .5 * (1 - 2 * np.abs(np.sin(q / 2))) * (.5 + .5 * w)
    return h * a
def obstacle(o): bpy.context.view_layer.objects.active = o; o.modifiers.new("obstacle", "COLLISION"); o.collision.thickness_outer = .008; o.collision.cloth_friction = 6; o.collision.damping = .6
def simule(num):
    LR, boucles, pans, (RAIDE, PESE, MASSE) = FACONS[num]; s = reset(); s.gravity = (0, 0, -9.81 * S * PESE); s.frame_start, s.frame_end = 1, FR1; g = np.random.default_rng(100 + num); NV = 15; PAS = max(LR / (NV - 1), .0015)
    def tissu(nom, C, W, fixe, cible, am=.0007):
        C, W = np.asarray(C, float), np.asarray(W, float); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); W = W - T * (W * T).sum(1, keepdims=True); W /= np.linalg.norm(W, axis=1, keepdims=True); N = np.cross(W, T); n = len(C); v = np.linspace(-.5, .5, NV); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]
        V = C[:, None] + W[:, None] * (LR * v)[None, :, None] + N[:, None] * froisse(d[:, None], (LR * v)[None], am, g)[..., None]; P = V * S; i, j = np.meshgrid(np.arange(n - 1), np.arange(NV - 1), indexing="ij"); a = (i * NV + j).ravel(); F = np.stack([a, a + 1, a + NV + 1, a + NV], 1); me = bpy.data.meshes.new(nom); me.from_pydata(P.reshape(-1, 3).tolist(), [], F.tolist()); o = link(bpy.data.objects.new(nom, me)); o.shape_key_add(name="base"); k = o.shape_key_add(name="fronce"); Q = P.copy()
        for i in fixe: Q[i] = np.array([cible(i, x) for x in v]) * S
        k.data.foreach_set("co", Q.astype(np.float32).ravel()); k.value = 0; k.keyframe_insert("value", frame=1); k.value = 1; k.keyframe_insert("value", frame=FR0); vg = o.vertex_groups.new(name="tenu"); vg.add([i * NV + j for i in fixe for j in range(NV)], 1., "REPLACE")
        c = o.modifiers.new("tissu", "CLOTH"); q = c.settings; q.quality = 7; q.mass = MASSE; q.tension_stiffness = q.compression_stiffness = 60; q.shear_stiffness = 18; q.bending_stiffness = RAIDE; q.tension_damping = q.compression_damping = 12; q.shear_damping = 8; q.bending_damping = .8; q.air_damping = 3.; q.vertex_group_mass = "tenu"; q.pin_stiffness = 1.
        e = c.collision_settings; e.use_collision = True; e.distance_min = .010; e.collision_quality = 2; e.use_self_collision = True; e.self_distance_min = .006; c.point_cache.frame_start, c.point_cache.frame_end = 1, FR1; return o, (n, NV)
    obstacle(box("jeton", (JL * S, JE * S * 2, JH * S), (0, 0, (JZ - JH / 2) * S))); obstacle(box("sol", (.3 * S, .2 * S, .004 * S), (0, 0, (SOL - .002) * S))); obstacle(box("fond", (.3 * S, .004 * S, .3 * S), (0, .048 * S, 0)))
    GR = {}; pli = lambda v, a, n, p: a * math.sin(math.tau * n * v + p); av = lambda i, sg: ey * sg
    for k_, (sg, L, D, pente, tor, ph) in enumerate(boucles):
        nom = "b%d" % k_; n = int(L / PAS) + 1; t = np.linspace(0, 1, 400); x = sg * np.sin(math.pi * t) ** .75; lb = .03
        for _ in range(12): Q = np.outer(lb * x, ex) + np.outer(D * np.sin(math.tau * t) + .006, ey) + np.outer(pente * lb * np.abs(x), ez); l = np.linalg.norm(np.diff(Q, axis=0), axis=1).sum(); lb *= L / l
        d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; u = np.linspace(0, d[-1], n); C = np.stack([np.interp(u, d, Q[:, k]) for k in range(3)], 1); s1 = np.sin(math.pi * np.linspace(0, 1, n)); W = ez[None] + np.outer(tor * s1, ey) + np.outer(-pente * sg * .8 * s1, ex)
        cib = lambda i, v, n=n, sg=sg, ph=ph: ex * sg * (.0014 + .0015 * min(i, n - 1 - i)) + ey * (.0055 + (.0036 if i < n / 2 else -.0030) + pli(v, .0020, 2.5, ph + (0 if i < n / 2 else 1.7))) + ez * (v * LR * .27 + pli(v, .0010, 3.5, ph)); GR[nom] = tissu(nom, C, W, [0, 1, 2, n - 3, n - 2, n - 1], cib)
    for k_, (L, ang, cote, x0, tor, ph) in enumerate(pans):
        nom = "p%d" % k_; n = int(L / PAS) + 1; u = np.linspace(0, L, n); a_ = math.radians(ang); y0 = .0060 if cote > 0 else -.0062; C = np.outer(x0 + u * math.sin(a_), ex) + np.outer(y0 + cote * .0022 * np.sin(u / .017 + ph), ey) + np.outer(-.003 - u * math.cos(a_), ez); q = tor * np.linspace(1, -.4, n); W = np.outer(np.cos(q), ex) + np.outer(np.sin(q), ey)
        cib = lambda i, v, x0=x0, ph=ph, a_=a_, cote=cote: ex * (x0 + v * LR * .30 + .0008 * i * math.sin(a_)) + ey * cote * (.0042 + pli(v, .0020, 2.3, ph) + .0005 * i) + ez * (.0010 - .0013 * i); GR[nom] = tissu(nom, C, W, [0, 1, 2, 3], cib)
    t0 = time.time()
    for f in range(1, FR1 + 1): s.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get(); OUT = {}
    for nom, (o, (n, m)) in GR.items(): e = o.evaluated_get(dg); me = e.to_mesh(); v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", v); OUT[nom] = v.reshape(n, m, 3) / S; w = OUT[nom]; e.to_mesh_clear(); print("INFO n%d %s" % (num, nom), w.shape, "x %.3f..%.3f y %.3f..%.3f z %.3f..%.3f" % (w[..., 0].min(), w[..., 0].max(), w[..., 1].min(), w[..., 1].max(), w[..., 2].min(), w[..., 2].max()), flush=True)
    d = os.environ.get("SORTIE", LIB + "/bf/a09_noeuds"); os.makedirs(d, exist_ok=True); np.savez_compressed(d + "/n%d.npz" % num, LR=LR, **OUT); print("INFO façon %d : %.0f s" % (num, time.time() - t0), flush=True)
if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    for k in ([int(x) for x in a[0].split(",")] if a else sorted(FACONS)): simule(k)
    print("INFO TERMINE", flush=True)
