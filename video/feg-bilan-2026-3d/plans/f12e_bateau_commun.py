"""f12e_bateau_commun.py : instants, trajet du cargo et mer de copeaux de f12e_bateau. À importer après b3d.reset() (sauf les constantes, lues aussi par la finition : importer f12e_bateau_temps).
Coordonnées de l'ancre OE (f04_commun) : x vers la droite, y vers le fond, z = 0 sur le bois. Images comptées à 24 par seconde : image = secondes x 24."""
from f12e_bateau_temps import *
from jouet_bateau import *


# ------------------------------------------------------------------ trajet
def vitesse(f):
    """vitesse du cargo, 1 au départ ; après le choc elle retombe doucement (ce que sentent encore les copeaux)"""
    if f <= CHOC: t = (CHOC - f) / (CHOC - 1.); return (ELAN + 1.7 * (1 - ELAN) * max(t, 0.) ** .7) / (ELAN + 1.7 * (1 - ELAN))
    return vitesse(CHOC) * math.exp(-(f - CHOC) / 7.)


def x_bateau(f):
    if f <= CHOC: t = (CHOC - f) / (CHOC - 1.); return X_QUAI - TRAJET * (ELAN * t + (1 - ELAN) * abs(t) ** 1.7 * (1 if t > 0 else 0))
    u = (f - CHOC) / 4.; return X_QUAI - .0015 * u * math.exp(1 - u)


def choc(f, w, tau): u = f - CHOC; return math.exp(-u / tau) * math.sin(w * u) if u > 0 else 0.


def pose_bateau(b, O, f):
    """place, roulis, tangage, lacet : une houle lente, puis le petit choc du quai"""
    v = .45 + .55 * vitesse(f); ro = 1.25 * math.sin(TAU * f / 61. + .6) * v + .5 * math.sin(TAU * f / 37. + 2.) * v - .9 * choc(f, .42, 11.); ta = .75 * math.sin(TAU * f / 47. + 1.9) * v + 1.5 * choc(f, .46, 8.); la = CAP + .8 * math.sin(TAU * f / 83. + 1.) * v + .7 * choc(f, .20, 10.)
    x = x_bateau(f); b.location = Vector(O) + Vector((x, Y_BATEAU + PENTE_CAP * (x - X_QUAI) + .0010 * math.sin(TAU * f / 71.) * v, FLOTTE + .0009 * math.sin(TAU * f / 43. + .4) * v + .0006 * abs(choc(f, .46, 6.)))); b.rotation_euler = (math.radians(ro), math.radians(ta), math.radians(la))
    ouvre(b, 112. + 3.4 * choc(f, 1.35, 5.) + .25 * math.sin(f * .9) * v); b["cale1"].location.x = -.0452 + .0011 * ease(f, CHOC, CHOC + 4, "out"); b["cale1"].rotation_euler.z = math.radians(-5. + 1.6 * ease(f, CHOC, CHOC + 5, "out"))


# ------------------------------------------------------------------ clés posées d'un bloc (des centaines de copeaux)
def cles(objs, L, R, f0=0):
    """L, R : (images, objets, 3) places et angles ; une clé par image, en ligne droite"""
    nf, n = L.shape[:2]; T = np.arange(nf, dtype=np.float32) + f0; un = np.ones(nf, np.int32)
    for i, o in enumerate(objs):
        a = bpy.data.actions.new("a_" + o.name); sl = a.slots.new(id_type="OBJECT", name=o.name); cb = a.layers.new("c").strips.new(type="KEYFRAME").channelbag(sl, ensure=True); o.animation_data_create(); o.animation_data.action = a; o.animation_data.action_slot = sl
        for ch, V in (("location", L), ("rotation_euler", R)):
            for k in range(3): c = cb.fcurves.new(ch, index=k); c.keyframe_points.add(nf); c.keyframe_points.foreach_set("co", np.stack([T, V[:, i, k].astype(np.float32)], 1).ravel()); c.keyframe_points.foreach_set("interpolation", un); c.update()


# ------------------------------------------------------------------ la mer de copeaux
def _demi_coque(u):
    """demi-largeur de la coque à la distance u (m) du milieu, vers l'étrave ; derrière la poupe, le sillage se referme à moitié"""
    P = np.array(BORD) * 1e-3; u = np.asarray(u, float); h = np.interp(u, P[:, 0], P[:, 1]); q = np.clip((-.106 - u) / .16, 0, 1); return np.where(u > .110, 0., np.where(u < -.106, .026 - .008 * q, h))


def _formes(n, g, r, tours, queue, larg, nom):
    L = []
    for i in range(n):
        r0 = g.uniform(*r); o, c = ruban("%s%d" % (nom, i), 100 + 7 * i + len(nom), queue=g.uniform(*queue), tours=g.uniform(*tours), r0=r0, r1=r0 * g.uniform(.50, .66), larg=g.uniform(*larg), pas=g.uniform(-.0025, .0035), vrille=g.uniform(.03, .10)); L.append((o.data, c, r0)); bpy.data.objects.remove(o)
    return L


def mer(O, derniere, graine=7, bouge=True):
    """la mer : des rangs de copeaux enroulés, couchés, la crête tournée vers le cargo qui vient ; petits contre la coque, plus gros au loin. Chacun roule sur son axe, se soulève et s'écarte au passage de l'étrave, puis se repose."""
    g = np.random.default_rng(graine); m = bpy.data.materials.get("ruban_f04") or mat_ruban(); r_ = N_(m, "ShaderNodeObjectInfo").outputs["Random"]      # aucun copeau de la même couleur que son voisin : du blond pâle au rose brun
    for q in [n for n in m.node_tree.nodes if n.type in ("BSDF_PRINCIPLED", "BSDF_TRANSLUCENT")]:
        k = "Base Color" if q.type == "BSDF_PRINCIPLED" else "Color"; src = q.inputs[k].links[0].from_socket; m.node_tree.links.new(mixc(m, 1., src, mixc(m, r_, (.70, .60, .46), (1.08, 1.11, .95)), "MULTIPLY"), q.inputs[k])
    S = {"petit": _formes(10, g, (.0050, .0072), (1.15, 1.65), (.014, .030), (.008, .013), "vague_p"), "moyen": _formes(12, g, (.0080, .0126), (1.10, 1.65), (.024, .046), (.011, .018), "vague_m"), "grand": _formes(8, g, (.0130, .0190), (1.05, 1.55), (.034, .062), (.015, .023), "vague_g"), "houle": _formes(6, g, (.050, .080), (.030, .065), (.060, .100), (.014, .024), "houle")}
    P = []                                                               # (sorte, x, y)
    def rang(k, y, x0, x1, dx, jy, trou=0.):
        x = x0 + g.uniform(0, dx)
        while x < x1:
            if g.random() > trou: P.append((k, x, y + g.normal(0, jy)))
            x += dx * g.uniform(.72, 1.28)
    for y in (-.004, .006, -.013, .017, -.022, .029, -.032): rang("petit", y, -.50, .46, .0205, .0025)
    for y in (.042, .055, .069, .084, -.055, -.071, -.088): rang("moyen", y, -.56, .50, .0330, .004)
    rang("petit", -.043, -.50, .46, .024, .003)
    for y in (.101, .120, .140, .162, .186, .212, .240, .270, .303, .340): rang("grand", y, -.70 - y, .62 + y, .047, .006, .04)
    for y in (.38, .43, .49, .56, .64, .74): rang("grand", y, -.70 - y, .62 + y, .060, .012, .10 + (y - .38))
    for y in (-.108, -.130, -.154): rang("moyen", y, -.46, .42, .042, .006, .22 if y < -.14 else .10)
    for y in np.r_[np.arange(-.15, .12, .020), np.arange(.13, .40, .032)]: rang("houle", y, -.60, .55, .075, .006, .15)
    n = len(P); x0, y0 = np.array([p[1] for p in P]), np.array([p[2] for p in P]); F = [S[p[0]][int(g.integers(len(S[p[0]])))] for p in P]; r = np.array([q[2] for q in F]); c = np.array([q[1] for q in F]); e = g.uniform(.86, 1.14, n); cap = np.radians(g.normal(0, 13, n)); pen = np.radians(g.normal(0, 3.5, n)); pro = g.uniform(0, 1, n); O_ = [link(bpy.data.objects.new("copeau_mer%d" % i, q[0])) for i, q in enumerate(F)]
    for o, k in zip(O_, e): o.scale = (k,) * 3; o.color = (*[g.uniform(.8, 1.)] * 3, 1)
    # ---- à droite du quai, et sous le quai : rien
    dans = (x0 > X_QUAI + .100) & (x0 < X_QUAI + .200) & (y0 > QUAI_Y[0] - .012) & (y0 < QUAI_Y[1] + .010)
    for i in np.flatnonzero(dans): O_[i].hide_render = O_[i].hide_viewport = True
    def etat(f):
        xb = x_bateau(f); u = x0 - xb; yb = Y_BATEAU + PENTE_CAP * (x0 - X_QUAI); dy = y0 - yb; s = np.where(dy >= 0, 1., -1.); v = np.abs(dy); av = np.clip((.138 - u) / .034, 0, 1); av = av * av * (3 - 2 * av); larg = _demi_coque(u) + .0105 * av; larg = np.where(u > .110, .0105 * av, larg); y = yb + s * np.sqrt(dy ** 2 + larg ** 2)
        d = np.abs(y - yb); fr = .125 - .95 * np.maximum(d - .02, 0); q = (fr - u) / .062; mo = np.clip(q / .45 + .25, 0, 1); mo = mo * mo * (3 - 2 * mo); vi = vitesse(f); am = np.exp(-np.maximum(d - .035, 0) / .110) * (.12 + .88 * vi); W = mo * np.exp(-np.maximum(q, 0) / 1.35) * (.56 + .44 * np.cos(TAU * (q - .55)))      # le front de l'étrave, puis deux ou trois balancements
        ho = np.sin(TAU * (x0 / .150 + .5 * y0) + TAU * f / 52. + .9 * pro); loin = np.exp(-np.maximum(np.abs(dy) - .05, 0) / .20); hv = .45 + .55 * vi; phi = np.radians(20.) * W * am * (.7 + .6 * pro) + np.radians(2.3) * (1 + ho) * .5 * loin * hv; z = .0068 * W * am * (.6 + .8 * pro) + .0010 * (1 + ho) * .5 * loin * hv
        if f > CHOC:                                                     # l'onde du choc part de l'étrave
            t = f - CHOC; R_ = np.hypot(x0 - X_QUAI - .10, y0 - Y_BATEAU); k = np.exp(-((R_ - .0085 * t - .015) / .022) ** 2) * math.exp(-t / 11.); phi = phi + np.radians(8.) * k; z = z + .0018 * k
        x = x0 + .0060 * av * np.exp(-v / .035) * np.clip((u + .16) / .10, .35, 1.); ee = e; C0 = np.stack([c[:, 0] * ee, c[:, 1] * ee, r * ee], 1); cs, sn = np.cos(phi), np.sin(phi); D = np.stack([C0[:, 0] + r * ee * phi - (cs * C0[:, 0] + sn * C0[:, 2]), 0 * phi, C0[:, 2] - (-sn * C0[:, 0] + cs * C0[:, 2])], 1); cz, sz = np.cos(cap), np.sin(cap); D = np.stack([cz * D[:, 0] - sz * D[:, 1], sz * D[:, 0] + cz * D[:, 1], D[:, 2]], 1); dc = np.stack([cz * c[:, 0] * ee - sz * c[:, 1] * ee, sz * c[:, 0] * ee + cz * c[:, 1] * ee], 1)
        return np.stack([O[0] + x - dc[:, 0] + D[:, 0], O[1] + y - dc[:, 1] + D[:, 1], O[2] + z + D[:, 2] + .0002], 1), np.stack([pen * .0, phi, cap], 1)
    if bouge: E = [etat(f) for f in range(0, derniere + 2)]; cles(O_, np.array([a for a, _ in E]), np.array([b for _, b in E]), 0)
    else:
        L, R = etat(1)
        for o, l, a in zip(O_, L, R): o.location, o.rotation_euler = l, a
    print("INFO mer :", n, "copeaux", flush=True); return O_


# ------------------------------------------------------------------ le quai : une grosse cale d'okoumé, deux clous de laiton et un bout de ficelle
def quai(O):
    """une grosse cale de vieux bois, sciée net au bout, coiffée de deux planchettes"""
    x0, x1 = (X_QUAI + .1132) * 1e3, (X_QUAI + .1132 + .082) * 1e3; y0, y1 = (q * 1e3 for q in QUAI_Y); m = bois_("quai_vieux", "smoked_walnut_veneer", .42, (.215, .110, .058), (.40, .42), .0, .75, 1.3, .85, .20, 1.6); d = bois_("quai_planches", "okoume_veneer", .45, (.27, .135, .070), (.50, .40), .0, .8, 1.2, .85, .30, 1.9); e = vide("quai", O); g = np.random.default_rng(5)
    taille("quai_bois", ((x0 + 3, x1), (y0, y1), (0, 36.)), [((x0 + 40, y0 + .8, 30), (.02, -.98, .16)), ((x1 - 4, y0 + 2, 20), (.75, -.66, 0))], m, 1.6, 3, graine=3, parent=e, fil_=(0, 1, 0)); w = (x1 - x0) / 3.
    for i in range(3): o = taille("quai_dessus%d" % i, ((x0 - .4 * i + i * w + .5, x0 + (i + 1) * w - .6), (y0 - 3.5 + g.uniform(-2.5, 2.), y1 + g.uniform(-3, 3)), (36.1, 46.6 + g.uniform(-.5, .3))), (), d, .9, 2, graine=11 + i, parent=e, fil_=(0, 1, 0))
    la = laiton_vieux("laiton_bitte", patine=.45, r=(.14, .32), taille=.05); B = []
    for y in (-28., 62.):
        xc = x0 + 14 + g.uniform(-1.5, 1.5); tour("bitte", [(0, 44), (2.1, 44), (2.1, 57.0, .4), (4.7, 58.2, .5), (4.5, 59.9, .7), (0, 60.6)], la, 40, (xc, y), parent=e); B.append((xc, y))
    xc, yc = B[0]; t = np.linspace(.4, 5.6 * math.pi, 40); P = [(xc + 3.05 * math.cos(q), yc + 3.05 * math.sin(q), 48.0 + 1.6 * q / TAU) for q in t]; P += [(xc + 9, yc - 6, 50.5), (xc + 15, yc - 13, 48.4), (xc + 19, yc - 22, 47.9), (xc + 21, yc - 28.5, 46.2), (xc + 22, yc - 31.2, 40.), (xc + 22.6, yc - 31.0, 30.), (xc + 21.8, yc - 30.0, 18.)]; ficelle("amarre", P, .80, parent=e, lisse=4); return e
