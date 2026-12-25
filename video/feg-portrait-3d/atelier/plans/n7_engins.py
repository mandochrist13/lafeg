"""n7_engins.py : le chantier autour de la foule (engins sans marque, conteneurs, buses, fers, tas), modélisé pour être vu de 60 à 90 m de haut.
Chaque objet : un seul maillage, avant vers +X, posé à z = 0, échelle réelle."""
import bpy, math, numpy as np
from b3d import *
from n7_foule import Nd, TERRE


class Bati:
    """assemble des pièces simples (boîtes chanfreinées, cylindres, profils extrudés) en un maillage"""
    def __init__(s, mats): s.V, s.F, s.M, s.n, s.mats, s.T = [], [], [], 0, list(mats), np.eye(4)
    def ajoute(s, V, F, m, lisse=False):
        V = np.asarray(V, float) @ s.T[:3, :3].T + s.T[:3, 3]; s.V.append(V); mi = s.mats.index(m)
        for f in F: s.F.append(tuple(int(i) + s.n for i in f)); s.M.append((mi, lisse))
        s.n += len(V)
    def repere(s, pos=(0, 0, 0), rz=0., ry=0., rx=0.): s.T = np.array(Matrix.Translation(pos) @ Matrix.Rotation(rz, 4, "Z") @ Matrix.Rotation(ry, 4, "Y") @ Matrix.Rotation(rx, 4, "X"))
    def boite(s, a, b, m, c=.02, rz=0., ry=0.):
        """de l'angle a à l'angle b, arêtes chanfreinées de c"""
        a, b = np.minimum(a, b).astype(float), np.maximum(a, b).astype(float); ce, h = (a + b) / 2, (b - a) / 2; c = min(c, .45 * h.min()); V, F = [], []
        for ax in range(3):
            for sg in (-1, 1):
                u, v = (ax + 1) % 3, (ax + 2) % 3
                for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1)): p = np.zeros(3); p[ax] = sg * h[ax]; p[u] = su * (h[u] - c); p[v] = sv * (h[v] - c); V.append(p)
        V = np.array(V); ix = lambda ax, sg, su, sv: (ax * 2 + (sg > 0)) * 4 + {(-1, -1): 0, (1, -1): 1, (1, 1): 2, (-1, 1): 3}[(su, sv)]
        for ax in range(3):
            for sg in (-1, 1): q = [ix(ax, sg, *k) for k in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; F.append(q if sg > 0 else q[::-1])
        for ax in range(3):                                                         # chanfreins des douze arêtes
            u, v = (ax + 1) % 3, (ax + 2) % 3
            for su in (-1, 1):
                for sv in (-1, 1):
                    q = [ix(u, su, sv, -1), ix(u, su, sv, 1), ix(v, sv, 1, su), ix(v, sv, -1, su)]; F.append(q if su * sv > 0 else q[::-1])
        for sx in (-1, 1):
            for sy in (-1, 1):
                for sz in (-1, 1): q = [ix(0, sx, sy, sz), ix(1, sy, sz, sx), ix(2, sz, sx, sy)]; F.append(q if sx * sy * sz > 0 else q[::-1])
        if rz or ry: V = V @ np.array(Matrix.Rotation(rz, 3, "Z") @ Matrix.Rotation(ry, 3, "Y")).T
        s.ajoute(V + ce, F, m)
    def cyl(s, a, b, r, m, n=20, r2=None, c=.015, creux=None):
        """cylindre de a vers b ; creux : rayon intérieur (tube ouvert)"""
        a, b = np.array(a, float), np.array(b, float); t = b - a; L = np.linalg.norm(t); t /= L; u = np.cross(t, [.3, .9, .2]); u /= np.linalg.norm(u); w = np.cross(t, u); r2 = r if r2 is None else r2; q = np.arange(n) / n * math.tau; ci = np.cos(q)[:, None] * u + np.sin(q)[:, None] * w
        P = [(0, r - c), (c, r), (L - c, r2), (L, r2 - c)]
        if creux: P = [(0, creux), (0, r - c), (c, r), (L - c, r2), (L, r2 - c), (L, creux), (L * .5, creux), (0, creux)]
        V = np.concatenate([a + t * x + ci * y for x, y in P]); F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(P) - 1) for j in range(n)]
        if not creux: F += [tuple(range(n))[::-1], tuple((len(P) - 1) * n + j for j in range(n))]
        s.ajoute(V, F, m, True)
    def profil(s, P, y0, y1, m):
        """polygone P [(x, z)] extrudé de y0 à y1"""
        n = len(P); V = [(x, y0, z) for x, z in P] + [(x, y1, z) for x, z in P]; F = [tuple(range(n)), tuple(range(n, 2 * n))[::-1]] + [(j, (j + 1) % n, n + (j + 1) % n, n + j) for j in range(n)]; s.ajoute(V, [f[::-1] for f in F], m)
    def roue(s, x, y, z, r, l, pneu, jante):
        sg = 1 if y > 0 else -1; s.cyl((x, y - l / 2, z), (x, y + l / 2, z), r, pneu, 26, c=.07); s.cyl((x, y + sg * (l / 2 - .02), z), (x, y + sg * (l / 2 + .015), z), r * .55, jante, 16, c=.03); s.cyl((x, y + sg * (l / 2), z), (x, y + sg * (l / 2 + .07), z), r * .20, jante, 10, c=.02)
        for q in range(22): a = q / 22 * math.tau; s.T, T0 = s.T @ np.array(Matrix.Translation((x, y, z)) @ Matrix.Rotation(a, 4, "Y")), s.T; s.boite((-.035, -l / 2 + .02, r - .02), (.035, l / 2 - .02, r + .022), pneu, .01); s.T = T0
    def objet(s, nom):
        me = bpy.data.meshes.new(nom); me.from_pydata(np.concatenate(s.V).tolist(), [], s.F)
        for m in s.mats: me.materials.append(m)
        me.polygons.foreach_set("material_index", [m for m, _ in s.M]); me.polygons.foreach_set("use_smooth", [l for _, l in s.M]); me.validate(); me.update()
        o = bpy.data.objects.new(nom, me); me.set_sharp_from_angle(angle=math.radians(38)) if hasattr(me, "set_sharp_from_angle") else None; return o


def peinture(nom, c, rough=.42, dessus=.55, rouille=.0, metal=0., relief=.0):
    """tôle peinte de chantier : poussière rouge sur les dessus, éclats, coulures"""
    m = material(nom, c, rough, metal, Coat_Weight=.12, Coat_Roughness=.25); n = Nd(m); P = n.obj(); r = n.math("MULTIPLY", n.alea(), 30.); a, b = n.bruit(P, 1.3, 5., .6, r), n.bruit(P, 9., 5., .65, r); up = n.xyz(n.N.new("ShaderNodeNewGeometry").outputs["Normal"])[2]; z = n.xyz(P)[2]
    k = n.mix(1., c, n.mix(a, (.74, .74, .74), (1.12, 1.10, 1.06)), "MULTIPLY"); k = n.mix(n.rampe(b, .67, .74, 0., .7), k, (.075, .040, .022))
    if rouille: k = n.mix(n.rampe(n.math("ADD", a, n.math("MULTIPLY", b, .35)), .80 - .35 * rouille, .92 - .30 * rouille), k, n.mix(b, (.10, .034, .012), (.24, .095, .035)))
    p = n.math("MULTIPLY", n.rampe(up, .2, .9), n.rampe(n.math("ADD", a, n.math("MULTIPLY", b, .3)), .42, .86, .12 * dessus, dessus)); bas = n.math("MULTIPLY", n.rampe(n.math("ADD", z, n.math("MULTIPLY", b, .5)), 1.35, .45), .55); k = n.mix(n.math("MAXIMUM", p, bas), k, TERRE); n.L.new(k, n.p.inputs["Base Color"])
    n.L.new(n.math("ADD", rough, n.math("MULTIPLY", n.math("MAXIMUM", p, bas), .45), clamp=True), n.p.inputs["Roughness"]); return m


def matieres_site():
    M = dict(jaune=peinture("jaune_engin", (.80, .40, .012)), jaune2=peinture("jaune_engin2", (.70, .33, .015), .5, .7), gris=peinture("gris_engin", (.10, .10, .10), .55), noir=peinture("noir_engin", (.020, .019, .018), .6, .5), blanc=peinture("blanc", (.66, .66, .63), .35, .42), acier=peinture("acier", (.34, .33, .32), .38, .35, metal=.8), chrome=material("chrome", (.7, .7, .7), .15, 1.),
             verre=material("vitre_engin", (.012, .016, .020), .06, Specular_IOR_Level=.9), orange=material("gyrophare", (.9, .22, .01), .3), pneu=peinture("pneu", (.022, .020, .019), .85, .75), jante=peinture("jante", (.62, .33, .02), .5, .6), jante2=peinture("jante2", (.45, .45, .43), .5, .6),
             c_bleu=peinture("cont_bleu", (.035, .090, .190), .5, .5, .35), c_rouille=peinture("cont_rouille", (.20, .055, .026), .6, .4, .6), c_gris=peinture("cont_gris", (.33, .34, .33), .5, .45, .3), c_vert=peinture("cont_vert", (.035, .110, .075), .5, .5, .4), beton=peinture("beton", (.37, .355, .33), .88, .30), rouille=peinture("fers", (.30, .125, .060), .75, .25, .5), bois=peinture("bois", (.30, .19, .10), .85, .3), bache=peinture("bache", (.055, .150, .34), .5, .35), plast=peinture("cuve", (.030, .032, .036), .45, .55))
    t = pbr("terre_tas", "red_laterite_soil_stones", 2.4, coords="Object", normal=1.3, blend=.3, tint=(1.05, .95, .90)); M["terre"] = t; g = pbr("gravier", "red_laterite_soil_stones", 1.1, coords="Object", normal=1.6, blend=.3); n = Nd(g); src = n.p.inputs["Base Color"].links[0].from_socket; hs = n.N.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = .34; hs.inputs["Value"].default_value = 1.05; n.L.new(src, hs.inputs["Color"]); n.L.new(hs.outputs[0], n.p.inputs["Base Color"]); M["gravier"] = g
    for k, creux in (("terre", (.60, .55, .52)), ("gravier", (.62, .62, .64))):                        # les tas : crête plus claire et sèche, flancs et pied plus sombres (repère de l'objet : z = hauteur)
        m = M[k].copy(); m.name = k + "_tas"; n = Nd.__new__(Nd); n.m, n.nt, n.N, n.L = m, m.node_tree, m.node_tree.nodes, m.node_tree.links; n.p = next(q for q in n.N if q.type == "BSDF_PRINCIPLED"); P = n.obj(); z = n.xyz(P)[2]; nz = n.xyz(n.N.new("ShaderNodeNewGeometry").outputs["True Normal"])[2]; src = n.p.inputs["Base Color"].links[0].from_socket
        h = n.rampe(n.math("ADD", z, n.math("MULTIPLY", n.math("SUBTRACT", n.bruit(P, 1.1, 4., .6), .5), .9)), .05, 1.75); pente = n.rampe(nz, .70, .97); q = n.math("MULTIPLY", h, n.rampe(pente, 0., 1., .62, 1., doux=False)); n.L.new(n.mix(1., src, n.mix(q, creux, (1.30, 1.24, 1.18)), "MULTIPLY"), n.p.inputs["Base Color"]); M[k + "_tas"] = m
    return M


def bosse_terre(B, x0, x1, y0, y1, z0, h, m, rng, n=14, p=1.0):
    """tas dans une benne : dôme irrégulier"""
    X, Y = np.meshgrid(np.linspace(-1, 1, n), np.linspace(-1, 1, n)); ph = rng.random(6) * 6.28; Z = h * np.clip(1 - np.abs(X) ** 2.4, 0, 1) ** p * np.clip(1 - np.abs(Y) ** 2.4, 0, 1) ** p * (1 + .18 * np.sin(4 * X + ph[0]) * np.cos(3 * Y + ph[1])) + .05 * np.sin(9 * X + ph[2]) * np.sin(8 * Y + ph[3]) + rng.normal(0, .03, X.shape)
    V = np.stack([(X + 1) / 2 * (x1 - x0) + x0, (Y + 1) / 2 * (y1 - y0) + y0, z0 + Z], -1).reshape(-1, 3); i = (np.arange(n - 1)[:, None] * n + np.arange(n - 1)[None]).ravel(); B.ajoute(V, np.stack([i, i + 1, i + 1 + n, i + n], 1), m, True)


def camion(M, rng, charge=True, cabine="jaune", nom="camion"):
    j, no, g = M[cabine], M["noir"], M["gris"]; b = M["jaune"]; B = Bati([b, M["blanc"], M["jaune2"], no, g, M["verre"], M["pneu"], M["jante2"], M["orange"], M["acier"], M["terre"], M["chrome"]])
    for y in (-.42, .42): B.boite((-4.1, y - .06, .82), (4.0, y + .06, 1.10), no)
    B.boite((2.55, -1.23, .95), (4.25, 1.23, 2.95), j, .16); B.boite((4.18, -1.08, 1.85), (4.275, 1.08, 2.70), M["verre"], .05); B.boite((4.15, -1.20, 1.05), (4.34, 1.20, 1.50), no, .05); B.boite((4.05, -1.27, .45), (4.50, 1.27, .92), g, .08)
    for s in (-1, 1):
        B.boite((4.44, s * .95 - .18, .60), (4.52, s * .95 + .18, .80), M["chrome"], .03); B.boite((2.95, s * 1.215, 1.90), (3.95, s * 1.245, 2.60), M["verre"], .03); B.boite((4.05, s * 1.30, 1.75), (4.18, s * 1.56, 2.35), no, .04); B.boite((3.9, s * 1.2, 2.30), (3.96, s * 1.45, 2.36), no, .01); B.cyl((2.2, s * 1.0, .85), (.7, s * 1.0, .85), .30, M["acier"], 18); B.boite((2.6, s * 1.27, .52), (3.2, s * 1.05, .62), no); B.roue(3.35, s * 1.05, .52, .52, .32, M["pneu"], M["jante2"]); B.boite((2.75, s * 1.27, 1.02), (3.95, s * .85, 1.12), no, .04)
        for x in (-1.35, -2.72): B.roue(x, s * .95, .52, .52, .58, M["pneu"], M["jante2"])
        B.boite((-3.5, s * 1.24, 1.12), (-.6, s * .66, 1.16), no)
    B.boite((3.0, -.35, 2.95), (3.6, .35, 3.01), no, .02); B.cyl((2.75, .85, 2.95), (2.75, .85, 3.12), .08, M["orange"], 12); B.boite((3.98, -1.15, 2.93), (4.40, 1.15, 2.98), no, .02); B.cyl((2.42, -1.0, 1.1), (2.42, -1.0, 3.25), .075, M["acier"], 12); B.boite((2.30, .5, 1.1), (2.55, 1.1, 2.5), no, .05)
    x0, x1, w, z0, z1 = -4.25, 2.15, 1.26, 1.28, 2.62                                 # benne : fond, ridelles, nervures, casquette au-dessus de la cabine
    B.boite((x0, -w, z0), (x1, w, z0 + .08), b); [B.boite((x0, s * w, z0), (x1, s * (w - .07), z1), b, .015) for s in (-1, 1)]; B.boite((x1 - .08, -w, z0), (x1, w, z1 + .30), b); B.boite((x0, -w, z0), (x0 + .08, w, z1 - .12), b); [B.boite((x0 - .02, s * (w + .05), z1 - .02), (x1, s * (w - .10), z1 + .09), M["jaune2"], .02) for s in (-1, 1)]
    for x in np.arange(x0 + .25, x1, .78): [B.boite((x - .05, s * (w + .075), z0 - .05), (x + .05, s * w, z1), b, .012) for s in (-1, 1)]
    B.profil([(x1 - .05, z1 + .18), (x1 - .05, z1 + .30), (x1 + 1.05, z1 + .52), (x1 + 1.05, z1 + .44)], -1.12, 1.12, b); B.cyl((1.9, 0, 1.2), (1.9, 0, 2.7), .11, M["acier"], 12)
    if charge: bosse_terre(B, x0 + .08, x1 - .08, -w + .07, w - .07, z1 - .42, .85, M["terre"], rng)
    else: bosse_terre(B, x0 + .08, x1 - .08, -w + .07, w - .07, z0 + .07, .10, M["terre"], rng)
    return B.objet(nom)


def chenilles(B, M, L=4.35, w=.60, h=.96, y=1.18):
    r = h / 2 - .05
    for s in (-1, 1):
        P = [((L / 2 - r) * (1 if k < 13 else -1) + r * math.sin(a), h / 2 + r * math.cos(a)) for k in range(26) for a in [(k if k < 13 else k - 1) / 24 * math.tau * 12 / 12.5]]; B.profil([(x * .985, (z - h / 2) * .92 + h / 2) for x, z in P], s * y - w * .38, s * y + w * .38, M["noir"]); per = [(x, z) for x, z in P]; per.append(per[0]); D = np.array(per); cum = np.r_[0, np.cumsum(np.hypot(*np.diff(D, axis=0).T))]; n = int(cum[-1] / .19)
        for q in range(n): t = cum[-1] * q / n; x, z = np.interp(t, cum, D[:, 0]), np.interp(t, cum, D[:, 1]); x2, z2 = np.interp((t + .05) % cum[-1], cum, D[:, 0]), np.interp((t + .05) % cum[-1], cum, D[:, 1]); a = math.atan2(z2 - z, x2 - x); T0 = B.T; B.T = T0 @ np.array(Matrix.Translation((x, s * y, z)) @ Matrix.Rotation(-a, 4, "Y")); B.boite((-.080, -w / 2, -.025), (.080, w / 2, .025), M["acier"], .01); B.boite((-.015, -w / 2, -.06), (.015, w / 2, .02), M["acier"], .005); B.T = T0
        B.boite((-1.5, s * (y - .1) - .12, .34), (1.5, s * (y - .1) + .12, .72), M["gris"], .04)


def pelle(M, rng, cap=.6, nom="pelle"):
    j, no, g = M["jaune"], M["noir"], M["gris"]; B = Bati([j, M["jaune2"], no, g, M["verre"], M["acier"], M["chrome"], M["orange"], M["terre"]]); chenilles(B, M); B.boite((-.9, -.9, .55), (.9, .9, 1.02), g, .08); B.cyl((0, 0, 1.0), (0, 0, 1.18), .62, no, 28); T = np.array(Matrix.Rotation(cap, 4, "Z")); B.T = T
    B.boite((-2.55, -1.32, 1.15), (1.55, 1.32, 1.34), g, .05); B.boite((-2.35, -1.30, 1.34), (-.25, 1.30, 2.28), j, .13); P = [(-2.90 + .30 * (1 - math.cos(a)), 1.28 * math.sin(a)) for a in np.linspace(-1.45, 1.45, 11)]; V = [(x, y, z) for z in (1.10, 2.20) for x, y in P + [(-2.25, 1.28), (-2.25, -1.28)]]; n = len(P) + 2; B.ajoute(V, [tuple(range(n)), tuple(range(n, 2 * n))[::-1]] + [(k, n + k, n + (k + 1) % n, (k + 1) % n) for k in range(n)], j)
    for x in np.arange(-2.0, -.75, .11): B.boite((x, .30, 2.27), (x + .05, 1.10, 2.30), no, .005)
    B.boite((-1.95, -1.05, 2.27), (-.55, -.15, 2.36), M["jaune2"], .05); B.cyl((-.75, -.95, 2.2), (-.75, -.95, 2.72), .065, no, 12); B.boite((-.25, -1.30, 1.34), (.75, -.62, 1.95), j, .10); B.boite((.75, -1.28, 1.34), (1.45, -.70, 1.62), no, .05)
    B.boite((-.20, .38, 1.34), (1.55, 1.32, 2.95), no, .10); B.boite((-.10, .42, 1.95), (1.60, 1.35, 2.82), M["verre"], .06); B.boite((-.18, .40, 2.90), (1.46, 1.31, 3.02), j, .06); B.boite((.35, .55, 3.0), (1.15, 1.15, 3.035), M["verre"], .02); B.boite((1.54, .46, 1.55), (1.59, 1.25, 2.80), M["verre"], .02); B.cyl((-.02, .52, 3.0), (-.02, .52, 3.15), .07, M["orange"], 10)
    f = [(.55, 1.45), (.35, 1.95), (1.75, 4.10), (3.05, 4.78), (3.75, 4.72), (5.75, 3.62), (5.70, 3.28), (3.55, 4.05), (2.70, 3.85), (1.15, 1.75)]; B.profil(f[::-1], -.36, .16, j)                                     # flèche coudée
    b = [(5.05, 4.05), (5.55, 4.30), (6.10, 3.45), (6.95, 1.42), (6.70, 1.30), (5.55, 3.05)]; B.profil(b[::-1], -.29, .09, j); go = [(6.60, 1.62), (7.10, 1.45), (7.30, .95), (7.05, .42), (6.45, .18), (5.95, .30), (6.02, .42), (6.45, .40), (6.85, .66), (6.95, 1.0)]; B.profil(go[::-1], -.72, .52, no)
    for q in range(5): B.boite((5.72, -.66 + q * .28, .24), (6.02, -.56 + q * .28, .34), M["acier"], .02)
    for a, c, y in (((.95, 1.50), (2.35, 3.70), -.50), ((.95, 1.50), (2.35, 3.70), .30), ((2.95, 4.95), (5.15, 4.32), -.10), ((5.75, 3.95), (6.75, 1.95), -.10)): a, c = np.array([a[0], y, a[1]]), np.array([c[0], y, c[1]]); mid = a + (c - a) * .55; B.cyl(a, mid, .085, j, 12); B.cyl(mid, c, .05, M["chrome"], 10)
    for y in (-.02, .04): B.cyl((1.7, y - .1, 4.15), (3.1, y - .1, 4.88), .025, no, 6); B.cyl((3.1, y - .1, 4.88), (5.0, y - .1, 4.25), .025, no, 6)
    return B.objet(nom)


def rouleau(M, rng, nom="rouleau"):
    j, no, g = M["jaune"], M["noir"], M["gris"]; B = Bati([j, no, g, M["acier"], M["verre"], M["pneu"], M["jante"], M["orange"], M["terre"], M["jaune2"]]); B.cyl((1.95, -1.06, .76), (1.95, 1.06, .76), .76, M["acier"], 40, c=.03); [B.boite((1.05, s * 1.12, .50), (2.90, s * 1.26, 1.02), j, .05) for s in (-1, 1)]; B.boite((2.72, -1.26, .55), (2.92, 1.26, 1.0), j, .05); B.boite((.98, -1.26, .55), (1.16, 1.26, 1.05), j, .05); B.boite((2.66, -1.05, 1.02), (2.80, 1.05, 1.10), no, .02)
    B.boite((.35, -.35, .55), (1.05, .35, .95), g, .05); B.boite((-2.75, -.78, .85), (-.75, .78, 1.98), j, .16); B.boite((-.80, -.86, .70), (.42, .86, 1.18), j, .06)
    for x in np.arange(-2.5, -1.6, .10): B.boite((x, -.5, 1.97), (x + .045, .5, 2.0), no, .005)
    B.cyl((-1.05, -.55, 1.9), (-1.05, -.55, 2.55), .05, no, 10); B.boite((-.35, -.28, 1.15), (.15, .28, 1.35), no, .05); B.boite((-.45, -.28, 1.30), (-.33, .28, 1.85), no, .05); B.cyl((.30, 0, 1.2), (.12, 0, 1.75), .03, no, 8); B.cyl((.10, 0, 1.75), (.085, 0, 1.80), .20, no, 16)
    for x in (-.72, .36): [B.boite((x - .035, s * .78 - .035, 1.15), (x + .035, s * .78 + .035, 2.92), no, .01) for s in (-1, 1)]
    B.boite((-.95, -.95, 2.90), (.62, .95, 2.99), M["jaune2"], .04); B.cyl((-.6, .7, 2.98), (-.6, .7, 3.12), .07, M["orange"], 10); [B.roue(-1.65, s * 1.02, .76, .76, .56, M["pneu"], M["jante"]) for s in (-1, 1)]; return B.objet(nom)


def chargeuse(M, rng, nom="chargeuse"):
    j, no, g = M["jaune"], M["noir"], M["gris"]; B = Bati([j, no, g, M["acier"], M["verre"], M["pneu"], M["jante"], M["orange"], M["gravier_tas"], M["jaune2"], M["chrome"]]); [B.roue(x, s * 1.05, .82, .82, .62, M["pneu"], M["jante"]) for x in (1.45, -1.60) for s in (-1, 1)]
    B.boite((-3.35, -1.05, 1.10), (-1.05, 1.05, 2.18), j, .18); B.boite((-3.62, -1.10, .70), (-3.10, 1.10, 1.45), no, .12); B.boite((-2.6, -.5, 2.16), (-1.6, .5, 2.22), no, .02); [B.boite((-3.0 + q * .13, -.85, 2.17), (-2.94 + q * .13, .85, 2.20), no, .005) for q in range(3)]; B.cyl((-1.35, .6, 2.1), (-1.35, .6, 2.75), .06, no, 10); B.boite((-1.05, -.72, 1.05), (.55, .72, 1.45), g, .06); B.boite((-1.00, -.70, 1.45), (.52, .70, 3.05), no, .12); B.boite((-.92, -.73, 1.95), (.56, .73, 2.92), M["verre"], .08); B.boite((-1.08, -.78, 3.03), (.62, .78, 3.16), j, .06); B.cyl((-.8, .5, 3.15), (-.8, .5, 3.30), .07, M["orange"], 10)
    B.boite((.55, -.55, .75), (2.05, .55, 1.65), j, .10); [B.profil([(.95, 1.55), (.95, 1.95), (2.2, 1.55), (3.05, .75), (2.95, .45), (2.0, 1.15)][::-1], s * .62 - .10, s * .62 + .10, j) for s in (-1, 1)]; [B.boite((1.0 if x else -2.25, s * .72, 1.66 if x else 1.62), (1.95 if x else -1.0, s * 1.36, 1.74 if x else 1.70), j, .03) for x in (0, 1) for s in (-1, 1)]
    P = [(3.05 + .62 * math.cos(a) * 1.0, .72 + .62 * math.sin(a)) for a in np.linspace(math.radians(118), math.radians(262), 9)]; P2 = [(x + .06, z + .01) for x, z in P][::-1]; B.profil((P + [(4.15, .06), (4.15, .13)] + P2)[::-1], -1.48, 1.48, M["jaune2"]); [B.profil(([(x, z) for x, z in P] + [(4.0, .1), (3.55, 1.02)])[::-1], s * 1.48 - .03, s * 1.48 + .03, M["jaune2"]) for s in (-1, 1)]; [B.boite((4.05, -1.42 + q * .40, .04), (4.35, -1.30 + q * .40, .12), M["acier"], .02) for q in range(8)]; bosse_terre(B, 2.75, 3.95, -1.42, 1.42, .55, .45, M["gravier_tas"], rng); return B.objet(nom)


def pickup(M, rng, nom="pickup"):
    b, no = M["blanc"], M["noir"]; B = Bati([b, no, M["verre"], M["pneu"], M["jante2"], M["chrome"], M["gris"], M["terre"], M["orange"]]); [B.roue(x, s * .78, .39, .39, .27, M["pneu"], M["jante2"]) for x in (1.62, -1.55) for s in (-1, 1)]; B.boite((-2.62, -.91, .50), (2.55, .91, 1.02), b, .10); B.boite((.95, -.86, .98), (2.50, .86, 1.16), b, .10); cab = [(-.72, 1.02), (-.60, 1.72), (.62, 1.76), (1.22, 1.10)]; B.profil(cab[::-1], -.74, .74, b); B.profil([(.66, 1.745), (1.235, 1.125), (1.21, 1.10), (.62, 1.72)], -.66, .66, M["verre"]); B.boite((-.76, -.62, 1.18), (-.62, .62, 1.62), M["verre"], .03)
    for s in (-1, 1): B.boite((-.52, s * .735, 1.16), (.60, s * .762, 1.62), M["verre"], .03); B.boite((.92, s * .92, 1.10), (1.05, s * 1.10, 1.26), no, .03); B.boite((-2.58, s * .90, 1.0), (-.80, s * .80, 1.12), b, .02); B.boite((2.48, s * .72 - .14, .74), (2.575, s * .72 + .14, .92), M["chrome"], .03)
    B.boite((-2.52, -.78, .98), (-.80, .78, 1.035), no, .01); B.boite((-2.63, -.88, .98), (-2.55, .88, 1.12), b, .02); B.boite((2.50, -.88, .46), (2.66, .88, .70), M["gris"], .05); B.boite((-2.72, -.85, .48), (-2.60, .85, .66), M["gris"], .04); B.cyl((-.80, -.6, 1.80), (-.80, .6, 1.80), .035, no, 8); [B.cyl((-.80, s * .6, 1.05), (-.80, s * .6, 1.80), .035, no, 8) for s in (-1, 1)]
    if rng.random() < .6: B.boite((-2.2, -.5, 1.03), (-1.5, .1, 1.35), M["gris"], .03); B.cyl((-1.2, .35, 1.04), (-1.2, .35, 1.42), .16, M["orange"], 14)
    return B.objet(nom)


def conteneur(M, c, rng, L=6.06, bureau=False, nom="conteneur"):
    p, no = M[c], M["noir"]; B = Bati([p, no, M["acier"], M["verre"], M["blanc"], M["gris"]]); w, h = 2.44, 2.59; B.boite((-L / 2 + .04, -w / 2 + .04, .14), (L / 2 - .04, w / 2 - .04, h - .045), p, .01)
    n = int(L / .278); [B.boite((-L / 2 + .16 + q * .278, -w / 2 + .10, h - .05), (-L / 2 + .16 + q * .278 + .14, w / 2 - .10, h - .012), p, .012) for q in range(n - 1)]; [B.boite((-L / 2 + .16 + q * .278, s * (w / 2 - .045), .22), (-L / 2 + .16 + q * .278 + .16, s * (w / 2 - .004), h - .16), p, .012) for q in range(n - 1) for s in (-1, 1)]
    for sx in (-1, 1):
        for sy in (-1, 1): B.boite((sx * (L / 2 - .14), sy * (w / 2 - .14), 0), (sx * L / 2, sy * w / 2, h), p, .015); [B.boite((sx * (L / 2 - .18), sy * (w / 2 - .16), z), (sx * (L / 2 + .004), sy * (w / 2 + .004), z + .12), M["gris"], .01) for z in (0, h - .115)]
        B.boite((sx * (L / 2 - .10), -w / 2, h - .13), (sx * L / 2, w / 2, h - .002), p, .015); B.boite((sx * (L / 2 - .10), -w / 2, .02), (sx * L / 2, w / 2, .18), p, .015)
    for sy in (-1, 1): B.boite((-L / 2, sy * (w / 2 - .08), h - .12), (L / 2, sy * w / 2, h - .002), p, .015); B.boite((-L / 2, sy * (w / 2 - .08), .02), (L / 2, sy * w / 2, .18), p, .015)
    [B.cyl((L / 2 + .03, y, .2), (L / 2 + .03, y, h - .18), .022, M["acier"], 8) for y in (-.85, -.35, .35, .85)]
    if bureau: B.boite((-1.9, -w / 2 - .02, 1.05), (-.7, -w / 2 + .03, 1.95), M["verre"], .02); B.boite((.6, -w / 2 - .025, .15), (1.5, -w / 2 + .03, 2.15), M["blanc"], .02); B.boite((-1.2, -.35, h), (-.35, .30, h + .55), M["blanc"], .04); B.boite((-1.1, -.25, h + .54), (-.45, .20, h + .57), no, .01)
    return B.objet(nom)


def buses(M, rng, n=(5, 4, 3), r=.62, L=2.4, nom="buses"):
    B = Bati([M["beton"], M["noir"], M["bois"]]); z = r
    for e, k in enumerate(n):
        for q in range(k):
            if e == len(n) - 1 and q == k - 1: continue
            y = (q - (k - 1) / 2) * 2 * r * 1.03; dx = rng.normal(0, .07); s = rng.choice((-1, 1)); a, b = np.array([dx - s * L / 2, y, z]), np.array([dx + s * L / 2, y, z]); B.cyl(a, b, r, M["beton"], 30, creux=r * .80, c=.02); B.cyl(b - np.array([s * .26, 0, 0]), b, r * 1.10 if e == 0 and q in (0, k - 1) else r * 1.02, M["beton"], 30, creux=r * .84, c=.02)
        z += r * 1.03 * math.sqrt(3)
    [B.boite((-.9, s * (n[0] * r * 1.04 + .06) - .06, 0), (.9, s * (n[0] * r * 1.04 + .06) + .06, .14), M["bois"], .01) for s in (-1, 1)]; return B.objet(nom)


def fers(M, rng, paquets=5, L=12., nom="fers"):
    B = Bati([M["rouille"], M["bois"], M["acier"]]); [B.boite((x - .06, -1.7, 0), (x + .06, 1.7, .13), M["bois"], .01) for x in np.linspace(-L / 2 + 1.2, L / 2 - 1.2, 5)]
    for p in range(paquets):
        y0 = (p - (paquets - 1) / 2) * .62 + rng.normal(0, .05); a = rng.normal(0, .010); d = rng.normal(0, .25)
        for q in range(26): ph = rng.random() * 6.28; rr = .13 * math.sqrt(rng.random()); y, z = y0 + rr * math.cos(ph), .13 + .11 + rr * .7 * math.sin(ph); u, v = rng.normal(0, .012, 2); x0 = d + rng.normal(0, .06); B.cyl((x0 - L / 2, y + a * -L / 2 + u, z), (x0 + L / 2, y + a * L / 2 + v, z + rng.normal(0, .006)), .014, M["rouille"], 5, c=.003)
        [B.boite((d + x - .012, y0 + a * x - .15, .12), (d + x + .012, y0 + a * x + .15, .36), M["acier"], .004) for x in (-4., -1.3, 1.4, 4.1)]
    return B.objet(nom)


def grumeaux(n, m, rng, oct_=5, rug=.6):
    """bruit fractal n x n, centré ; m : nombre de taches au premier niveau"""
    out = np.zeros((n, n))
    for o in range(oct_):
        k = min(n, int(m * 2 ** o) + 2); g = rng.random((k, k)) - .5; t = np.linspace(0, k - 1.001, n); i = t.astype(int); u = t - i; u = u * u * (3 - 2 * u); a = g[i][:, i] * (1 - u) + g[i][:, i + 1] * u; b_ = g[i + 1][:, i] * (1 - u) + g[i + 1][:, i + 1] * u; out += rug ** o * (a * (1 - u[:, None]) + b_ * u[:, None])
    return out


def tas(nom, R, H, m, rng, n=170, etire=1.25):
    """tas déversé par bennes : cônes au talus naturel qui se chevauchent, sommets émoussés, pied éboulé, gros grain en bas"""
    x = np.linspace(-1.4, 1.4, n); X, Y = np.meshgrid(x * R * etire, x * R); Z = np.full(X.shape, -9.); wx, wy = grumeaux(n, 3, rng) * R * .32, grumeaux(n, 3, rng) * R * .32; talus = H / R * 1.08
    for q in range(7): a = rng.random() * math.tau; e = (.15 if q == 0 else rng.uniform(.25, .62)) * R; cx, cy, h = e * math.cos(a) * etire, e * math.sin(a) * .8, H * (1. if q == 0 else rng.uniform(.55, .90)); d = np.hypot(X + .7 * wx - cx, Y + .7 * wy - cy); Z = np.maximum(Z, h - talus * (np.sqrt(d * d + (.16 * R) ** 2) - .10 * R))
    pied = np.clip(1 - np.abs(Z) / (.30 * H), 0, 1); Z = np.where(Z > .02, Z, .02 + (Z - .02) * .55); Z = Z + grumeaux(n, 8, rng, 5, .60) * (.035 + .085 * pied) * np.clip(Z / .12 + 1, 0, 1); bord = np.maximum(np.abs(X) / (1.4 * R * etire), np.abs(Y) / (1.4 * R)); Z = np.where(bord > .90, -.5, Z)
    V = np.stack([X, Y, Z], -1).reshape(-1, 3); i = (np.arange(n - 1)[:, None] * n + np.arange(n - 1)[None]).ravel(); return mesh(nom, V, np.stack([i, i + 1, i + 1 + n, i + n], 1).tolist(), m, True)


def eboulis(o, R, M, k, i, n=190):
    """cailloux et mottes roulés au pied d'un tas (objet o déjà posé), sur un mètre environ"""
    import bmesh; g = np.random.default_rng(300 + i); V = np.array([v.co for v in o.data.vertices]); r = np.hypot(V[:, 0], V[:, 1]); p = V[(V[:, 2] > .0) & (V[:, 2] < .16) & (r > .55 * R)]
    if not len(p): return
    p = p[g.integers(len(p), size=n)]; u = p[:, :2] / np.hypot(p[:, 0], p[:, 1])[:, None]; q = p[:, :2] + u * (g.exponential(.42, n) - .25)[:, None] + g.normal(0, .12, (n, 2)); a = o.rotation_euler[2]; q = np.c_[q[:, 0] * math.cos(a) - q[:, 1] * math.sin(a), q[:, 0] * math.sin(a) + q[:, 1] * math.cos(a)] + [o.location[0], o.location[1]]; Q = []
    for j in range(4):
        b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=1, radius=1.); s = g.uniform(.6, 1.1, 3) * [1, 1, .7]
        for v in b.verts: v.co = Vector([c * f * (1 + g.uniform(-.18, .18)) for c, f in zip(v.co, s)])
        me = bpy.data.meshes.new("motte%d_%d" % (i, j)); b.to_mesh(me); b.free(); me.materials.append(M[k]); Q.append(bpy.data.objects.new(me.name, me))
    e = (.055 * np.exp(g.exponential(.45, n))).clip(0, .24); scatter("eboulis%d" % i, Q, np.c_[q, e * .25], rot=np.c_[g.normal(0, .3, (n, 2)), g.random(n) * math.tau], scale=e)


def divers(M, rng, nom="divers"):
    """fûts, cuve, palettes sous bâche, planches, groupe électrogène"""
    B = Bati([M["c_bleu"], M["c_rouille"], M["bois"], M["bache"], M["jaune2"], M["noir"], M["plast"], M["beton"], M["blanc"], M["gris"]])
    for q in range(11): x, y = (q % 4) * .66 + rng.normal(0, .05), (q // 4) * .66 + rng.normal(0, .05); B.cyl((x, y, 0), (x, y, .88), .29, M["c_bleu"] if rng.random() < .6 else M["c_rouille"], 18, c=.03)
    for e in range(9): B.boite((-3.6, 1.2 + e * .02, .10 + e * .055), (.2, 2.1 - e * .03, .15 + e * .055), M["bois"], .004, rz=rng.normal(0, .012))
    [B.boite((x - .05, 1.1, 0), (x + .05, 2.2, .10), M["bois"]) for x in (-3.2, -1.7, -.2)]
    for x, y in ((4.4, .1), (5.75, .2), (4.5, 1.6)): B.boite((x - .55, y - .55, 0), (x + .55, y + .55, .14), M["bois"], .01); B.boite((x - .58, y - .58, .14), (x + .58, y + .58, 1.02 + rng.normal(0, .08)), M["bache"], .12)
    B.cyl((-5.2, .6, 0), (-5.2, .6, 1.95), .92, M["plast"], 32, c=.12); B.cyl((-5.2, .6, 1.93), (-5.2, .6, 2.06), .26, M["plast"], 16); return B.objet(nom)


def groupe(M, rng, nom="groupe"):
    B = Bati([M["jaune2"], M["noir"], M["gris"], M["pneu"], M["jante2"]]); B.boite((-1.5, -.62, .45), (1.5, .62, 1.75), M["jaune2"], .07); B.boite((-1.65, -.68, .28), (1.65, .68, .46), M["noir"], .03); [B.boite((-1.2 + q * .10, -.5, 1.74), (-1.15 + q * .10, .5, 1.77), M["noir"], .004) for q in range(8)]; B.cyl((.9, .2, 1.7), (.9, .2, 2.05), .06, M["noir"], 10); [B.roue(0, s * .80, .32, .32, .20, M["pneu"], M["jante2"]) for s in (-1, 1)]; B.cyl((1.6, 0, .4), (2.6, 0, .35), .04, M["noir"], 8); return B.objet(nom)
