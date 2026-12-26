"""Le bateau pilote du film : petite vedette moderne de 11,6 m, coque bleue du logo, liston clair, cabine vitrée éclairée doucement, pilote à la barre (silhouette, sans visage), mât avec un feu blanc au-dessus d'un feu rouge.
Repère de l'objet : x vers l'avant, y vers bâbord, z au-dessus de la flottaison.
    B = pilote()                      # B["racine"] : à placer et à tourner (rotation z = 90° - cap) ; B["fanal"] : point d'accroche de la lampe, à l'arrière ; B["feux"] : {nom: (position locale, intensité rvb, rayon)}
    from bf_pilote import FEUX, monde  # en finition, sans Blender : monde(p, (x, y, cap, tangage, roulis, dz)) → position dans le monde
Les feux sont dessinés et reflétés en finition (bf_reflets.points et Eau.lampes) : ici, seulement de petites lampes éteintes et la lumière qu'elles jettent autour d'elles."""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bf_commun as K
FANAL = (-5.05, -.98, 1.62)                                                      # milieu du verre du fanal, accroché à la potence arrière, côté tribord
FEUX = {"blanc": ((-1.05, 0, 5.72), np.array((1.0, .97, .90)) * 26.0, .055), "rouge": ((-.92, 0, 4.66), np.array((1.0, .030, .016)) * 20.0, .055), "vert": ((1.35, -1.30, 3.12), np.array((.03, 1.0, .42)) * 2.2, .035), "fanal": (FANAL, K.CHAUD * 11.0, .060)}
W_CABINE = 58.0
def monde(p, etat):
    """point du bateau → point du monde (mêmes rotations que Blender : roulis, puis tangage, puis cap)"""
    x, y, cap, tg, rl, dz = etat; a, b, c = rl, -tg, math.radians(90 - cap); q = np.atleast_2d(np.asarray(p, float)); X, Y, Z = q[:, 0], q[:, 1], q[:, 2]
    Y, Z = Y * math.cos(a) - Z * math.sin(a), Y * math.sin(a) + Z * math.cos(a); X, Z = X * math.cos(b) + Z * math.sin(b), -X * math.sin(b) + Z * math.cos(b); X, Y = X * math.cos(c) - Y * math.sin(c), X * math.sin(c) + Y * math.cos(c); return np.stack([X + x, Y + y, Z + dz], -1)
try: import bpy
except ImportError: bpy = None
if bpy:
    from bf_phare import *
    L0, L1 = -5.6, 6.0
    def _s(u, a, b, p): return np.clip((u - a) / (b - a), 0, 1) ** p
    def livet(u): return 1.12 + .66 * u ** 2.3                                   # hauteur du plat-bord
    def largeur(u): return (1.80 - .10 * np.clip((.25 - u) / .25, 0, 1) ** 2) * (1 - _s(u, .44, 1.0, 2.5)) + .035
    def coque(m_bleu, m_fond):
        n = 64; U = np.linspace(0, 1, n) ** .92; V, F, M = [], [], []; bd = largeur(U); bc = 1.56 * (1 - _s(U, .30, .955, 2.0)) + .012; zk = -.60 + 1.05 * _s(U, .70, 1.0, 2.6); zc = -.03 + 1.02 * _s(U, .34, 1.0, 1.75); zd = livet(U); sec = []
        for i, u in enumerate(U):
            y = [0, .5 * bc[i], bc[i], bc[i] + .055 * (1 - _s(u, .75, 1, 1.5))]; z = [zk[i], zk[i] + (zc[i] - zk[i]) * .46, zc[i], zc[i] + .012]
            for q in np.linspace(.12, 1, 9): fl = .16 * _s(u, .45, .95, 1.0) * math.sin(math.pi * q) ; y.append(y[3] + (bd[i] - y[3]) * (q - fl)); z.append(z[3] + (zd[i] - z[3]) * q)
            y, z = np.array(y), np.array(z); v = np.clip((z - zk[i]) / (zd[i] - zk[i]), 0, 1); x = L0 + (L1 - L0) * u - 1.25 * _s(u, .62, 1.0, 1.4) * (1 - v) ** 1.25; sec.append(np.stack([x, y, z], -1))
        S = np.array(sec); m = S.shape[1]; V = np.concatenate([S.reshape(-1, 3), (S * (1, -1, 1)).reshape(-1, 3)])
        for c in (0, 1):
            for i in range(n - 1):
                for j in range(m - 1): a = c * n * m + i * m + j; f = (a, a + 1, a + m + 1, a + m) if c else (a, a + m, a + m + 1, a + 1); F.append(f); M.append(1 if j < 2 else 0)
        F += [tuple([j for j in range(m)][::-1] + [n * m + j for j in range(1, m)])]; M.append(0)
        o = mesh("coque", V, F, m_bleu); o.data.materials.append(m_fond); o.data.polygons.foreach_set("material_index", M); lisse(o, 26); return o
    def pont(m):
        U = np.linspace(0, .985, 40); y = np.maximum(largeur(U) - .05, .01); z = livet(U) - .30; x = L0 + (L1 - L0) * U + .02; V = np.concatenate([np.stack([x, y, z], -1), np.stack([x, -y, z], -1)]); return mesh("pont", V, [(i, i + 40, i + 41, i + 1) for i in range(39)], m)
    def ligne(u0, u1, dz, dy, r, m, nom, n=40, bouts=False):
        """bourrelet qui suit le plat-bord, des deux côtés"""
        S = []
        for sg in (-1, 1):
            U = np.linspace(u0, u1, n); P_ = np.stack([L0 + (L1 - L0) * U, sg * (largeur(U) + dy), livet(U) + dz], -1); S += [(a, b, r) for a, b in zip(P_, P_[1:])]
        return tubes(nom, S, m, 8)
    def pilote(texte_coque=False, lumiere=True, detail=True):
        r = link(bpy.data.objects.new("pilote", None)); O = []; add = lambda o: (O.append(o), o)[1]; B = lambda nom, t, p, m, b=.012: add(box("pil_" + nom, t, p, mat(m) if isinstance(m, str) else m, b))
        bleu = material("coque_bleue", tuple(np.array(K.BLEU_LOGO) * (1.0, 1.15, 1.35)), .26, 0, Coat_Weight=.5, Coat_Roughness=.08); t = bleu.node_tree; p = principled(bleu); o_ = noeud(t, "ShaderNodeTexCoord").outputs["Object"]; g = bruit(t, noeud(t, "ShaderNodeMapping", {"Vector": o_, "Scale": (.5, 1, 2.6)}).outputs[0], 1.4, 6.0, .62); t.links.new(fois(t, tuple(np.array(K.BLEU_LOGO) * (1.0, 1.15, 1.35)), M_(t, "MULTIPLY_ADD", g, .55, .72)), p.inputs["Base Color"]); t.links.new(M_(t, "MULTIPLY_ADD", g, .32, .14), p.inputs["Roughness"])
        fond = material("oeuvres_vives", (.018, .020, .024), .55); clair = material("liston", (.62, .64, .55), .42); blanc = material("gelcoat", (.74, .75, .74), .30, 0, Coat_Weight=.35, Coat_Roughness=.10); t = blanc.node_tree; p = principled(blanc); g = bruit(t, noeud(t, "ShaderNodeTexCoord").outputs["Object"], 1.6, 5.0); t.links.new(fois(t, (.74, .75, .74), M_(t, "MULTIPLY_ADD", g, .24, .86)), p.inputs["Base Color"]); gris = material("antiderapant", (.17, .19, .20), .8); inter = material("cabine_int", (.50, .46, .38), .8); noir = material("tableau", (.020, .021, .024), .5); tenue = material("tenue", (.012, .016, .028), .9); peau_ = material("tete", (.030, .020, .015), .8)
        add(coque(bleu, fond)); add(pont(gris)); add(ligne(0, .992, .015, -.01, .040, clair, "pil_platbord")); add(ligne(0, .985, -.36, .030, .052, clair, "pil_liston")); add(ligne(.02, .60, -.62, -.035, .030, mat("sombre"), "pil_defense"))
        # tableau arrière, plage arrière, coffre moteur
        B("coffre", (1.15, 1.7, .46), (-4.15, 0, 1.04), blanc, .05); B("banc", (.42, 2.6, .42), (-2.55, 0, 1.02), blanc, .04); B("plage", (.42, 2.7, .07), (-5.78, 0, .36), gris, .02)
        # rouf avant, bas et arrondi
        V = []; 
        for x, w_, h in ((2.2, 1.02, .62), (3.3, .90, .56), (4.0, .62, .40), (4.42, .30, .16)): V += [(x, -w_, livet(np.array((x - L0) / 11.6)) - .32), (x, -w_ * .86, livet(np.array((x - L0) / 11.6)) - .32 + h), (x, w_ * .86, livet(np.array((x - L0) / 11.6)) - .32 + h), (x, w_, livet(np.array((x - L0) / 11.6)) - .32)]
        ro = add(mesh("pil_rouf", V, [(4 * i + j, 4 * i + 4 + j, 4 * i + 5 + j, 4 * i + 1 + j) for i in range(3) for j in range(3)] + [(12, 13, 14, 15)[::-1]], blanc)); m = ro.modifiers.new("b", "BEVEL"); m.width, m.segments = .06, 3; lisse(ro, 40)
        # cabine : allège, montants inclinés, toit à visière
        zb, za, zh = .80, 1.70, 2.94; bas = [(-1.95, 1.20), (2.18, 1.12)]; top = [(-1.86, 1.14), (2.52, 1.06)]; ba = [(-1.95, 1.20, zb), (2.02, 1.13, zb)]; e = .035
        for sg in (-1, 1):
            add(mesh("pil_allege%d" % sg, [(-1.95, sg * 1.20, zb), (2.05, sg * 1.13, zb), (2.18, sg * 1.12, za), (-1.95, sg * 1.20, za)], [(0, 1, 2, 3) if sg < 0 else (3, 2, 1, 0)], blanc)); add(mesh("pil_doublure%d" % sg, [(-1.92, sg * 1.16, zb), (2.02, sg * 1.09, zb), (2.14, sg * 1.08, za), (-1.92, sg * 1.16, za)], [(0, 1, 2, 3) if sg < 0 else (3, 2, 1, 0)], inter))
        add(mesh("pil_front", [(2.05, -1.13, zb), (2.05, 1.13, zb), (2.18, 1.12, za), (2.18, -1.12, za)], [(0, 1, 2, 3)], blanc)); add(mesh("pil_arriere", [(-1.95, -1.20, zb), (-1.95, 1.20, zb), (-1.86, 1.14, zh), (-1.86, -1.14, zh)], [(3, 2, 1, 0)], blanc)); add(mesh("pil_arr_int", [(-1.92, -1.17, zb), (-1.92, 1.17, zb), (-1.83, 1.12, zh), (-1.83, -1.12, zh)], [(0, 1, 2, 3)], inter)); B("vitre_arr", (.02, .56, .80), (-1.93, .55, 2.36), noir, 0)
        pt = lambda x_, sg, h: np.array(((bas[0][0] + (bas[1][0] - bas[0][0]) * x_) * (1 - h) + (top[0][0] + (top[1][0] - top[0][0]) * x_) * h, sg * ((bas[0][1] + (bas[1][1] - bas[0][1]) * x_) * (1 - h) + (top[0][1] + (top[1][1] - top[0][1]) * x_) * h), za + (zh - za) * h)); S = []
        for sg in (-1, 1):
            for x_, r_ in ((0, .055), (.30, .032), (.62, .032), (1, .045)): S.append((pt(x_, sg, 0), pt(x_, sg, 1), r_))
            S += [(pt(0, sg, 0), pt(1, sg, 0), .028), (pt(0, sg, 1), pt(1, sg, 1), .030)]; add(mesh("pil_vitre%d" % sg, [pt(0, sg, 0), pt(1, sg, 0), pt(1, sg, 1), pt(0, sg, 1)], [(0, 1, 2, 3)], mat("vitre")))
        a0, a1, b0, b1 = pt(1, -1, 0), pt(1, 1, 0), pt(1, -1, 1), pt(1, 1, 1); S += [(a0 + (a1 - a0) * q, b0 + (b1 - b0) * q, .030) for q in (.33, .67)] + [(a0, a1, .028), (b0, b1, .03)]; add(mesh("pil_parebrise", [a0, a1, b1, b0], [(0, 1, 2, 3)], mat("vitre"))); add(tubes("pil_montants", S, blanc, 8))
        qa, qb = pt(.0, 1, 0), pt(.60, 1, 0); qc, qd = pt(.60, 1, 1), pt(.0, 1, 1); d_ = np.array((0, -.045, 0)); add(mesh("pil_placard", [qa + d_, qb + d_, qc + d_, qd + d_], [(0, 1, 2, 3)[::-1]], inter)); add(mesh("pil_placard_ext", [qa - d_ * .3, qb - d_ * .3, qc - d_ * .3, qd - d_ * .3], [(0, 1, 2, 3)], blanc)); B("etagere", (.62, .16, .03), (-1.45, .98, 2.30), noir, .005); B("carnets", (.34, .12, .17), (-1.50, .98, 2.40), noir, .01)
        for q in (.16, .5, .84): c_ = a0 + (a1 - a0) * q; add(tubes("pil_essuie%d" % int(q * 100), [(c_ + (.03, 0, .03), c_ + (.17, .16, .52), .010)], mat("sombre"), 4))
        B("toit", (4.95, 2.62, .11), (.30, 0, zh + .075), blanc, .045); B("plafond", (4.2, 2.1, .02), (.25, 0, zh - .005), inter, 0); B("plancher", (3.9, 2.2, .04), (.1, 0, zb), gris, 0)
        # intérieur : pupitre, barre, siège, pilote
        B("pupitre", (.62, 1.95, .95), (1.66, 0, 1.30), noir, .05); B("ecran", (.03, .46, .27), (1.36, .22, 1.92), material("ecran", (.01, .012, .014), .3, 0, Emission_Color=(.95, .62, .32, 1), Emission_Strength=.35), .01); B("siege", (.46, .50, .12), (.42, -.36, 1.42), noir, .04); B("dossier", (.10, .48, .62), (.18, -.36, 1.74), noir, .04); add(tubes("pil_pied", [((.42, -.36, .8), (.42, -.36, 1.4), .05)], mat("sombre"), 10))
        a_ = np.arange(20) * math.tau / 20; R = [np.array((1.24 + .10 * math.sin(q), -.36 + .19 * math.cos(q), 1.62 + .19 * math.sin(q))) for q in a_]; add(tubes("pil_barre", [(R[i], R[(i + 1) % 20], .013) for i in range(20)] + [(R[0], R[10], .010), (R[5], R[15], .010)], mat("inox"), 6))
        def el(nom, c_, d, m_, rot=(0, 0, 0)):
            bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=1, location=c_); q = bpy.context.object; q.name = "pil_" + nom; q.scale = d; q.rotation_euler = rot; q.data.materials.append(m_); q.data.polygons.foreach_set("use_smooth", [True] * len(q.data.polygons)); return add(q)
        el("buste", (.62, -.36, 1.86), (.15, .215, .36), tenue, (0, .10, 0)); el("epaules", (.66, -.36, 2.09), (.115, .245, .10), tenue); el("cou", (.68, -.36, 2.23), (.055, .058, .10), peau_); el("tete", (.71, -.36, 2.385), (.105, .080, .128), peau_, (0, .12, 0)); el("casquette", (.70, -.36, 2.445), (.115, .090, .075), tenue); B("visiere", (.10, .13, .012), (.83, -.36, 2.435), tenue, .004)
        add(tubes("pil_bras", [((.70, -.585, 2.07), (.93, -.62, 1.84), .055), ((.93, -.62, 1.84), (1.21, -.54, 1.72), .044), ((.70, -.135, 2.07), (.93, -.10, 1.84), .055), ((.93, -.10, 1.84), (1.21, -.18, 1.72), .044)], tenue, 10))
        # mât : feu blanc au-dessus du feu rouge, à 1,06 m l'un de l'autre ; antennes, radar
        x = -1.05; z = zh + .13; add(tubes("pil_mat", [((x, 0, z), (x, 0, 5.62), .038), ((x, 0, 5.62), (x, 0, 5.66), .075), ((x, 0, 4.56), (x, 0, 4.60), .075), ((x - .42, .34, z), (x, 0, 4.1), .022), ((x - .42, -.34, z), (x, 0, 4.1), .022), ((x, .0, 3.72), (x + .42, 0, 3.72), .03), ((-.2, .95, z), (-.35, .98, 5.5), .009), ((-.2, -.95, z), (-.32, -.98, 4.9), .009), ((.95, 0, z), (.95, 0, 3.25), .05)], blanc if False else mat("laque"), 8))
        verre_b, verre_r = emis("feu_blanc", (1, .97, .90), 14.0), emis("feu_rouge", (1, .03, .02), 10.0)
        for nom, zf, m_ in (("blanc", 5.72, verre_b), ("rouge", 4.66, verre_r)): q = add(revol("pil_feu_" + nom, [(.05, -.06), (.058, -.05), (.058, .05), (.05, .06)], m_, 16, 40)); q.location = (x + (0 if nom == "blanc" else .13), 0, zf); q.visible_glossy = False; q.visible_diffuse = False; add(tubes("pil_chapeau_" + nom, [((q.location.x, 0, zf + .06), (q.location.x, 0, zf + .09), .066)], mat("sombre"), 12))
        rd = B("radar", (.13, 1.25, .11), (x + .42, 0, 3.80), blanc, .04); rd.rotation_euler[2] = .7; B("projecteur", (.20, .20, .20), (1.35, .45, zh + .24), mat("sombre"), .05); B("caisson_v", (.30, .05, .16), (1.35, -1.30, 3.10), mat("sombre"), .01); B("caisson_r", (.30, .05, .16), (1.35, 1.30, 3.10), mat("sombre"), .01)
        # balcons : filière avant et mains courantes
        S = []
        for sg in (-1, 1):
            U = np.linspace(.60, .985, 9); Pp = np.stack([L0 + 11.6 * U, sg * np.maximum(largeur(U) - .07, .02), livet(U)], -1); S += [(a, a + (0, 0, .62), .013) for a in Pp] + [(a + (0, 0, h), b + (0, 0, h), .015 if h > .5 else .009) for h in (.62, .32) for a, b in zip(Pp, Pp[1:])]
            U = np.linspace(.0, .22, 5); Pp = np.stack([L0 + .1 + 11.6 * U, sg * (largeur(U) - .07), livet(U)], -1); S += [(a, a + (0, 0, .58), .013) for a in Pp] + [(a + (0, 0, .58), b + (0, 0, .58), .015) for a, b in zip(Pp, Pp[1:])]; S.append(((-1.7, sg * 1.29, 2.05 + 1.05), (2.2, sg * 1.29, 3.10), .012))
        add(tubes("pil_balcons", S, mat("inox"), 6))
        # potence arrière : le fanal y est accroché
        fx, fy, fz = FANAL; add(tubes("pil_potence", [((fx - .30, fy, .85), (fx - .30, fy, 2.02), .020), ((fx - .30, fy, 2.02), (fx - .22, fy, 2.14), .018), ((fx - .22, fy, 2.14), (fx, fy, 2.17), .016), ((fx, fy, 2.17), (fx, fy, 2.02), .008)], mat("inox"), 8)); fa = link(bpy.data.objects.new("place_fanal", None)); fa.location = (fx, fy, fz); fa.parent = r; provisoire = []
        for nom, pr, m_ in (("socle", [(.001, -.16), (.075, -.16), (.075, -.11), (.055, -.09)], mat("laiton")), ("verre", [(.052, -.09), (.066, -.05), (.066, .05), (.052, .09)], emis("fanal_verre", K.CHAUD, 9.0)), ("chapeau", [(.060, .09), (.075, .10), (.045, .15), (.012, .19), (.001, .20)], mat("laiton"))): q = add(revol("pil_fanal_" + nom, pr, m_, 20, 35)); q.location = (fx, fy, fz); provisoire.append(q)
        provisoire[1].visible_glossy = False; provisoire[1].visible_diffuse = False
        if texte_coque: t_ = texte("PILOTE", K.LATO_N, .62, -3.2, -1.86, .42, clair, .01, .002, "pil_nom"); add(t_)
        L = {}
        if lumiere:
            l = area((-.35, .25, 2.80), (-.35, .45, 0), 1.7, W_CABINE, (1.0, .66, .36), "cabine", 180, .9); l.visible_glossy = False; add(l); L["cabine"] = l
            for nom, w_ in (("blanc", 30.0), ("rouge", 14.0), ("fanal", 20.0)): q = lampe("POINT", FEUX[nom][0], w_, FEUX[nom][1] / FEUX[nom][1].max(), "pil_l_" + nom, .05); add(q); L[nom] = q
        for o in O: o.parent = r
        return dict(racine=r, fanal=fa, provisoire=provisoire, feux=FEUX, lampes=L, objets=O)
    def ecume(vitesse=4.35, images=132, graine=2, lueur=0.0):
        """écume discrète : moustache d'étrave, filets le long de la coque, remous derrière. Rend un objet vide (racine) à poser à (x, y, 0), même cap que le bateau, sans roulis ni tangage. Même échelle que le bateau. lueur : clarté propre de l'écume d'étrave (la vraie mousse renvoie la lumière de tous côtés ; utile quand la coque lui fait de l'ombre), 0 = aucune."""
        r = link(bpy.data.objects.new("ecume", None)); rng = np.random.default_rng(graine)
        m = material("ecume", (.80, .85, .87), .85, 0, Specular_IOR_Level=.3); t = m.node_tree; p = principled(m); o = noeud(t, "ShaderNodeTexCoord").outputs["Object"]; mp = noeud(t, "ShaderNodeMapping", {"Vector": o}); s = mp.inputs["Location"]
        for f in (1, images): s.default_value = (vitesse * (f - 1) / 24, 0, 0); s.keyframe_insert("default_value", frame=f)
        for fc in [c for c in _courbes(t)]:
            for k in fc.keyframe_points: k.interpolation = "LINEAR"
        a = noeud(t, "ShaderNodeAttribute", attribute_name="dens").outputs["Fac"]; g = bruit(t, noeud(t, "ShaderNodeMapping", {"Vector": mp.outputs[0], "Scale": (.55, 1.5, 1.5)}).outputs[0], 2.6, 7.0, .66); g2 = bruit(t, mp.outputs[0], 11.0, 4.0, .6); q = M_(t, "ADD", M_(t, "MULTIPLY", g, .70), M_(t, "MULTIPLY", g2, .30)); se = M_(t, "SUBTRACT", .78, M_(t, "MULTIPLY", a, .46)); t.links.new(pas_(t, M_(t, "SUBTRACT", q, se), 0.0, .11), p.inputs["Alpha"])
        if lueur: p.inputs["Emission Color"].default_value = (.80, .88, .95, 1); t.links.new(M_(t, "MULTIPLY", M_(t, "MULTIPLY", pas_(t, noeud(t, "ShaderNodeSeparateXYZ", {"Vector": o}).outputs[0], -8.0, -4.0), M_(t, "ADD", .10, M_(t, "MULTIPLY", g2, 1.8))), lueur), p.inputs["Emission Strength"])
        def bande(nom, X, coupe, dens):
            """X : abscisses ; coupe(x) → (n, 2) points (y, z) ; dens(x) → (n,)"""
            V, F, D = [], [], []; n = len(coupe(X[0])); pas = abs(X[1] - X[0])
            def doux(l):
                """hasard continu le long de la bande : écart type 1, longueur l (m)"""
                k = np.arange(-int(3 * l / pas) - 1, int(3 * l / pas) + 2) * pas / l; k = np.exp(-k * k / 2); q = np.stack([np.convolve(rng.normal(size=len(X) + len(k) - 1), k, "valid") for _ in range(n)], 1); return q / q.std()
            A_, B_, C_ = doux(.55), doux(.16), doux(.80)
            for i, x in enumerate(X):
                c = np.asarray(coupe(x), float); c[1:-1, 1] *= np.clip(1 + .20 * A_[i, 1:-1] + .12 * B_[i, 1:-1], .4, 1.55); c[1:, 0] += np.sign(c[1:, 0] + 1e-9) * .05 * C_[i, 1:]; V += [(x, y, z) for y, z in c]; D += list(np.clip(dens(x), 0, 1))
            F = [(i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1) for i in range(len(X) - 1) for j in range(n - 1)]; ob = mesh(nom, V, F, m, True); at = ob.data.attributes.new("dens", "FLOAT", "POINT"); at.data.foreach_set("value", np.asarray(D, np.float32)); ob.parent = r; return ob
        X = np.arange(5.0, -13.0, -.09)
        for sg in (-1, 1):
            h = lambda x: .42 * math.exp(-max(0, 4.9 - x) / 2.4) + .15 * math.exp(-max(0, 4.9 - x) / 9.0); y = lambda x: .10 + .47 * (5.0 - x) ** .80 * .62
            bande("moustache%d" % sg, X, lambda x: [(sg * (y(x) - .22), -.03), (sg * (y(x) - .06), .80 * h(x)), (sg * (y(x) + .08), h(x)), (sg * (y(x) + .30), .45 * h(x)), (sg * (y(x) + .62), .10 * h(x)), (sg * (y(x) + 1.0), -.02)], lambda x: np.array((.2, .97, .94, .74, .38, 0)) * (.42 + .58 * math.exp(-max(0, 4.9 - x) / 7.0)) * min(1, (x + 13) / 6))
        Y = np.linspace(-1, 1, 11); bande("remous", np.arange(-5.7, -34.0, -.14), lambda x: np.stack([Y * (1.25 + .055 * (-5.7 - x)), .015 + .20 * np.exp(-(-5.7 - x) / 8.0) * (1 - Y ** 2)], -1), lambda x: (1 - Y ** 2) ** .5 * math.exp(-(-5.7 - x) / 14.0))
        return r
    def _courbes(t):
        ad = t.animation_data; ac = ad.action if ad else None
        if not ac: return []
        if hasattr(ac, "fcurves"): return list(ac.fcurves)
        return [c for l in ac.layers for st in l.strips for bag in st.channelbags for c in bag.fcurves]
