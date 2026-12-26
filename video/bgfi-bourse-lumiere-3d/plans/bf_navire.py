"""Le navire du film (A14 à A17) : porte-conteneurs inventé de 180 m, coque bleu nuit (BLEU_LOGO assombri), bande sauge, nom peint « BGFI HOLDING CORPORATION ».
Repère du navire (m) : x vers l'avant (étrave vers x = 90), y vers bâbord, z au-dessus de la flottaison. On voit le flanc TRIBORD (y < 0) : posé tel quel, il avance vers la droite d'une caméra qui regarde +y.
    N_ = navire("flanc")            # vu de côté à plus de 40 m (A14, A16) ; N_["racine"] : à placer et à tourner
    N_ = navire("loin")             # à plus de 400 m, ou du ciel : volumes simples
    N_ = navire("pont", ouverte=6)  # vu d'en haut (A17) : dix travées de sept conteneurs. Travée `ouverte` (0 = la plus en avant) : cale ouverte, vide et sombre, prête à recevoir les lampes (N_["cale"] : boîte x0, x1, y0, y1, z0, z1), plus la case N_["voisine"] de la travée d'à côté (8 cases sur 70)
Sans Blender (numpy seulement), pour la finition : LAMPES_NOM (positions des petites lampes qui gardent le nom lisible), HUBLOTS, FEUX, TRAVEES, demi(x, z), pont_z(x), textures(). Aucun nom de compagnie, aucun chiffre, pas d'ancre."""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bf_commun as K
AR, AV, BAU, Z_PONT = -90.0, 90.0, 24.0, 10.0
# ---------------------------------------------------------------- formes : demi-largeur de la coque, livet, étrave
def haut(x):
    """altitude du plat-bord : pont principal, montée douce, gaillard"""
    x = np.asarray(x, float); t = np.clip((x - 61.0) / 5.5, 0, 1); t = t * t * (3 - 2 * t); return Z_PONT + .35 + .5 * np.clip(x / 90, 0, 1) ** 2 + 2.35 * t + .75 * np.clip((x - 66) / 24, 0, 1) ** 1.6
def etrave(z): return 81.0 + 9.0 * (np.clip(np.asarray(z, float), 0, 14) / 13.4) ** 1.25
def demi(x, z):
    """demi-largeur (m) de la coque à l'abscisse x et l'altitude z"""
    x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float)); q = np.clip(z, 0, 13) / 13; x0 = 33 + 23 * q; s = np.clip((x - x0) / (etrave(z) - x0), 0, 1); y = BAU / 2 * (1 - s ** 2.35) ** .92; a = np.clip((-58 - x) / 32, 0, 1); return y * (1 - .52 * a ** 2 * np.clip(1 - z / 7.5, 0, 1.4) ** 1.2)
# ---------------------------------------------------------------- le nom, les hublots, les lampes
NOM, CAP_NOM = "BGFI HOLDING CORPORATION", 3.60                                  # hauteur des capitales (m)
NOM_X, NOM_Z = (-4.5, 70.0), 2.75                                                # début et fin du nom, pied des lettres
Z_BANDE = (8.75, 9.35)                                                           # bande sauge
HUB_X = -36.0 + 1.50 * np.arange(12); HUB_Z = np.array((4.10, 2.50)); HUB_R = .43  # deux rangs de douze hublots, rayon du verre
HUBLOTS = np.array([(x, -BAU / 2, z) for z in HUB_Z for x in HUB_X])               # rang du haut puis rang du bas, de l'arrière vers l'avant (de gauche à droite à l'image)
PAYS, PAYS_X, PAYS_Z, CAP_PAYS = "Souscripteurs de 24 pays", -27.75, 5.78, 0.906      # en une ligne, un peu moins large que les rangs de hublots : centre, pied des lettres, hauteur du 2
N_LAMPES, AVANCEE = 20, 1.85                                                     # petites lampes au-dessus du nom, au bout de cols de cygne
def lampes_nom():
    x = np.linspace(NOM_X[0] + 1.2, NOM_X[1] - 1.2, N_LAMPES); z = np.full(N_LAMPES, 9.75); return np.stack([x, -demi(x, 9.0) - AVANCEE, z], -1)
LAMPES_NOM = lampes_nom()
# ---------------------------------------------------------------- pont : dix travées de sept conteneurs
LC, WC, HC = 12.19, 2.438, 2.591; PAS_X, PAS_Y = 13.25, 2.52
TRAVEES = np.array([53.5 - PAS_X * i for i in range(10)])                          # centre de chaque travée, 0 = la plus en avant
RANGS = PAS_Y * (np.arange(7) - 3.0); Z_CONT = Z_PONT + 1.55                       # dessus des panneaux de cale
PILES = np.array([[1, 2, 2, 2, 2, 2, 1], [2, 2, 2, 2, 2, 2, 2], [2, 3, 2, 3, 3, 2, 2], [3, 3, 3, 3, 3, 3, 3], [3, 2, 3, 3, 3, 3, 2], [3, 3, 3, 3, 2, 3, 3], [2, 3, 3, 3, 3, 3, 3], [3, 3, 3, 3, 3, 3, 2], [3, 3, 2, 3, 3, 3, 3], [2, 3, 3, 3, 3, 2, 2]])
FEUX = {"tribord": ((-75.0, -13.6, 27.0), np.array((.03, 1.0, .42)) * 14.0, .10), "mat_av": ((84.0, 0, 24.5), np.array((1.0, .97, .90)) * 40.0, .10), "mat_ar": ((-78.0, 0, 38.0), np.array((1.0, .97, .90)) * 40.0, .10)}
T_ = K.LIB + "/bf/"
def textures(force=False):
    """masques peints (PIL) : le nom et « 24 pays », lib/bf/navire_nom.png et navire_pays.png. Rend {nom: (chemin, x0, x1, z0, z1)} en mètres sur le flanc"""
    O = {}
    for cle, txt, pol, cap, ref, x0, x1, z, px in (("nom", NOM, K.LATO_G, CAP_NOM, "H", NOM_X[0] - 1.5, NOM_X[1] + 1.5, NOM_Z, 100), ("pays", PAYS, K.TENOR, CAP_PAYS, "2", PAYS_X - 8.4, PAYS_X + 8.4, PAYS_Z, 420)):
        z0, z1 = z - cap * .55, z + cap * 1.45; p = T_ + "navire_%s.png" % cle; O[cle] = (p, x0, x1, z0, z1)
        if os.path.exists(p) and not force: continue
        from PIL import Image, ImageDraw, ImageFont                                  # absent de Blender : lancer une fois « venv/bin/python plans/bf_navire.py » après avoir changé un texte
        W, H = int((x1 - x0) * px), int((z1 - z0) * px); F = ImageFont.truetype(pol, 1000); b = F.getbbox(ref); F = ImageFont.truetype(pol, int(round(1000 * cap * px / (b[3] - b[1])))); im = Image.new("L", (W, H), 0); d = ImageDraw.Draw(im); lg = [F.getlength(txt[:i + 1]) - F.getlength(txt[:i]) for i in range(len(txt))]; dispo = ((NOM_X[1] - NOM_X[0]) if cle == "nom" else sum(lg) / px * 1.03) * px; tr = (dispo - sum(lg)) / (len(txt) - 1); x = (W - dispo) / 2; y = H - (z - z0) * px
        for c, l in zip(txt, lg): d.text((x, y), c, font=F, fill=255, anchor="ls"); x += l + tr
        im.save(p)
    return O
try: import bpy
except ImportError: bpy = None
if bpy:
    from bf_phare import *
    _c = {}
    def _masque(t, x, z, inf):
        """masque peint projeté de côté (x, z du navire)"""
        p, x0, x1, z0, z1 = inf; v = noeud(t, "ShaderNodeCombineXYZ", {0: M_(t, "DIVIDE", M_(t, "SUBTRACT", x, x0), x1 - x0), 1: M_(t, "DIVIDE", M_(t, "SUBTRACT", z, z0), z1 - z0)}).outputs[0]; n = noeud(t, "ShaderNodeTexImage", {0: v}, extension="CLIP", interpolation="Cubic"); n.image = bpy.data.images.load(p, check_existing=True); n.image.colorspace_settings.name = "Non-Color"; return n.outputs[0]
    BLEU_COQUE = tuple(np.array(K.BLEU_LOGO) * (.42, .40, .50)); SAUGE = tuple(np.array(K.SAUGE_LOGO) * .80); CREME = (.80, .80, .76)
    def matiere_coque(nom=True, pays=True, fin=1.0):
        """peinture de coque : tôles soudées, un peu gondolées entre les membrures, coulures sous les dalots, flottaison sombre, bande sauge, textes peints. fin : force des petits détails (1 = vu à 25 m)"""
        m = material("coque_navire", BLEU_COQUE, .40, 0, Specular_IOR_Level=.5); t = m.node_tree; p = principled(m); o = noeud(t, "ShaderNodeTexCoord").outputs["Object"]; s = noeud(t, "ShaderNodeSeparateXYZ", {0: o}); x, y, z = s.outputs; T = textures()
        g = noeud(t, "ShaderNodeNewGeometry"); nx = noeud(t, "ShaderNodeSeparateXYZ", {0: g.outputs["Normal"]}); flanc = M_(t, "GREATER_THAN", M_(t, "ABSOLUTE", nx.outputs[1]), .25); tribord = M_(t, "LESS_THAN", y, 0.0)
        # tôles : 9,6 m x 2,4 m, en quinconce ; joints soudés ; teinte qui varie un peu d'une tôle à l'autre
        rz = M_(t, "DIVIDE", z, 2.4); lz = M_(t, "FLOOR", rz); rx = M_(t, "MULTIPLY_ADD", lz, .37, M_(t, "DIVIDE", x, 9.6)); lx = M_(t, "FLOOR", rx); w = noeud(t, "ShaderNodeTexWhiteNoise", {"Vector": noeud(t, "ShaderNodeCombineXYZ", {0: lx, 1: lz}).outputs[0]}, noise_dimensions="2D").outputs["Value"]
        dj = lambda r, pas: M_(t, "MULTIPLY", M_(t, "MINIMUM", M_(t, "FRACT", r), M_(t, "SUBTRACT", 1.0, M_(t, "FRACT", r))), pas); jx, jz = dj(rx, 9.6), dj(rz, 2.4); joint = M_(t, "MINIMUM", pas_(t, jx, .010, .045), pas_(t, jz, .010, .045))
        n1 = bruit(t, o, .23, 6.0, .60); n2 = bruit(t, noeud(t, "ShaderNodeCombineXYZ", {0: M_(t, "MULTIPLY", x, 2.3), 1: y, 2: M_(t, "MULTIPLY", z, .16)}).outputs[0], 1.0, 5.0, .62); n3 = bruit(t, noeud(t, "ShaderNodeCombineXYZ", {0: M_(t, "MULTIPLY", x, .55), 1: y, 2: M_(t, "MULTIPLY", z, 3.0)}).outputs[0], 1.0, 5.0, .65); n4 = bruit(t, o, 7.0, 5.0, .6)
        c = fois(t, BLEU_COQUE, M_(t, "MULTIPLY_ADD", w, .16, .92)); c = fois(t, c, M_(t, "MULTIPLY_ADD", n1, .70, .66)); c = fois(t, c, M_(t, "MULTIPLY_ADD", pas_(t, n2, .46, .74), .55, .88)); c = fois(t, c, M_(t, "MULTIPLY_ADD", joint, .22, .78))
        # éraflures claires des remorqueurs et des défenses, à mi-hauteur
        er = M_(t, "MULTIPLY", pas_(t, n3, .60, .72), M_(t, "MULTIPLY", pas_(t, z, 1.2, 2.2), M_(t, "SUBTRACT", 1.0, pas_(t, z, 3.6, 6.0)))); c = melange(t, M_(t, "MULTIPLY", er, .30), c, (.060, .085, .115))
        bande = M_(t, "MULTIPLY", M_(t, "GREATER_THAN", z, Z_BANDE[0]), M_(t, "LESS_THAN", z, Z_BANDE[1])); c = melange(t, bande, c, fois(t, SAUGE, M_(t, "MULTIPLY_ADD", n1, .5, .70)))
        us = M_(t, "MULTIPLY_ADD", pas_(t, n4, .30, .52), .16, .84)                 # peinture blanche un peu usée
        if nom: c = melange(t, M_(t, "MULTIPLY", M_(t, "MULTIPLY", _masque(t, x, z, T["nom"]), flanc), M_(t, "MULTIPLY", tribord, .97)), c, fois(t, fois(t, CREME, us), M_(t, "MULTIPLY_ADD", n2, .30, .82)))
        if pays: c = melange(t, M_(t, "MULTIPLY", M_(t, "MULTIPLY", _masque(t, x, z, T["pays"]), flanc), M_(t, "MULTIPLY", tribord, .97)), c, fois(t, fois(t, CREME, us), M_(t, "MULTIPLY_ADD", n2, .22, .86)))
        # rouille : dalots tous les 13 m sous le livet, coulures qui descendent, et piqûres le long des joints
        dx = M_(t, "MULTIPLY", M_(t, "SUBTRACT", M_(t, "FRACT", M_(t, "DIVIDE", M_(t, "ADD", x, 3.1), 13.25)), .5), 13.25); lar = M_(t, "MULTIPLY_ADD", M_(t, "SUBTRACT", 9.3, z), .035, .07); co = M_(t, "MULTIPLY", M_(t, "SUBTRACT", 1.0, pas_(t, M_(t, "ABSOLUTE", M_(t, "MULTIPLY_ADD", n2, .5, M_(t, "SUBTRACT", dx, .25))), 0.0, lar)), M_(t, "MULTIPLY", pas_(t, z, 3.0, 9.0), M_(t, "LESS_THAN", z, 9.32))); c = melange(t, M_(t, "MULTIPLY", M_(t, "MULTIPLY", co, pas_(t, n2, .30, .62)), .55), c, (.085, .042, .022))
        pi = M_(t, "MULTIPLY", M_(t, "SUBTRACT", 1.0, joint), pas_(t, n4, .55, .66)); c = melange(t, M_(t, "MULTIPLY", pi, .5 * fin), c, (.095, .045, .022))
        # flottaison : peinture sombre, liseré de sel et d'algue
        ln = M_(t, "MULTIPLY_ADD", n3, .22, M_(t, "SUBTRACT", z, .11)); bas = M_(t, "SUBTRACT", 1.0, pas_(t, z, .98, 1.02)); c = melange(t, bas, c, fois(t, (.017, .019, .022), M_(t, "MULTIPLY_ADD", n1, 1.1, .45))); alg = M_(t, "SUBTRACT", 1.0, pas_(t, ln, .18, .50)); c = melange(t, M_(t, "MULTIPLY", alg, .8), c, (.018, .026, .017)); t.links.new(c, p.inputs["Base Color"])
        r = M_(t, "MULTIPLY_ADD", n1, .22, .27); r = M_(t, "MULTIPLY_ADD", co, .25, r, True); r = M_(t, "MULTIPLY_ADD", alg, -.12, r, True); t.links.new(r, p.inputs["Roughness"])
        # relief : tôle gondolée entre membrures (80 cm) et lisses (2,4 m), cordons de soudure
        mb = M_(t, "MULTIPLY", M_(t, "ABSOLUTE", M_(t, "SINE", M_(t, "MULTIPLY", x, math.pi / .80))), M_(t, "ABSOLUTE", M_(t, "SINE", M_(t, "MULTIPLY", z, math.pi / 2.4)))); go = M_(t, "MULTIPLY", mb, M_(t, "MULTIPLY_ADD", n1, .012, -.001)); so = M_(t, "MULTIPLY", M_(t, "SUBTRACT", 1.0, joint), .0045); gr = M_(t, "MULTIPLY", n4, .0016 * fin); on = M_(t, "MULTIPLY", bruit(t, o, .42, 2.0), .030)
        t.links.new(noeud(t, "ShaderNodeBump", {"Height": M_(t, "ADD", M_(t, "ADD", go, so), M_(t, "ADD", gr, on)), "Strength": 1.0, "Distance": 1.0}).outputs[0], p.inputs["Normal"]); return m
    TEINTES = [(.020, .060, .105), (.028, .085, .140), (.012, .030, .060), (.26, .29, .19), (.16, .19, .12), (.36, .37, .35), (.20, .22, .23), (.075, .090, .105), (.44, .43, .38), (.055, .110, .120), (.105, .050, .034), (.030, .046, .075), (.33, .35, .25), (.018, .052, .085)]
    def matiere_conteneur():
        """tôle ondulée peinte ; une teinte par conteneur (tirage par instance), salissures, un peu de rouille"""
        if "cont" in _c and _c["cont"].name in bpy.data.materials: return _c["cont"]
        m = material("conteneur", (.1, .1, .1), .52, 0, Specular_IOR_Level=.4); t = m.node_tree; p = principled(m); o = noeud(t, "ShaderNodeTexCoord").outputs["Object"]; s = noeud(t, "ShaderNodeSeparateXYZ", {0: o}); x, y, z = s.outputs; oi = noeud(t, "ShaderNodeObjectInfo"); al = oi.outputs["Random"]
        cr = noeud(t, "ShaderNodeValToRGB", {0: al}); e = cr.color_ramp; e.interpolation = "CONSTANT"; n = len(TEINTES)
        for i in range(n): q = e.elements[i] if i < 2 else e.elements.new(i / n); q.position = i / n
        for i, q in enumerate(sorted(e.elements, key=lambda q: q.position)): q.color = (*TEINTES[i], 1)
        dec = noeud(t, "ShaderNodeVectorMath", {0: o, 1: noeud(t, "ShaderNodeCombineXYZ", {0: M_(t, "MULTIPLY", al, 91.0), 1: M_(t, "MULTIPLY", al, 37.0)}).outputs[0]}, operation="ADD").outputs[0]; sv = noeud(t, "ShaderNodeSeparateXYZ", {0: dec}); n1 = bruit(t, dec, .8, 5.0, .62); n2 = bruit(t, noeud(t, "ShaderNodeCombineXYZ", {0: M_(t, "MULTIPLY", sv.outputs[0], 3.0), 1: M_(t, "MULTIPLY", sv.outputs[1], 3.0), 2: M_(t, "MULTIPLY", z, .35)}).outputs[0], 1.0, 4.0, .6)
        c = fois(t, cr.outputs[0], M_(t, "MULTIPLY_ADD", n1, .55, .70)); c = fois(t, c, M_(t, "MULTIPLY_ADD", pas_(t, n2, .45, .72), -.30, 1.06)); c = melange(t, M_(t, "MULTIPLY", pas_(t, n1, .66, .74), .55), c, (.10, .046, .022)); g = noeud(t, "ShaderNodeNewGeometry"); nn = noeud(t, "ShaderNodeSeparateXYZ", {0: noeud(t, "ShaderNodeTexCoord").outputs["Normal"]}); dessus = M_(t, "GREATER_THAN", nn.outputs[2], .6); c = melange(t, M_(t, "MULTIPLY", dessus, .42), c, (.20, .205, .20)); t.links.new(c, p.inputs["Base Color"])
        cote = M_(t, "GREATER_THAN", M_(t, "ABSOLUTE", nn.outputs[1]), .6); on = lambda v, pas: M_(t, "SMOOTH_MIN", M_(t, "SMOOTH_MAX", M_(t, "MULTIPLY", M_(t, "SINE", M_(t, "MULTIPLY", v, math.tau / pas)), 1.7), -1.0, .3), 1.0, .3)
        dans = M_(t, "MULTIPLY", M_(t, "LESS_THAN", M_(t, "ABSOLUTE", x), LC / 2 - .17), M_(t, "LESS_THAN", M_(t, "ABSOLUTE", M_(t, "SUBTRACT", z, HC / 2)), HC / 2 - .16)); h = M_(t, "MULTIPLY", M_(t, "MULTIPLY", on(x, .278), .018), M_(t, "ADD", M_(t, "MULTIPLY", cote, dans), M_(t, "MULTIPLY", dessus, .45))); t.links.new(noeud(t, "ShaderNodeBump", {"Height": h, "Strength": 1.0, "Distance": 1.0}).outputs[0], p.inputs["Normal"]); t.links.new(M_(t, "MULTIPLY_ADD", n1, .25, .38), p.inputs["Roughness"]); _c["cont"] = m; return m
    def _boites(nom, B_, m, biseau=0.0):
        """un seul maillage de boîtes : [(x0, x1, y0, y1, z0, z1), …]"""
        V, F = [], []
        for x0, x1, y0, y1, z0, z1 in B_: k = len(V); V += [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]; F += [tuple(k + i for i in f) for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))]
        o = mesh(nom, V, F, m)
        if biseau: q = o.modifiers.new("b", "BEVEL"); q.width, q.segments, q.limit_method = biseau, 2, "ANGLE"
        return o
    def conteneur(detail=True):
        """un conteneur de 40 pieds, origine au milieu du dessous : panneaux en retrait, cadre, coins ISO, portes à crémones côté arrière"""
        a, b, h = LC / 2, WC / 2, HC; m = matiere_conteneur(); B_ = [(-a + .05, a - .05, -b + .035, b - .035, .13, h - .04)]
        if detail:
            for sy in (-1, 1): B_ += [(-a, a, sy * b - (.09 if sy > 0 else 0), sy * b + (.09 if sy < 0 else 0), 0, .16), (-a, a, sy * b - (.07 if sy > 0 else 0), sy * b + (.07 if sy < 0 else 0), h - .10, h)]
            for sx in (-1, 1):
                for sy in (-1, 1): X, Y = sorted((sx * a, sx * (a - .16))), sorted((sy * b, sy * (b - .15))); B_.append((*X, *Y, 0, h))
                X = sorted((sx * a, sx * (a - .10))); B_ += [(*X, -b, b, 0, .16), (*X, -b, b, h - .11, h)]
            for y in (-.86, -.38, .38, .86): B_.append((-a - .015, -a + .05, y - .02, y + .02, .10, h - .10))
        return _boites("conteneur", B_, m)
    def coque(m, n=220):
        """bordé en une seule nappe, tableau arrière, pont"""
        U = np.concatenate([np.linspace(AR, 20, 45), np.linspace(20, 90, n - 45)[1:]]); Z = np.r_[-2.0, -1.0, -.3, .3, .98, 1.02, 1.8, 2.8, 3.8, 4.8, 5.8, 6.8, 7.8, Z_BANDE[0], Z_BANDE[1]]; nz = len(Z) + 7; G = []
        for x in U:
            zh = float(haut(x)); z = np.r_[Z, np.linspace(Z_BANDE[1], zh, 8)[1:]]; xs = etrave(z); xx = np.minimum(x, xs); G.append(np.stack([xx, -demi(xx, z), z], -1))
        G = np.array(G); nx = len(U); V = np.concatenate([G.reshape(-1, 3), (G * (1, -1, 1)).reshape(-1, 3)]); F = []
        for k in (0, 1):
            for i in range(nx - 1):
                for j in range(nz - 1): a = k * nx * nz + i * nz + j; q = (a, a + nz, a + nz + 1, a + 1); F.append(q if k == 0 else q[::-1])
        F.append(tuple([j for j in range(nz)] + [nx * nz + j for j in range(nz)][::-1])); o = mesh("coque", V, F, m); lisse(o, 35); return o
    def pont(m, avec_trou=None):
        """pont principal (z = 10) et gaillard (z = 12,6)"""
        O = []; xs = np.linspace(AR + .05, 66, 90); y = demi(xs, Z_PONT) - .10; V = np.concatenate([np.stack([xs, -y, np.full(90, Z_PONT)], -1), np.stack([xs, y, np.full(90, Z_PONT)], -1)]); O.append(mesh("pont", V, [(i, i + 1, 90 + i + 1, 90 + i) for i in range(89)], m))
        xs = np.linspace(65.8, 89.2, 40); z = 12.25; y = np.maximum(demi(np.minimum(xs, etrave(z) - .05), z) - .10, .02); V = np.concatenate([np.stack([xs, -y, np.full(40, z)], -1), np.stack([xs, y, np.full(40, z)], -1)]); O.append(mesh("gaillard", V, [(i, i + 1, 40 + i + 1, 40 + i) for i in range(39)], m)); yb = float(demi(65.8, 11)) - .1; O.append(mesh("fronteau", [(65.8, -yb, Z_PONT), (65.8, yb, Z_PONT), (65.8, yb, z), (65.8, -yb, z)], [(0, 3, 2, 1)], m)); return O
    def navire(res="flanc", nom=True, pays=True, hublots=True, lampes=True, ouverte=None, voisine=None, piles=None, watts=60.0, graine=11):
        """res : flanc | loin | pont. ouverte : travée ouverte (cale vide) ; voisine : (travée, rang) d'un conteneur en moins, dont la case est aussi ouverte. lampes : les petites lampes au-dessus du nom (vraies lumières, visible_glossy = False). Rend un dictionnaire"""
        rng = np.random.default_rng(graine); r = link(bpy.data.objects.new("navire", None)); O = []; add = lambda o: (O.append(o), o)[1]; P_ = np.array(PILES if piles is None else piles); fin = res != "loin"
        acier = material("acier_pont", (.105, .125, .125), .70); sauge = material("sauge_navire", tuple(np.array(K.SAUGE_LOGO) * .55), .60); blanc = material("blanc_navire", (.70, .71, .69), .50); noir = material("vitre_navire", (.010, .013, .018), .12); t = acier.node_tree; p = principled(acier); g = bruit(t, noeud(t, "ShaderNodeTexCoord").outputs["Object"], .7, 6.0, .62); t.links.new(fois(t, (.105, .125, .125), M_(t, "MULTIPLY_ADD", g, .9, .50)), p.inputs["Base Color"])
        t = blanc.node_tree; p = principled(blanc); o_ = noeud(t, "ShaderNodeTexCoord").outputs["Object"]; s_ = noeud(t, "ShaderNodeSeparateXYZ", {0: o_}); g = bruit(t, noeud(t, "ShaderNodeCombineXYZ", {0: M_(t, "MULTIPLY", s_.outputs[0], 1.6), 1: M_(t, "MULTIPLY", s_.outputs[1], 1.6), 2: M_(t, "MULTIPLY", s_.outputs[2], .2)}).outputs[0], 1.0, 5.0, .6); t.links.new(fois(t, (.70, .71, .69), M_(t, "MULTIPLY_ADD", g, .45, .68)), p.inputs["Base Color"])
        add(coque(matiere_coque(nom, pays and res != "loin", 1.0 if fin else .3), 220 if fin else 60)); [add(o) for o in pont(acier)]
        # hiloires et panneaux de cale, sept par travée
        cale = None; trous = set()
        if ouverte is not None: trous |= {(ouverte, j) for j in range(7)}; v = voisine or (ouverte + 1 if ouverte < 9 else ouverte - 1, 0); trous.add(tuple(v)); voisine = tuple(v); x = TRAVEES[ouverte]; cale = (x - LC / 2, x + LC / 2, RANGS[0] - WC / 2, RANGS[-1] + WC / 2, 1.5, Z_CONT)
        S = []; W = RANGS[-1] + PAS_Y / 2 + .12
        for i, x in enumerate(TRAVEES):
            S += [(x - LC / 2 - .32, x + LC / 2 + .32, -W - .16, -W, Z_PONT, Z_CONT - .12), (x - LC / 2 - .32, x + LC / 2 + .32, W, W + .16, Z_PONT, Z_CONT - .12), (x - LC / 2 - .32, x - LC / 2 - .16, -W, W, Z_PONT, Z_CONT - .12), (x + LC / 2 + .16, x + LC / 2 + .32, -W, W, Z_PONT, Z_CONT - .12)]
            for j in range(7):
                if (i, j) not in trous: S.append((x - LC / 2 - .14, x + LC / 2 + .14, RANGS[j] - PAS_Y / 2 + .02, RANGS[j] + PAS_Y / 2 - .02, Z_CONT - .34, Z_CONT - .02))
        add(_boites("hiloires", S, sauge, .03 if fin else 0))
        # conteneurs : un seul maillage, posé des centaines de fois, chacun légèrement décalé
        c = conteneur(fin); bpy.context.scene.collection.objects.unlink(c); col = collection("cont_%d" % id(c), [c]); n = 0; dessus, vus = [], []
        for i, x in enumerate(TRAVEES):
            for j, y in enumerate(RANGS):
                if (i, j) in trous: continue
                for k in range(int(P_[i, j])):
                    if res == "flanc" and k < P_[i, j] - 1 and 0 < j < 6:                    # caché de partout, sauf dans la travée où il manque une pile : là on les ajoute plus bas
                        if voisine and i == voisine[0]: vus.append((x, y, k))
                        continue
                    e = instance(col, (x + rng.normal(0, .015), y + rng.normal(0, .008), Z_CONT + k * (HC + .012)), math.pi * (rng.random() < .3), 1.0, "cont"); e.parent = r; n += 1
                dessus.append((x, y, Z_CONT + P_[i, j] * (HC + .012)))
        g2 = np.random.default_rng(graine + 1)                                              # créés après les autres, avec leur nom et leur tirage à eux : aucun autre conteneur ne change de teinte ni de place (la teinte vient du nom : « cont_be » donne des bleus, des gris et des sauges)
        for x, y, k in vus: e = instance(col, (x + g2.normal(0, .015), y + g2.normal(0, .008), Z_CONT + k * (HC + .012)), math.pi * (g2.random() < .3), 1.0, "cont_be"); e.parent = r; n += 1
        # passerelles d'arrimage entre les travées
        T, B2 = [], []; xs = [TRAVEES[0] + PAS_X / 2] + [(a + b) / 2 for a, b in zip(TRAVEES, TRAVEES[1:])] + [TRAVEES[-1] - PAS_X / 2]
        for x in xs if fin else []:
            for z in (Z_CONT + HC + .05,): B2.append((x - .36, x + .36, -W - 1.0, W + 1.0, z - .10, z)); T += [((x + s, -W - 1.0, z + h), (x + s, W + 1.0, z + h), .022) for s in (-.36, .36) for h in (.55, 1.05)]
            for y in (-W - .85, W + .85): T += [((x - .30, y, Z_PONT), (x - .30, y, Z_CONT + HC + 1.05), .075), ((x + .30, y, Z_PONT), (x + .30, y, Z_CONT + HC + 1.05), .075), ((x - .30, y, Z_PONT + .2), (x + .30, y, Z_CONT + HC - .1), .035), ((x + .30, y, Z_PONT + .2), (x - .30, y, Z_CONT + HC - .1), .035)] + [((x - .30, y, z), (x + .30, y, z), .025) for z in np.arange(Z_PONT + .4, Z_CONT + HC, .42)]
            for y in RANGS[:-1] + PAS_Y / 2: T.append(((x, y, Z_PONT + .5), (x, y, Z_CONT + HC), .06))
        if fin: add(_boites("passerelles", B2, sauge)); add(tubes("montants_arrimage", T, sauge, 6))
        # filière, plat-bord, matériel du pont
        if fin:
            T = []; xs = np.arange(-84, 62.1, 1.9)
            for s in (-1, 1): Q = np.stack([xs, s * (demi(xs, Z_PONT) - .16), haut(xs)], -1); T += [(a, a + (0, 0, 1.02), .026) for a in Q] + [(a + (0, 0, h), b + (0, 0, h), .024 if h > .9 else .016) for h in (.36, .70, 1.02) for a, b in zip(Q, Q[1:])]
            add(tubes("filiere", T, blanc, 5)); xs = np.r_[np.linspace(AR, 60, 60), np.linspace(60, 89.6, 60)[1:]]; T = []
            for s in (-1, 1): z = haut(xs); Q = np.stack([xs, s * demi(xs, z), z], -1); T += [(a, b, .085) for a, b in zip(Q, Q[1:])]
            add(tubes("plat_bord", T, blanc, 8))
            S = [(68, 70.4, y - 1.1, y + 1.1, 12.25, 13.4) for y in (-4.2, 4.2)] + [(73.5, 75.4, -1.2, 1.2, 12.25, 13.6)] + [(x, x + 1.0, s * 11.0 - .35, s * 11.0 + .35, Z_PONT, Z_PONT + .9) for x in np.arange(-60, 60, 13.25) for s in (-1, 1)]; add(_boites("materiel", S, acier, .05)); add(tubes("mat_avant", [((84.0, 0, 12.2), (84.0, 0, 24.2), .16), ((84.0, 0, 20.0), (81.0, 0, 12.3), .07), ((84, -1.2, 22.2), (84, 1.2, 22.2), .05)], blanc, 8))
            for x, y in ((77.5, -5.2), (77.5, 5.2), (71.5, -8.6), (71.5, 8.6), (80.8, -3.6), (80.8, 3.6)): b = add(revol("bitte", [(.34, 0), (.34, .06), (.20, .10), (.20, .62), (.27, .70), (.01, .74)], acier, 14, 40)); b.location = (x, y, 12.25)
        # château arrière : cinq ponts, passerelle vitrée à ailerons, cheminée, mâts
        X0, X1 = -87.0, -74.6; ch = [(X0, X1, -9.6, 9.6, Z_PONT, Z_PONT + 14.4)]; add(_boites("chateau", ch, blanc, .06)); add(_boites("passerelle", [(-83.5, -73.8, -13.8, 13.8, Z_PONT + 14.4, Z_PONT + 14.75), (-82.5, -74.2, -9.0, 9.0, Z_PONT + 14.75, Z_PONT + 15.65), (-82.7, -73.9, -9.3, 9.3, Z_PONT + 17.05, Z_PONT + 17.5), (-81.9, -74.9, -8.6, 8.6, Z_PONT + 15.65, Z_PONT + 17.05)], blanc, .05)); add(_boites("vitres_passerelle", [(-82.0, -74.8, -8.7, 8.7, Z_PONT + 15.7, Z_PONT + 17.0)], noir))
        F_ = []; al = []
        for k in range(5):
            z = Z_PONT + 1.1 + k * 2.8
            for x in np.arange(-86.0, -75.2, 1.75): F_ += [(x, x + .85, s * 9.6 - .02, s * 9.6 + .02, z, z + .95) for s in (-1, 1)]
            for y in np.arange(-8.4, 8.5, 1.68): F_.append((X1 - .02, X1 + .02, y - .42, y + .42, z, z + .95))
        F_ = np.array(F_); lum = rng.random(len(F_)) < .34; add(_boites("fenetres_noires", F_[~lum], noir)); al = add(_boites("fenetres_allumees", F_[lum], emis("fenetre_navire", (1.0, .66, .34), 2.2)))
        if fin: T = [((x_, s * 9.9, z + h), (y_, s * 9.9, z + h), .02) for s in (-1, 1) for k in range(1, 6) for z in (Z_PONT + k * 2.8,) for h in (.5, 1.0) for x_, y_ in ((X0, X1),)]; add(tubes("gardes_chateau", T, blanc, 5)); add(_boites("coursives", [(X0 - .3, X1 + .3, s * 9.6, s * 10.6, Z_PONT + k * 2.8 - .10, Z_PONT + k * 2.8) if s > 0 else (X0 - .3, X1 + .3, -10.6, -9.6, Z_PONT + k * 2.8 - .10, Z_PONT + k * 2.8) for s in (-1, 1) for k in range(1, 6)], blanc))
        add(_boites("cheminee", [(-86.6, -83.2, -2.6, 2.6, Z_PONT + 14.4, Z_PONT + 21.0)], material("cheminee", tuple(np.array(K.BLEU_LOGO) * .7), .5), .4)); add(_boites("cheminee_bande", [(-86.62, -83.18, -2.62, 2.62, Z_PONT + 17.6, Z_PONT + 19.2)], material("cheminee_sauge", SAUGE, .5), .4)); add(tubes("mats", [((-78.0, 0, Z_PONT + 17.5), (-78.0, 0, Z_PONT + 27.6), .18), ((-78.0, -2.6, Z_PONT + 22.5), (-78.0, 2.6, Z_PONT + 22.5), .07), ((-78.0, -1.8, Z_PONT + 24.5), (-78.0, 1.8, Z_PONT + 24.5), .09)], blanc, 8))
        # vingt-quatre hublots (version vue de loin : cercle d'acier et verre sombre)
        if hublots and res == "flanc":
            an, ve = [], []
            for x, y, z in HUBLOTS: q = revol("cercle", [(HUB_R, -.02), (HUB_R, .05), (HUB_R + .09, .05), (HUB_R + .11, .0)], blanc, 28, 40); v = revol("verre", [(.001, .012), (HUB_R, .012)], noir, 28); [(o.data.transform(Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.pi / 2, 4, "X")), add(o)) for o in (q, v)]
        # petites lampes au-dessus du nom : col de cygne, capot, lumière rasante vers le bas
        L = []
        if lampes and nom:
            T = []; lm = emis("lampe_nom", (1.0, .62, .28), 30.0); cap_ = mat("sombre")
            for x, y, z in LAMPES_NOM:
                yl = -float(demi(x, 9.6)); zl = float(haut(x)); T += [((x, yl + .05, zl - .1), (x, yl - .25, zl + .32), .03), ((x, yl - .25, zl + .32), (x, y + .10, zl + .22), .03), ((x, y + .10, zl + .22), (x, y, z + .10), .03)]; o = add(revol("capot", [(.045, .13), (.10, .10), (.15, .0), (.145, .0), (.095, .09)], cap_, 14, 40)); o.location = (x, y, z); b = add(revol("ampoule", [(.001, .015), (.10, .02)], lm, 12)); b.location = (x, y, z); b.visible_glossy = False; b.visible_diffuse = False
                l = lampe("SPOT", (x, y, z - .01), watts, (1.0, .66, .34), "nom_l", .08, vers=(x, -float(demi(x, NOM_Z)), NOM_Z - .3), cone=88, fondu=1.0); add(l); L.append(l)
            add(tubes("cols_de_cygne", T, cap_, 6))
        for o in O: o.parent = r
        return dict(racine=r, objets=O, lampes=L, cale=cale, voisine=voisine, dessus=np.array(dessus), n=n)
if __name__ == "__main__" and not bpy: print(textures(True)); print(LAMPES_NOM[:3], TRAVEES)
