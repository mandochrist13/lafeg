"""jouet_ouvriers.py : trois figurines de bois tourné, jouets de menuisier (à importer après b3d.reset()). Hauteur 64 à 70 mm, pied Ø 25 mm, tête ronde sans visage.
  ouvrier(i, mat=None) → vide (origine au centre du pied, z vers le haut, la figurine regarde vers -y). Le poser : o.location = point du bois, o.rotation_euler.z = vers où elle regarde ; la pencher : rotation_euler.x et .y (elle bascule sur le bord du pied : voir penche())
      i = 0 : casque plus sombre ; 1 : casquette plate ; 2 : tête nue, planchette et feuille sous le bras gauche (à droite pour nous)
      mat : bois du corps (sinon trois bois différents)
      o["tete"] : vide de la tête (elle peut tourner : rotation_euler.z), o["rayon"] : rayon du pied (m), o["haut"] : hauteur (m)
  Deux figurines se touchent quand leurs centres sont à 2 x PIED."""
from jouet_bateau import *
PIED = .0125                                                             # rayon du pied, la partie la plus large (m)


def _bois(nom, teinte, aid="okoume_veneer", vernis=.24, veine=1.7, r=(.20, .40)):
    return bpy.data.materials.get(nom) or cercles_du_tour(bois_jouet(nom, teinte, aid, .45, r, vernis, veine, .26, .42), .7, 1300., .00005)


CORPS = [("corps_rouge", (.300, .118, .058), "okoume_veneer"), ("corps_blond", (.620, .390, .215), "okoume_veneer"), ("corps_brun", (.180, .086, .043), "smoked_walnut_veneer")]
TETES = [("tete_miel", (.430, .215, .108), "okoume_veneer"), ("tete_brune", (.215, .100, .050), "okoume_veneer"), ("tete_acajou", (.330, .140, .070), "okoume_veneer")]
# profils (r, z[, arrondi]) en mm : le pied, une gorge, le manteau, l'épaule, le cou ; chacun sa taille
PROFILS = [
    [(0, 0), (11.7, 0, .7), (12.5, 1.3, .9), (12.5, 3.6, 1.0), (10.9, 4.7, .5), (10.7, 5.4, .3), (11.3, 6.2, .5), (9.9, 16.0, 4.), (9.0, 24.0, 5.), (9.9, 33.0, 5.), (10.3, 37.2, 2.6), (8.2, 41.2, 3.), (4.4, 43.2, 1.4), (4.2, 46.5), (0, 46.5)],
    [(0, 0), (11.8, 0, .7), (12.5, 1.2, .8), (12.5, 3.2, .9), (11.2, 4.3, .5), (11.0, 5.0, .3), (11.6, 5.9, .5), (10.9, 15.0, 4.), (10.1, 22.6, 1.2), (9.7, 23.2, .3), (9.7, 25.4, .3), (10.2, 26.0, .8), (10.7, 32.4, 3.), (8.6, 37.4, 3.4), (4.6, 39.4, 1.4), (4.4, 43.), (0, 43.)],
    [(0, 0), (11.6, 0, .7), (12.5, 1.3, .9), (12.5, 3.9, 1.1), (10.6, 5.1, .5), (10.4, 5.8, .3), (10.9, 6.6, .5), (9.3, 18.0, 5.), (8.5, 27.0, 5.), (9.3, 36.0, 4.), (9.7, 39.6, 2.4), (7.7, 43.6, 3.), (4.2, 45.6, 1.4), (4.0, 49.), (0, 49.)]]
COU = [53.0, 49.4, 55.6]                                                 # hauteur du centre de la tête
RTETE = [9.7, 9.9, 9.4]


def _bras(e, m, la, s, z, x, recul, ecart, graine, L=22.5):
    """un bras tourné, collé contre le manteau, avec son clou de laiton à l'épaule ; s : -1 droite, +1 gauche (à droite pour nous)"""
    v = vide("bras", (s * x * 1e-3, recul * 1e-3, z * 1e-3)); v.parent = e; v.rotation_euler = (math.radians(180 - 13), math.radians(s * ecart), 0)
    tourne_bois("bras", [(0, -2.5), (1.7, -2.2, .8), (2.55, .3, 1.6), (2.35, 7., 3.), (1.95, L - 7., 3.), (1.75, L - 4.6, .8), (2.45, L - 2.2, 1.4), (1.6, L, .8), (0, L + .2)], m, 40, v, graine=graine)
    c = tour("clou_epaule", [(0, -.4), (1.25, -.4, .2), (1.2, .25, .3), (.55, .55, .3), (0, .6)], la, 24, parent=v); c.rotation_euler = (0, math.radians(90), 0) if s > 0 else (0, math.radians(-90), 0); c.location = (s * .00245, 0, .0004); return v


def ouvrier(i, mat=None, nom="ouvrier"):
    i = i % 3; e = vide("%s%d" % (nom, i)); m = mat or _bois(*CORPS[i][:2], aid=CORPS[i][2]); mt = _bois(*TETES[i][:2], aid=TETES[i][2], vernis=.30); la = laiton_vieux("laiton_bateau", patine=.40, r=(.13, .30), taille=.05); sombre = _bois("coiffe_sombre", (.070, .034, .019), "smoked_walnut_veneer", .34, 1.3, (.16, .34)); z = COU[i]; R = RTETE[i]
    tourne_bois("corps", PROFILS[i], m, 128, e, graine=60 + i, seg=8)
    h = vide("tete", (0, 0, z * 1e-3)); h.parent = e; t = np.linspace(-math.pi / 2, math.pi / 2, 33); s = tourne_bois("boule", [(max(0., R * math.cos(a)), R * 1.03 * math.sin(a)) for a in t], mt, 96, h, graine=70 + i, seg=1)
    # ---- une bande peinte à la ceinture, la même main sur les trois, une couleur chacun
    co = [(.300, .034, .020), (.500, .270, .058), (.085, .135, .165)][i]; pb = peinture_use("ceinture%d" % i, co, None, (.42, .22, .11), .5, .9, (.32, .52), .12, 3. + i); q = np.array([p[:2] for p in PROFILS[i]]); f = lambda y: float(np.interp(y, q[4:, 1], q[4:, 0])); a, b = (19.6, 23.2) if i != 1 else (22.9, 25.6); a, b = (a, b) if i != 2 else (22.4, 26.2)
    tour("ceinture", [(0, a), (f(a) + .16, a, .12), (f((a + b) / 2) + .20, (a + b) / 2, .6), (f(b) + .16, b, .12), (0, b)], pb, 96, parent=e)
    # ---- bras
    zb, xb = [(37.0, 9.9), (32.6, 9.9), (39.6, 9.5)][i]
    _bras(e, m, la, -1, zb, xb, -.6, 1.5 if i != 1 else .5, 80 + i); _bras(e, m, la, 1, zb, xb if i != 2 else 13.9, -.6, (1.5, .5, .0)[i], 84 + i)
    if i == 0:                                                           # casque : calotte à bord, une nervure sur le dessus
        c = vide("casque", (0, .0002, .0002)); c.parent = h; c.rotation_euler = (math.radians(5), math.radians(-1.5), 0); a = np.linspace(.10, math.pi / 2, 14); dome = [(11.0 * math.cos(q_), 2.6 + 9.9 * math.sin(q_)) for q_ in a]; dome[-1] = (0, 12.5)
        o = tourne_bois("calotte", [(0, 1.2), (11.9, 1.2, .5), (12.7, 1.6, .6), (12.6, 2.6, .6), (11.5, 3.2, .7)] + dome[1:], sombre, 112, c, graine=90, seg=4); o.scale = (1., 1.06, 1.)
        a = np.linspace(-1.12, 1.12, 25); P = np.stack([0 * a, 11.3 * 1.06 * np.sin(a), 2.6 + 9.85 * np.cos(a)], 1); r = np.interp(np.abs(a), (0, .95, 1.12), (1.15, 1.05, .15)); tige("nervure", P, r, sombre, c, 14)
        for s in (-1, 1): P = np.stack([s * (3.9 + 0 * a), 10.6 * 1.06 * np.sin(a * .93), 2.45 + 9.25 * np.cos(a * .93)], 1); tige("nervure", P, r * .72, sombre, c, 12)
    if i == 1:                                                           # casquette plate : une galette tournée, penchée, et sa visière taillée au couteau
        c = vide("casquette", (0, 0, .0049)); c.parent = h; c.rotation_euler = (math.radians(7), math.radians(3.5), 0); mc = _bois("casquette", (.135, .120, .105), "smoked_walnut_veneer", .06, 1.5, (.42, .40))
        o = tourne_bois("galette", [(0, -1.4), (9.5, -1.4, .3), (9.9, .6, .4), (11.7, 2.0, 1.2), (11.5, 4.3, 1.6), (7.0, 5.9, 4.), (1.6, 6.3, .5), (0, 6.3)], mc, 112, c, graine=91); o.location = (0, -.0009, 0); tour("bouton", [(0, 5.8), (1.5, 5.8), (1.5, 6.7, .5), (0, 7.1)], mc, 24, (0, -.9), parent=c)
        N = [((10.4 * math.sin(w), -9.6 * math.cos(w) - 6.4, 0), (math.sin(w), -math.cos(w), 0)) for w in np.radians((-88, -64, -42, -21, 0, 21, 42, 64, 88))]; v = taille("visiere", ((-15, 15), (-18, -6.), (-.75, .75)), N, mc, .35, 2, 9., 92, c); v.rotation_euler = (math.radians(9), 0, 0); v.location = (0, 0, .0004)
    if i == 2:                                                           # planchette sous le bras : okoumé, une feuille, une pince de laiton
        p = vide("planchette", (.00810, -.00595, .0222)); p.parent = e; p.rotation_euler = (math.radians(-4), 0, math.radians(-25)); mb = _bois("planchette", (.560, .330, .180), "okoume_veneer", .10, 1.6)
        w = tour("rondelle", [(0, -.6), (2.7, -.6, .2), (2.7, 1.75, .2), (0, 1.75)], mt, 32, parent=e); w.rotation_euler = (0, math.radians(90), 0); w.location = (.0096, -.0006, zb * 1e-3)      # une rondelle écarte le bras : la planchette passe entre lui et le manteau
        taille("planche", ((-.6, .6), (-9., 9.), (-11.5, 11.5)), (), mb, .35, 2, graine=93, parent=p, fil_=(0, 0, 1)); pa = bpy.data.materials.get("papier_planchette") or material("papier_planchette", (.74, .70, .61), .85, 0., Specular_IOR_Level=.2)
        u, w = np.meshgrid(np.linspace(-1, 1, 9), np.linspace(-1, 1, 13), indexing="ij"); X = .66 + .05 * u ** 2 + .7 * np.clip(-w - .6, 0, 1) ** 2; V = np.stack([X, u * 7.7, w * 9.8 - .8], -1).reshape(-1, 3) * 1e-3; o = npmesh("feuille_planchette", V, grille(9, 13, False), pa); o.parent = p; gr = material("trait_gris", (.16, .15, .15), .8)
        for k in range(7): l = 12. if k % 3 else 8.; o = box("trait", (.00004, l * 1e-3, .00040), (.00076, (l / 2 - 6.2) * 1e-3, (5.6 - 2.15 * k) * 1e-3), gr); o.parent = p
        box("pince", (.0018, .0066, .0020), (.0010, 0, .0103), la, .0004).parent = p; tige("pince_ressort", [(1.6, -3.0, 11.8), (2.0, 0, 12.2), (1.6, 3.0, 11.8)], .5, la, p, 10)
    e["tete"] = h; e["rayon"] = PIED; e["haut"] = (z + R + (3. if i == 0 else 1.5 if i == 1 else 0.)) * 1e-3; return e


def penche(o, p, lacet=0., axe=0., a=0.):
    """pose la figurine au point p, tournée de `lacet` (degrés), et basculée de `a` degrés dans la direction `axe` (degrés, vue de dessus) : elle tourne autour du bord de son pied, sans jamais entrer dans la table"""
    a = max(-30., min(30., a)); d = math.radians(axe if a >= 0 else axe + 180.); a = math.radians(abs(a)); r = PIED * .94; piv = Vector((math.cos(d) * r, math.sin(d) * r, 0)); T = Matrix.Rotation(a, 3, Vector((-math.sin(d), math.cos(d), 0))); M = T @ Matrix.Rotation(math.radians(lacet), 3, "Z"); o.location = Vector(p) + piv - T @ piv; o.rotation_euler = M.to_euler("XYZ", o.rotation_euler)
