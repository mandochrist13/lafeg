"""La salle de veille du port (A14, A16) : une grande vitre inclinée, du bois, un pupitre éteint, un tableau à volets éclairé par le ruban de sa casquette, le veilleur de dos.
    S = salle()                      # tout, posé à la hauteur bf_a14_commun.ZS ; S["rampe"] : la lumière de la rampe ; S["veilleur"]
    from bf_volets import etat, poser  # l'état de chaque volet à l'instant t et leur dessin : en finition, sans Blender (voir bf_volets.py)
Ici les volets sont nus et noirs, à leur place exacte : la finition ajoute les lettres. Toutes les mesures sont dans bf_a14_commun.py."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bf_phare import *; import bf_a14_commun as C, bf_volets as V
Z = C.ZS; XG, XD = -3.4, 3.5                                                     # bouts de la baie vitrée
def vitre_y(z): return C.VITRE_Y + C.PENTE * (z - C.VITRE_Z0)                     # plan de la vitre (z au-dessus du sol de la salle)
def bois(nom, aid, taille, teinte, vernis=.35, rot=0.0):
    m = pbr(nom, aid, size=taille, coords="Object", normal=.6, rough=(-.02, .85), tint=teinte, blend=.2, rot=rot); p = principled(m); p.inputs["Coat Weight"].default_value = vernis; p.inputs["Coat Roughness"].default_value = .22; return m
def boite(nom, x0, x1, y0, y1, z0, z1, m, biseau=.003): return box(nom, (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, Z + (z0 + z1) / 2), m, biseau)
def extrude(nom, prof, x0, x1, m, angle=40):
    """profil (y, z) tiré le long de x"""
    n = len(prof); V_ = [(x, y, Z + z) for x in (x0, x1) for y, z in prof]; o = mesh(nom, V_, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n))[::-1], tuple(range(n, 2 * n))], m); return lisse(o, angle)
def baie():
    """montants d'aluminium bronze inclinés vers le dehors, joints, traverses. La vitre elle-même n'est pas calculée : penchée ainsi, elle ne renvoie que le plafond sombre"""
    alu = material("alu_bronze", (.038, .036, .034), .34, .85); joint = material("joint", (.006, .006, .007), .7); O = []; z0, z1 = C.VITRE_Z0, C.VITRE_Z1; a = math.atan(C.PENTE); L = math.hypot(z1 - z0, C.PENTE * (z1 - z0))
    def penche(nom, x, dx, dy, m, dec=0.0, b=.004): o = box(nom, (dx, dy, L + .10), (x, vitre_y((z0 + z1) / 2) + dec, Z + (z0 + z1) / 2), m, b); o.rotation_euler[0] = -a; O.append(o); return o
    for x in (XG, C.MONTANT, XD): penche("montant", x, .058, .110, alu, -.028); [penche("joint", x + s * .034, .012, .030, joint, -.004, .002) for s in (-1, 1)]
    for z, h in ((z0 + .022, .05), (z1 - .022, .05)): O.append(boite("traverse", XG, XD, vitre_y(z) - .07, vitre_y(z) + .04, z - h / 2, z + h / 2, alu, .004)); s = 1 if z < 1.5 else -1; O.append(boite("joint_h", XG, XD, vitre_y(z) - .018, vitre_y(z) + .012, z + s * h / 2 - .003, z + s * h / 2 + .009, joint, .002))
    return O
def flans():
    """les 76 volets, nus : deux demi-volets par case, coins arrondis, encoches des charnières, 1,2 mm d'épaisseur"""
    m = material("volet", (0, 0, 0), .46, 0, Specular_IOR_Level=.42); V_, F = [], []; w, h, r, e, n = C.VOLET_L / 2, C.VOLET_H / 2, .0035, .0026, .0055; g = .0011
    coin = [(r - r * math.cos(t), r - r * math.sin(t)) for t in np.linspace(0, math.pi / 2, 5)]                       # depuis le bord vers le bout
    haut = [(-w + e, g), (-w + e, n), (-w, n)] + [(-w + a, h - b) for a, b in [(c[0], r - (r - c[1])) for c in [(r - r * math.cos(t), r - r * math.sin(t)) for t in np.linspace(0, math.pi / 2, 5)]]]
    haut = haut + [(-x, z) for x, z in haut[::-1]]
    for ra in range(C.RANG):
        for c in range(C.COL):
            x, z = C.cellule(ra, c)
            for s in (1, -1):
                P = haut if s > 0 else [(x_, -z_) for x_, z_ in haut[::-1]]; k = len(V_); q = len(P); V_ += [(x + a, C.TAB_Y, z + b) for a, b in P] + [(x + a, C.TAB_Y + .0012, z + b) for a, b in P]; F += [tuple(range(k, k + q))[::-1], tuple(range(k + q, k + 2 * q))] + [(k + i, k + (i + 1) % q, k + q + (i + 1) % q, k + q + i) for i in range(q)]
    return mesh("volets", V_, F, m)
def tableau():
    """le meuble : cadre d'okoumé en casquette, flancs noirs, fond, baguette entre les rangs, volets nus, ruban de lumière caché. Rend (objets, lumière de la rampe)"""
    O = []; bo = bois("okoume_cadre", "okoume_veneer", .9, (.62, .50, .42), .45); no = material("caisse", (.012, .012, .013), .42); fo = material("fond_noir", (.002, .002, .002), .9); y = C.TAB_Y; x0, x1 = C.TAB_X0 - .010, C.TAB_X0 + C.COL * C.PAS_C + .010; z0, z1 = C.TAB_Z0 - .008, C.TAB_Z0 + C.RANG * C.PAS_R + .008; e = .036
    for a in ((x0 - e, x1 + e, z0 - e, z0), (x0 - e, x0, z0, z1), (x1, x1 + e, z0, z1)): o = boite("cadre", a[0], a[1], y - .024, y + .012, a[2], a[3], bo, .0045); O.append(o)
    for a in ((x0 - .003, x1 + .003, z1 - .0035, z1 + .001), (x0 - .003, x1 + .003, z0 - .001, z0 + .0035), (x0 - .001, x0 + .0035, z0, z1), (x1 - .0035, x1 + .001, z0, z1)): O.append(boite("lisere", a[0], a[1], y - .017, y + .02, a[2], a[3], no, .001))
    O += [boite("caisse", x0 - e + .006, x1 + e - .006, y + .012, y + .118, z0 - e + .004, z1, no, .004), boite("fond", x0, x1, y + .008, y + .011, z0, z1, fo, 0)]
    zm = C.TAB_Z0 + C.PAS_R; O += [boite("baguette", x0, x1, y - .004, y + .006, zm - .0032, zm + .0032, no, .001), flans()]
    # casquette : le haut du cadre avance au-dessus des volets et cache un ruban de lumière ; un filet de laiton sur son bord
    la = material("laiton_brosse", (.60, .42, .19), .30, 1.0); L = V.LAMPE; yl, zl = y - L["dy"], V._source() - Z; ya, z2 = C.CASQUETTE; prof = [(y + .012, z1 - .001), (ya + .006, z2), (ya, z2 + .006), (ya, z2 + .016), (ya + .008, z2 + .024), (y + .120, z2 + .024), (y + .124, z2 + .020), (y + .124, z1 - .001)]; O.append(extrude("casquette", prof, x0 - e, x1 + e, bo, 35)); O.append(boite("filet", x0 - e + .004, x1 + e - .004, ya - .0022, ya + .001, z2 + .0085, z2 + .0135, la, .0008)); O.append(boite("reflecteur", L["x0"], L["x1"], yl - .016, yl + .016, zl + .002, zl + .005, la, .001)); xm = (L["x0"] + L["x1"]) / 2
    l = area((xm, yl, Z + zl), (xm, y, Z + C.TAB_Z0 + .06), L["x1"] - L["x0"], L["watts"], tuple(V.TEINTE), "rampe", 180, L["larg"]); l.visible_camera = l.visible_glossy = False
    return O, l
def pupitre():
    """plan de travail d'okoumé verni, écran éteint incliné, jumelles, carnet fermé, gobelet d'acier"""
    O = []; x0, x1, y0, y1, h = C.PUPITRE; bo = bois("okoume_pupitre", "okoume_veneer", 1.3, (.60, .47, .38), .55, math.pi / 2); no = material("noir_mat", (.014, .014, .016), .5); ve = material("ecran_eteint", (.004, .005, .006), .06, 0, Specular_IOR_Level=.6); ca = material("caoutchouc", (.010, .010, .011), .62); ac = material("inox_brosse", (.55, .56, .57), .30, 1.0)
    O += [boite("plateau", x0, x1, y0, y1, h - .034, h, bo, .009), boite("caisson", x0, x1 - .03, y0 + .10, y1 - .02, 0, h - .034, material("caisson", (.028, .025, .022), .55), .004)]
    # écran éteint : une ardoise noire posée sur un pied bas
    a = math.radians(24); e = box("ecran", (.40, .27, .014), (1.03, 4.56, Z + h + .083), no, .004); e.rotation_euler[0] = a; O.append(e); d = box("dalle", (.384, .254, .002), (1.03, 4.56 - .0075 * math.sin(a), Z + h + .083 + .0075 * math.cos(a)), ve, .0008); d.rotation_euler[0] = a; O.append(d); p = box("pied", (.10, .10, .09), (1.03, 4.60, Z + h + .04), no, .006); O.append(p)
    # jumelles debout sur leurs oculaires
    def tube(x, y): o = revol("tube", [(.001, 0), (.020, 0), (.021, .004), (.021, .020), (.017, .024), (.017, .045), (.026, .060), (.029, .072), (.029, .108), (.031, .114), (.035, .122), (.035, .158), (.033, .160), (.030, .160), (.029, .150), (.001, .149)], ca, 28, 30); o.location = (x, y, Z + h); O.append(o)
    xj, yj, w = .885, 4.155, math.radians(24); dx, dy = .036 * math.cos(w), .036 * math.sin(w); tube(xj - dx, yj - dy); tube(xj + dx, yj + dy); q = box("charniere", (.030, .020, .070), (xj, yj, Z + h + .078), ca, .006); q.rotation_euler[2] = w; O.append(q)
    c = box("carnet", (.150, .215, .016), (1.13, 4.12, Z + h + .008), material("carnet", (.020, .030, .042), .6), .003); c.rotation_euler[2] = math.radians(-13); O.append(c); pg = box("pages", (.146, .211, .011), (1.1315, 4.1195, Z + h + .008), material("pages", (.55, .52, .45), .8), .001); pg.rotation_euler[2] = math.radians(-13); O.append(pg)
    g = revol("gobelet", [(.001, 0), (.030, 0), (.034, .004), (.038, .088), (.0395, .090), (.0385, .092), (.036, .088), (.033, .010), (.001, .009)], ac, 40, 40); g.location = (1.245, 4.33, Z + h); O.append(g); return O
def murs():
    """la pièce fermée derrière nous : elle ne se voit pas, mais elle garde l'ombre et renvoie un peu de chaleur"""
    O = []; mu = material("mur", (.105, .100, .092), .9); pl = bois("plafond_noyer", "smoked_walnut_veneer", 1.4, (.62, .52, .46), .1); so = bois("parquet", "black_walnut_veneer_01", 1.6, (.5, .42, .36), .3); z1 = C.VITRE_Z1; yv = vitre_y(z1)
    O += [boite("sol", -5, 5, -4, 5.2, -.05, 0, so, 0), boite("mur_g", -5.1, -5, -4, 6, 0, 3, mu, 0), boite("mur_d", 5, 5.1, -4, 6, 0, 3, mu, 0), boite("mur_f", -5, 5, -4.1, -4, 0, 3, mu, 0), boite("dalle", -5.1, 5.1, -4.1, 6.4, z1 + .10, z1 + .30, mu, 0)]
    O += [boite("lame%d" % i, -5, 5, y, y + .128, z1 + .004, z1 + .026, pl, .003) for i, y in enumerate(np.arange(.6, yv + .02, .14))]      # plafond à lames
    O += [boite("allege", -5, 5, C.VITRE_Y - .02, C.VITRE_Y + .14, 0, C.VITRE_Z0, mu, 0), boite("tablette", XG - 1.6, 5, C.VITRE_Y - .30, C.VITRE_Y + .02, C.VITRE_Z0 - .030, C.VITRE_Z0 + .002, bois("okoume_tablette", "okoume_veneer", 1.3, (.60, .47, .38), .5, math.pi / 2), .010), boite("jouee_g", -5, XG, C.VITRE_Y - .02, 6, 0, 3, mu, 0), boite("jouee_d", XD, 5, C.VITRE_Y - .02, 6, 0, 3, mu, 0), boite("bandeau", -5, 5, yv - .10, yv + .3, z1 - .002, z1 + .12, pl, .004)]; return O
def salle(gens=True):
    R = {}; murs(); baie(); pupitre(); _, R["rampe"] = tableau()
    if gens:
        from bl_gens import personne, donnees; q = C.LIB + "/col_veilleur.npz"
        if os.path.exists(q): donnees("homme_chemise")["col/v"] = np.load(q)["v"]              # col redressé, dans cette scène seulement (fait par plans/bf_veille_col.py) : celui d'origine faisait une corne sur l'épaule
        R["veilleur"] = personne("homme_chemise", (C.VEILLEUR[0], C.VEILLEUR[1], Z), math.radians(9), lampe=None, teinte=(.42, .55, .74))
    R["fond"] = area((-2.2, -2.6, Z + 2.2), (1.4, 4.2, Z + 1.0), 2.4, 1.0, (.55, .74, 1.0), "fond_salle", 180, 1.4); R["fond"].visible_glossy = False      # la nuit de la pièce derrière nous : juste assez pour voir les plis de la chemise
    return R
