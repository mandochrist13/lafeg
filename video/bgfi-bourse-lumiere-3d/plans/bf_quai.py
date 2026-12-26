"""Le quai du film BGFIBourse « Le port, la nuit » (A12, A13) : dalles de béton usées, un peu d'eau dans les creux, rails de grue, bollards, grand mur bleu nuit, lettres en relief ; dallage de granit, étoiles et texte de laiton incrustés, gros cordage.

    from bf_quai import *                                        # les noms qui commencent par _ ne viennent pas avec * : import bf_quai as BQ ; BQ._champ(…)
    quai(x0, x1, y0, y1, humide=0)                               # sol de béton du quai, dessus à z = 0 ; humide : 0 sec .. 1 mouillé
    rail(x, y0, y1) ; bollard((x, y, z), rz)                     # rail de grue dans son caniveau ; bollard de fonte
    mur(x0, x1, haut, y=0)                                       # mur de panneaux de béton peints bleu nuit (BLEU_MUR), face vers -y
    o = lettres("LEVÉE DE FONDS", K.LATO_G, corps, (x, y, z))    # lettres de métal peintes en clair, un peu décollées du mur ; largeur(o). Le corps Blender n'est pas la taille en points : x 1,17 (Tenor), x 1,13 (Lato)
    paves([(x0, x1, y0, y1), …], plats=(n° des dalles à laiton,), creux=f)      # dallage de granit, chaque dalle différente ; granit() la matière ; flaque(…) un film d'eau par-dessus
    etoiles_laiton([(x, y), …], rayon, allonge)                  # étoiles du logo (contour exact K.ETOILE), affleurantes
    o, l = texte_laiton("en CEMAC", K.LATO_G, corps, (x, y), allonge)           # texte affleurant, lu depuis -y ; rend l'objet et sa largeur
    cordage(points, r=.034)                                      # amarre à trois torons
    nuit(force)                                                  # la voûte bleue commune
Repère : x vers la droite, y vers le fond, z en haut ; mètres."""
import sys, os
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")]
from bf_acier import *
import bf_commun as K
FLAQUES = LIB + "/bf/quai_flaques.png"; F_L = 48.                                      # carte des flaques : 48 m de côté, centrée sur (0, -12)
BLEU_MUR = (.0195, .050, .108); CREME = (.80, .775, .69)


def _bruit2(n, seed, pente=1.6, k0=2, k1=400):
    r = np.random.default_rng(seed); f = np.fft.rfft2(r.normal(size=(n, n))); k = np.hypot(np.fft.fftfreq(n)[:, None], np.fft.rfftfreq(n)[None]) * n; a = np.where((k >= k0) & (k < k1), 1 / np.maximum(k, 1) ** pente, 0); v = np.fft.irfft2(f * a, s=(n, n)); return ((v - v.mean()) / v.std()).astype(np.float32)


def carte_flaques(n=2048):
    """rouge : eau (0 sec, .5 humide, 1 flaque) ; vert : taches ; bleu : fines nappes. Écrit une seule fois."""
    if os.path.exists(FLAQUES): return
    pas = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); g = _bruit2(n, 5, 1.75, 5, 300); fin = _bruit2(n, 6, 1.2, 40, 900); h = g + .16 * fin
    y, x = np.mgrid[0:n, 0:n] / n * F_L; joint = np.minimum(np.abs((x % 3.2) - 1.6), np.abs((y % 2.6) - 1.3)); h = h + .35 * np.exp(-((1.6 - np.abs((x % 3.2) - 1.6)) / .12) ** 2) + .30 * np.exp(-((1.3 - np.abs((y % 2.6) - 1.3)) / .10) ** 2)
    hum = pas(h, .10, .75) * .5; fl = pas(h, .98, 1.10) * .5; t = pas(_bruit2(n, 9, 1.5, 8, 600), .4, 1.6); im = np.stack([hum + fl, t, pas(fin, .2, 1.4)], -1); I = bpy.data.images.new("fl", n, n, float_buffer=False, is_data=True); I.pixels.foreach_set(np.concatenate([im, np.ones((n, n, 1))], -1).astype(np.float32).ravel()); I.filepath_raw = FLAQUES; I.file_format = "PNG"; I.save(); bpy.data.images.remove(I)


def _tex(q, ch, v, data=True, box_=0.):
    t = q.n("ShaderNodeTexImage"); t.image = bpy.data.images.load(ch, check_existing=True)
    if data: t.image.colorspace_settings.name = "Non-Color"
    if box_: t.projection, t.projection_blend = "BOX", box_
    q.L(v, t.inputs[0]); return t.outputs[0]


def beton_quai(nom="beton_quai", teinte=(.62, .66, .72), eau=1.0, humide=0.):
    """béton balayé, taché, mouillé par endroits : l'eau assombrit, lisse et reflète ; humide : 0 à 1, sol encore luisant partout (après la pluie)"""
    def f():
        carte_flaques(); m = material(nom, (.2, .2, .2), .8); q = N_(m); F = tex_files("concrete_floor_worn_001"); tc = q.n("ShaderNodeTexCoord").outputs["Object"]; al = q.att("al").outputs["Fac"]; de = q.n("ShaderNodeCombineXYZ", _0=q.f("MULTIPLY", al, 37.), _1=q.f("MULTIPLY", al, 91.)).outputs[0]; v = q.n("ShaderNodeVectorMath", dict(operation="ADD"), _0=q.ech(tc, (1 / 2.9,) * 3), _1=de).outputs[0]
        d, r, h = _tex(q, F["diff"], v, False), _tex(q, F["rough"], v), _tex(q, F["disp"], v); mp = q.n("ShaderNodeMapping", Vector=tc, Scale=(1 / F_L,) * 3, Location=(.5, .5 + 12 / F_L, 0)).outputs[0]; fl = q.n("ShaderNodeSeparateColor"); q.L(_tex(q, FLAQUES, mp), fl.inputs[0]); w = q.f("MULTIPLY", fl.outputs[0], eau); hum, flq = q.rampe(w, .05, .5), q.rampe(w, .52, .80); hum = q.f("MAXIMUM", hum, q.f("MULTIPLY", q.rampe(q.bruit(tc, .38, 5., .62), .30, .58, .35, 1.), humide))
        g = q.bruit(tc, .55, 4., .6); fin = q.bruit(tc, 42., 4., .65); c = q.mel(1., d, teinte, "MULTIPLY"); vv = q.f("ADD", q.f("MULTIPLY_ADD", g, .60, .55), q.f("MULTIPLY_ADD", al, .34, -.10)); c = q.mel(1., c, q.n("ShaderNodeCombineColor", _0=vv, _1=vv, _2=vv).outputs[0], "MULTIPLY"); c = q.mel(q.f("MULTIPLY", fl.outputs[1], .55), c, (.022, .021, .020)); c = q.mel(q.f("MULTIPLY", hum, .62), c, (.016, .017, .019)); c = q.mel(q.f("MULTIPLY", flq, .55), c, (.006, .007, .008)); q.met(q.p.inputs["Base Color"], c)
        sec = q.f("MULTIPLY_ADD", r, .45, .42); ru = q.f("ADD", q.f("MULTIPLY", sec, q.f("SUBTRACT", 1., hum)), q.f("MULTIPLY", q.f("MULTIPLY_ADD", fin, .22, .16), hum)); ru = q.f("ADD", q.f("MULTIPLY", ru, q.f("SUBTRACT", 1., flq)), q.f("MULTIPLY", flq, .035)); q.met(q.p.inputs["Roughness"], ru); q.p.inputs["Specular IOR Level"].default_value = .5
        re = q.f("MULTIPLY", q.f("ADD", q.f("MULTIPLY", h, .0060), q.f("MULTIPLY", fin, .0016)), q.f("MULTIPLY_ADD", flq, -1., 1.)); b = q.n("ShaderNodeBump", Height=re, Strength=.9, Distance=1.); q.L(b.outputs[0], q.p.inputs["Normal"]); return m
    return memo(nom, f)


def quai(x0=-19., x1=17., y0=-27., y1=0., eau=1.0, pas=(3.2, 2.6), humide=0.):
    """dalles coulées, joints creux, légères différences de niveau"""
    A = Acier(); r = np.random.default_rng(21); a, b = pas; ix = np.arange(math.floor(x0 / a), math.ceil(x1 / a)); iy = np.arange(math.floor(y0 / b), math.ceil(y1 / b))
    for i in ix:
        for j in iy:
            xa, xb, ya, yb = max(i * a, x0), min((i + 1) * a, x1), max(j * b, y0), min((j + 1) * b, y1)
            if xb - xa < .1 or yb - ya < .1: continue
            A.boite((xb - xa - .016, yb - ya - .016, .16), ((xa + xb) / 2, (ya + yb) / 2, -.080 + r.normal() * .0016), mat3(r.normal() * .0011, r.normal() * .0009), .009, .05)
    o = A.objet("quai", beton_quai("beton_quai", eau=eau, humide=humide)); f = mesh("joints", [(x0, y0, -.028), (x1, y0, -.028), (x1, y1, -.028), (x0, y1, -.028)], [(0, 1, 2, 3)], material("joint", (.012, .012, .012), .85)); return o, f


def rail(x, y0, y1):
    """rail de grue noyé dans la dalle : champignon poli, gorge noire, bord de fer"""
    A, B, C = Acier(), Acier(), Acier(); L, c = y1 - y0, (y0 + y1) / 2; B.boite((.19, L, .010), (x, c, .0005), ch=.001); C.boite((.072, L, .022), (x, c, .002), ch=.006, w=.02)
    for s in (-1, 1): A.boite((.045, L, .014), (x + s * .115, c, .0015), ch=.002)
    return [B.objet("gorge", material("gorge", (.008, .007, .006), .7)), C.objet("rail", galva("rail_poli", (.42, .40, .37), .26)), A.objet("rive", peinture("fer_rive", (.05, .036, .028), 1., .55, .6))]


def bollard(loc, rz=0., ech=1.):
    A = Acier(); z = [0, .03, .05, .10, .20, .32, .40, .455, .49, .53, .575, .605, .62]; r = [.29, .29, .215, .185, .170, .165, .180, .235, .262, .266, .235, .15, .0]; A.tube([(0, 0, a) for a in z], r, 30, .35, False); A.disque((0, 0, .018), (0, 0, 1), .34, .036, 32, .008); A.rivets([(.29 * math.cos(a), .29 * math.sin(a), .036) for a in np.arange(6) * math.pi / 3], (0, 0, 1), .028); A.tube([(-.33, 0, .44), (.33, 0, .44)], .048, 14, .5); o = A.objet("bollard", fonte()); o.location, o.rotation_euler[2], o.scale = loc, rz, (ech,) * 3; return o


# ------------------------------------------------------------------ le mur
def peinture_mur(nom="mur_bleu", couleur=BLEU_MUR):
    """béton peint en bleu nuit : la peinture s'écaille en bas et près des joints, coulures de pluie, reprises de teinte. Chaque panneau lit la photo à un autre endroit, un sur deux en miroir ; un bruit large, qui ne se répète pas, laisse de grandes zones sans écaille"""
    def f():
        m = material(nom, couleur, .5); q = N_(m); tc = q.n("ShaderNodeTexCoord").outputs["Object"]; al = q.att("al").outputs["Fac"]; ar = q.att("ar").outputs["Fac"]; F, G = tex_files("painted_concrete"), tex_files("concrete_wall_008"); ha = lambda k: q.f("FRACT", q.f("MULTIPLY", al, k)); de = q.n("ShaderNodeCombineXYZ", _0=q.f("MULTIPLY", ha(57.31), 5.), _1=ha(23.7), _2=q.f("MULTIPLY", ha(131.7), 3.)).outputs[0]; se = q.n("ShaderNodeSeparateXYZ", Vector=tc).outputs; tm = q.n("ShaderNodeCombineXYZ", _0=q.f("MULTIPLY", se[0], q.f("MULTIPLY_ADD", q.f("GREATER_THAN", ha(311.9), .5), 2., -1.)), _1=se[1], _2=se[2]).outputs[0]      # au hasard, panneau par panneau : décalage, et miroir une fois sur deux
        v = q.n("ShaderNodeVectorMath", dict(operation="ADD"), _0=q.ech(tm, (1 / 3.4,) * 3), _1=de).outputs[0]; v2 = q.n("ShaderNodeVectorMath", dict(operation="ADD"), _0=q.ech(tm, (1 / 3.0,) * 3), _1=de).outputs[0]
        d = q.n("ShaderNodeSeparateColor"); q.L(_tex(q, F["diff"], v, False, .15), d.inputs[0]); rg = q.f("DIVIDE", d.outputs[0], q.f("MAXIMUM", d.outputs[1], .01)); z = q.n("ShaderNodeSeparateXYZ", Vector=tc).outputs[2]; g, t = q.bruit(tc, .42, 4., .6), q.bruit(tc, 6., 5., .62)
        zone = q.f("ADD", q.f("MULTIPLY", q.rampe(z, 1.7, .1), .75), q.f("ADD", q.rampe(g, .60, .74, 0., .85), q.f("MULTIPLY", ar, .35))); ecl = q.f("MULTIPLY", q.rampe(rg, .50, .80), q.rampe(q.f("ADD", zone, q.f("MULTIPLY_ADD", t, .8, -.4)), .38, .62)); ecl = q.f("MULTIPLY", ecl, q.rampe(q.f("MULTIPLY_ADD", q.bruit(tc, .33, 3., .55), 1., q.f("MULTIPLY_ADD", t, .16, -.08)), .47, .57))
        cou = q.bruit(q.ech(tc, (2.6, 1., .16)), 1., 5., .62); lum = q.f("ADD", q.f("MULTIPLY_ADD", g, .55, .62), q.f("ADD", q.f("MULTIPLY_ADD", al, .30, -.12), q.f("MULTIPLY_ADD", d.outputs[1], .9, -.12))); c = q.mel(1., couleur, q.n("ShaderNodeCombineColor", _0=lum, _1=lum, _2=lum).outputs[0], "MULTIPLY"); c = q.mel(q.rampe(cou, .50, .74, 0., .55), c, tuple(x * .30 for x in couleur)); c = q.mel(q.rampe(cou, .34, .22, 0., .20), c, (.075, .095, .115))
        c = q.mel(q.f("MULTIPLY", ecl, .82), c, q.mel(q.bruit(tc, 24., 3.), (.078, .084, .086), (.150, .150, .142))); c = q.mel(q.rampe(z, .55, .0, 0., .60), c, (.020, .020, .020)); q.met(q.p.inputs["Base Color"], c); ru = q.f("ADD", q.f("MULTIPLY_ADD", t, .20, .33), q.f("MULTIPLY", ecl, .35)); q.met(q.p.inputs["Roughness"], ru)
        h = q.f("ADD", q.f("MULTIPLY", _tex(q, G["disp"], v2, True, .15), .010), q.f("ADD", q.f("MULTIPLY", ecl, -.0022), q.f("ADD", q.f("MULTIPLY", g, .020), q.f("MULTIPLY", q.bruit(tc, 70., 3.), .0011)))); b = q.n("ShaderNodeBump", Height=h, Strength=.75, Distance=1.); q.L(b.outputs[0], q.p.inputs["Normal"]); return m
    return memo(nom, f)


def mur(x0=-24., x1=20., haut=8.3, y=0., pas=3.05, plinthe=.92):
    """panneaux préfabriqués peints, joints creux, soubassement, couronnement de béton brut"""
    A, B = Acier(), Acier(); r = np.random.default_rng(4); n = int(math.ceil((x1 - x0) / pas)); zm = plinthe + (haut - plinthe) * .5
    for i in range(n):
        x = x0 + (i + .5) * pas
        for za, zb in ((plinthe, haut),): A.boite((pas - .024, .30, zb - za - .020), (x, y + .15 + r.normal() * .0022, (za + zb) / 2), mat3(r.normal() * .0004, 0, r.normal() * .0010), .016, .10)
    for i in range(n): x = x0 + (i + .5) * pas; A.boite((pas - .012, .36, plinthe - .02), (x, y + .13 + r.normal() * .0016, plinthe / 2 - .01), ch=.018, w=.10)      # soubassement coulé par longueurs, joint sous joint
    B.boite((x1 - x0, .52, .24), ((x0 + x1) / 2, y + .16, haut + .12), ch=.018, w=.06); f = mesh("fond_joints", [(x0, y + .12, 0), (x1, y + .12, 0), (x1, y + .12, haut), (x0, y + .12, haut)], [(0, 1, 2, 3)], material("joint_mur", (.004, .006, .010), .9)); ar = box("arriere", (x1 - x0, .2, haut), ((x0 + x1) / 2, y + .45, haut / 2), material("arriere", (.02, .02, .02), .9))
    return [A.objet("mur", peinture_mur()), B.objet("couronnement", beton_quai("beton_mur", (.55, .58, .62), 0.)), f, ar]


def _creme():
    def f():
        m = material("lettres_creme", CREME, .36); q = N_(m); tc = q.n("ShaderNodeTexCoord").outputs["Object"]; g, t = q.bruit(tc, 2.2, 4., .6), q.bruit(tc, 34., 4., .6); cou = q.bruit(q.ech(tc, (9., .5, 9.)), 1., 4., .6); v = q.f("MULTIPLY_ADD", g, .22, .84); c = q.mel(1., CREME, q.n("ShaderNodeCombineColor", _0=v, _1=v, _2=v).outputs[0], "MULTIPLY"); c = q.mel(q.rampe(cou, .56, .80, 0., .30), c, (.32, .27, .20)); c = q.mel(q.rampe(t, .72, .78, 0., .55), c, (.26, .17, .10)); q.met(q.p.inputs["Base Color"], c); q.met(q.p.inputs["Roughness"], q.f("MULTIPLY_ADD", t, .25, .24)); return m
    return memo("lettres_creme", f)


def lettres(txt, police, taille, loc, prof=.055, decolle=.035, aligne="CENTER", espace=1.0, mat=None, biseau=.004, mots=1.0):
    """lettres découpées, épaisseur prof, tenues à decolle du mur (y = loc[1] est la face du mur) ; taille = corps de la police (m) ; loc = ligne de base"""
    c = bpy.data.curves.new("lettres", "FONT"); c.body, c.size, c.font = txt, taille, bpy.data.fonts.load(police, check_existing=True); c.extrude, c.bevel_depth, c.bevel_resolution, c.resolution_u, c.offset = prof / 2 - biseau, biseau, 2, 10, -biseau; c.align_x, c.align_y, c.space_character, c.space_word = aligne, "BOTTOM_BASELINE", espace, mots; c.materials.append(mat or _creme()); o = link(bpy.data.objects.new("lettres", c)); o.rotation_euler = (math.pi / 2, 0, 0); o.location = (loc[0], loc[1] - decolle - prof / 2, loc[2]); return o


def largeur(o): bpy.context.view_layer.update(); return o.dimensions[0]


def nuit(force=K.NUIT_FORCE, coul=K.NUIT):
    w = bpy.data.worlds.new("nuit"); bpy.context.scene.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); bg.inputs[0].default_value = (*coul, 1); bg.inputs[1].default_value = force; return bg


# ------------------------------------------------------------------ la dalle aux étoiles (A13)
def _champ(seed, pente, k0, k1, L=8., n=1024):
    """relief de bruit de L mètres de côté (période L), lu en tout point"""
    im = _bruit2(n, seed, pente, k0, k1)
    def lit(x, y):
        u, v = np.mod(np.asarray(x) / L, 1) * n, np.mod(np.asarray(y) / L, 1) * n; i, j = u.astype(int), v.astype(int); a, b = u - i, v - j; i2, j2 = (i + 1) % n, (j + 1) % n; i, j = i % n, j % n; return (im[j, i] * (1 - a) + im[j, i2] * a) * (1 - b) + (im[j2, i] * (1 - a) + im[j2, i2] * a) * b
    return lit


def granit(nom="granit_quai", eau=1.0):
    """granit noir flammé (photos de dalles réelles, une dalle de la photo par pavé), arêtes polies par les pas, sable et sel près des joints, film d'eau par endroits"""
    def f():
        m = material(nom, (.05, .05, .055), .6); q = N_(m); F = tex_files("granite_tile"); uv = q.att("uv").outputs["Vector"]; ob = q.n("ShaderNodeTexCoord").outputs["Object"]; al, ar, jo, hu = (q.att(k).outputs["Fac"] for k in ("al", "ar", "jo", "hu"))
        d, r, h = _tex(q, F["diff"], uv, False), _tex(q, F["rough"], uv), _tex(q, F["disp"], uv); g, t, fin = q.bruit(ob, 1.3, 4., .6), q.bruit(ob, 21., 5., .62), q.bruit(ob, 190., 3., .6); v = q.f("ADD", q.f("MULTIPLY_ADD", g, .75, .52), q.f("MULTIPLY_ADD", al, .62, -.31)); c = q.mel(1., d, q.n("ShaderNodeCombineColor", _0=v, _1=q.f("MULTIPLY", v, .985), _2=q.f("MULTIPLY_ADD", v, .94, .03)).outputs[0], "MULTIPLY")
        c = q.mel(q.f("MULTIPLY", q.rampe(fin, .62, .72), .55), c, (.20, .20, .205)); c = q.mel(q.f("MULTIPLY", q.f("MULTIPLY", ar, q.rampe(t, .30, .62)), .50), c, (.17, .165, .155)); c = q.mel(q.f("MULTIPLY", jo, q.rampe(t, .36, .60, .15, .80)), c, (.070, .060, .046)); c = q.mel(q.f("MULTIPLY", q.rampe(q.bruit(ob, 5.5, 5., .66), .60, .78), .30), c, (.115, .112, .105))      # mica, arêtes blanchies, sable, traces de sel
        w = q.f("MULTIPLY", hu, eau); hum, flq = q.rampe(q.f("MULTIPLY_ADD", t, .30, q.f("SUBTRACT", w, .15)), .10, .50), q.rampe(q.f("MULTIPLY_ADD", t, .10, q.f("SUBTRACT", w, .05)), .62, .80); c = q.mel(q.f("MULTIPLY", hum, .58), c, q.mel(1., c, (.30, .31, .33), "MULTIPLY")); q.met(q.p.inputs["Base Color"], c)
        sec = q.f("ADD", q.f("MULTIPLY_ADD", r, .55, .30), q.f("MULTIPLY", ar, -.16)); ru = q.mixf(hum, sec, q.f("MULTIPLY_ADD", t, .20, .20)) if hasattr(q, "mixf") else q.f("ADD", q.f("MULTIPLY", sec, q.f("SUBTRACT", 1., hum)), q.f("MULTIPLY", q.f("MULTIPLY_ADD", t, .20, .20), hum)); ru = q.f("ADD", q.f("MULTIPLY", ru, q.f("SUBTRACT", 1., flq)), q.f("MULTIPLY", flq, .030)); q.met(q.p.inputs["Roughness"], ru); q.p.inputs["Specular IOR Level"].default_value = .5
        re = q.f("MULTIPLY", q.f("ADD", q.f("MULTIPLY", h, .0045), q.f("ADD", q.f("MULTIPLY", t, .0011), q.f("MULTIPLY", fin, .00035))), q.f("MULTIPLY_ADD", flq, -.97, 1.)); b = q.n("ShaderNodeBump", Height=re, Strength=1., Distance=1.); q.L(b.outputs[0], q.p.inputs["Normal"]); return m
    return memo(nom, f)


def paves(R, seed=5, plats=(), creux=None, nom="dallage", mat=None, ray=.0048, tuile=5):
    """dallage : R = [(x0, x1, y0, y1)] ; plats : numéros des dalles sans bosse (celles qui portent du laiton) ; creux(x, y) → eau 0..1. Chaque dalle : arêtes usées, éclats, petite pente, un morceau différent de la photo."""
    rng = np.random.default_rng(seed); G, M, E = _champ(3, 1.7, 3, 60), _champ(4, 1.2, 60, 400), _champ(6, 1.0, 20, 300); V, F, U, A = [], [], [], []; n0 = 0; b0 = np.array([0, .0008, .0020, .0036, .0056, .0080, .0110, .0150, .0210, .0300])
    for k, (x0, x1, y0, y1) in enumerate(R):
        def axe(a, b): L = b - a; m = max(2, int((L - .06) / .0125)); return np.r_[a + b0, np.linspace(a + .03, b - .03, m + 1)[1:-1], b - b0[::-1]]
        X, Y = np.meshgrid(axe(x0, x1), axe(y0, y1)); ny, nx = X.shape; d = np.minimum(np.minimum(X - x0, x1 - X), np.minimum(Y - y0, y1 - Y)); dx, dy = np.minimum(X - x0, x1 - X), np.minimum(Y - y0, y1 - Y); xs, ys = X + k * 1.37, Y + k * .73
        rr = ray * np.clip(1 + .55 * E(xs * 1.3, ys * 1.3), .35, 2.4); ecl = np.clip(E(xs * 2.1 + 3, ys * 2.1) - 2.05, 0, 1.) * .009 * np.exp(-(d / .010) ** 2); co = np.exp(-((dx / .030) ** 2 + (dy / .030) ** 2)) * .0025 * rng.uniform(.2, 1.6)
        bo = lambda e: np.where(e < rr, rr - np.sqrt(np.maximum(rr * rr - (rr - e) ** 2, 0)), 0.); pl = .22 if k in plats else 1.; Z = -np.hypot(bo(dx), bo(dy)) - ecl - co + (.0011 * G(xs * 2, ys * 2) + .00030 * M(xs, ys)) * pl
        px, py = rng.normal(0, .0016, 2) * pl; Z = Z + (X - (x0 + x1) / 2) * px + (Y - (y0 + y1) / 2) * py + (0 if k in plats else rng.normal(0, .0011)); w = .0007 * E(xs * 1.6, ys * 1.6 + 5) * np.exp(-d / .010); X2 = X + w * (dx < .003) * np.sign(X - (x0 + x1) / 2) * .8; Y2 = Y + w * (dy < .003) * np.sign(Y - (y0 + y1) / 2) * .8
        P = np.stack([X2, Y2, Z], -1); i = np.arange(ny * nx).reshape(ny, nx); f = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4); b = np.r_[i[0, :], i[1:, -1], i[-1, -2::-1], i[-2:0:-1, 0]]; m = len(b); S = P.reshape(-1, 3)[b].copy(); S[:, 2] = -.045; j = np.arange(m); f2 = np.stack([b, ny * nx + j, ny * nx + (j + 1) % m, b[(j + 1) % m]], -1)
        # un pavé = une dalle de la photo (grille tuile x tuile), tournée au hasard ; au-delà de sa largeur, on revient en miroir
        ti, tj = rng.integers(0, tuile, 2); e = .53; u, v = (X - x0) / e + rng.random() * .3, (Y - y0) / e + rng.random() * .3; ro = rng.integers(0, 4)
        if ro % 2: u, v = v, u
        mir = lambda q: 1 - np.abs(np.mod(q, 2) - 1); u, v = mir(u), mir(v); u = 1 - u if ro > 1 else u; uv = np.stack([(ti + .045 + .91 * u) / tuile, (tj + .045 + .91 * v) / tuile], -1); hu = np.zeros(X.shape) if creux is None else creux(X, Y) - Z * 60 * pl; a_ = np.exp(-(d / .012) ** 2); jo = np.exp(-(d / .030) ** 2)
        V.append(np.concatenate([P.reshape(-1, 3), S])); F += [f + n0, f2 + n0]; U.append(np.concatenate([uv.reshape(-1, 2), uv.reshape(-1, 2)[b]])); al = rng.random(); A.append(np.concatenate([np.stack([np.full(X.size, al), a_.ravel(), jo.ravel(), hu.ravel()], 1), np.tile([al, 0, 1, 0], (m, 1))])); n0 += len(V[-1])
    V, F, U, A = np.concatenate(V), np.concatenate(F), np.concatenate(U), np.concatenate(A); me = bpy.data.meshes.new(nom); me.vertices.add(len(V)); me.vertices.foreach_set("co", V.astype(np.float32).ravel()); me.loops.add(4 * len(F)); me.loops.foreach_set("vertex_index", F.astype(np.int32).ravel()); me.polygons.add(len(F)); me.polygons.foreach_set("loop_start", np.arange(0, 4 * len(F), 4, dtype=np.int32)); me.update(calc_edges=True); me.polygons.foreach_set("use_smooth", [True] * len(F))
    me.attributes.new("uv", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", np.c_[U, np.zeros(len(U))].astype(np.float32).ravel())
    for i, k in enumerate(("al", "ar", "jo", "hu")): me.attributes.new(k, "FLOAT", "POINT").data.foreach_set("value", A[:, i].astype(np.float32))
    me.materials.append(mat or granit()); return link(bpy.data.objects.new(nom, me))


def flaque(x0, x1, y0, y1, niveau, nom="flaques", pas=.02):
    """film d'eau : une nappe presque plate, niveau(x, y) en mètres ; elle n'apparaît que là où la pierre est plus basse qu'elle"""
    X, Y = np.meshgrid(np.arange(x0, x1, pas), np.arange(y0, y1, pas)); ny, nx = X.shape; i = np.arange(ny * nx).reshape(ny, nx); Z = niveau(X, Y); f_ = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4)
    def f():
        m = material("film_eau", (0, 0, 0), .02); q = N_(m); fr = q.n("ShaderNodeFresnel", IOR=1.33).outputs[0]; mx = q.n("ShaderNodeMixShader", _0=fr, _1=q.n("ShaderNodeBsdfTransparent", Color=(.62, .66, .68)).outputs[0], _2=q.n("ShaderNodeBsdfAnisotropic", Color=(1, 1, 1), Roughness=.035).outputs[0]); q.nt.links.new(mx.outputs[0], next(n for n in q.nt.nodes if n.type == "OUTPUT_MATERIAL").inputs[0]); return m
    o = mesh(nom, np.stack([X, Y, Z], -1).reshape(-1, 3), f_, memo("film_eau", f), True); o.visible_shadow = False; return o


def laiton_sol(nom="laiton_sol"):
    """laiton incrusté : poli au milieu par les pas, rayé en tous sens, bruni sur les bords"""
    def f():
        m = material(nom, (.78, .52, .22), .3, 1.); q = N_(m); ob = q.n("ShaderNodeTexCoord").outputs["Object"]; bo = q.att("bord").outputs["Fac"]; g, t = q.bruit(ob, 7., 4., .6), q.bruit(ob, 46., 5., .64); ra = []
        for k, (an, ec) in enumerate(((.4, 170.), (1.9, 230.), (2.7, 140.))): mp = q.n("ShaderNodeMapping", Vector=ob, Rotation=(0, 0, an), Scale=(ec, ec * .035, 1.)).outputs[0]; ra.append(q.bruit(mp, 1., 3., .7))
        ray = q.f("ADD", q.f("ADD", ra[0], ra[1]), ra[2]); pat = q.f("MULTIPLY", q.rampe(q.f("ADD", q.f("MULTIPLY", bo, .42), q.f("MULTIPLY_ADD", g, .75, q.f("MULTIPLY_ADD", t, .5, -.25))), .42, .78), .80); c = q.mel(pat, (.84, .57, .245), (.33, .195, .085)); c = q.mel(q.f("MULTIPLY", q.rampe(t, .70, .80), .7), c, (.05, .035, .020)); q.met(q.p.inputs["Base Color"], c)
        q.met(q.p.inputs["Roughness"], q.f("ADD", q.f("MULTIPLY_ADD", pat, .20, .235), q.f("MULTIPLY_ADD", t, .20, -.08))); b = q.n("ShaderNodeBump", Height=q.f("ADD", q.f("MULTIPLY", ray, .00006), q.f("ADD", q.f("MULTIPLY", t, .00025), q.f("MULTIPLY", g, .0016))), Strength=1., Distance=1.); q.L(b.outputs[0], q.p.inputs["Normal"]); return m
    return memo(nom, f)


def _polygone(P, d):
    """contour P (sens direct) rentré de d mètres (d < 0 : élargi)"""
    P = np.asarray(P, float); A, B = np.roll(P, 1, 0), np.roll(P, -1, 0); u, v = P - A, B - P; u /= np.linalg.norm(u, axis=1)[:, None]; v /= np.linalg.norm(v, axis=1)[:, None]; n1, n2 = np.stack([-u[:, 1], u[:, 0]], 1), np.stack([-v[:, 1], v[:, 0]], 1); m = n1 + n2; m /= np.maximum((m * n1).sum(1), .22)[:, None]; return P + m * d


def etoiles_laiton(C, rayon=.165, allonge=1.0, z=.0009, nom="etoiles"):
    """étoiles du logo (contour exact K.ETOILE), plates, affleurantes ; allonge : étirement en profondeur"""
    E = K.ETOILE[::-1] * rayon * np.array([1, allonge]); V, F, B, N, FN = [], [], [], [], []; n = len(E)
    if (np.roll(E, -1, 0)[:, 1] * E[:, 0] - np.roll(E, -1, 0)[:, 0] * E[:, 1]).sum() < 0: E = E[::-1]
    r = [(_polygone(E, 0.), z - .0030, 1.), (_polygone(E, .0002), z - .0004, 1.), (_polygone(E, .0009), z, .9), (_polygone(E, .0040), z, .45), (_polygone(E, .0085), z, .12)]; nz = [(_polygone(E, -.0016), z - .0005, 0), (_polygone(E, .0002), z - .0005, 0)]
    for cx, cy in C:
        k = len(V)
        for P, h, b in r: V += [(cx + x, cy + y, h) for x, y in P]; B += [b] * n
        for i in range(len(r) - 1): F += [(k + i * n + j, k + i * n + (j + 1) % n, k + (i + 1) * n + (j + 1) % n, k + (i + 1) * n + j) for j in range(n)]
        F.append(tuple(k + (len(r) - 1) * n + j for j in range(n))); k = len(N)
        for P, h, _ in nz: N += [(cx + x, cy + y, h) for x, y in P]
        FN += [(k + j, k + (j + 1) % n, k + n + (j + 1) % n, k + n + j) for j in range(n)]
    o = mesh(nom, V, F, laiton_sol()); o.data.attributes.new("bord", "FLOAT", "POINT").data.foreach_set("value", np.array(B, np.float32)); return o, mesh(nom + "_jeu", N, FN, material("jeu_noir", (.006, .005, .005), .8))


def texte_laiton(txt, police, corps, loc, allonge=1.0, z=.0009, espace=1.02):
    """mots de laiton affleurants, à plat, lus depuis -y ; loc = (x du début, y de la ligne de base). Rend (objet, largeur)"""
    R = []
    for nom, mat, off, h, ep in (("texte_jeu", memo("jeu_noir2", lambda: material("jeu_noir2", (.006, .005, .005), .8)), .0013, z - .0006, .0010), ("texte", laiton_sol(), -.0003, z, .0016)):
        c = bpy.data.curves.new(nom, "FONT"); c.body, c.size, c.font = txt, corps, bpy.data.fonts.load(police, check_existing=True); c.extrude, c.offset, c.resolution_u, c.space_character = ep / 2, off, 12, espace; c.bevel_depth, c.bevel_resolution = (.0005, 1) if nom == "texte" else (0, 0); c.align_x, c.align_y = "LEFT", "BOTTOM_BASELINE"; c.materials.append(mat); o = link(bpy.data.objects.new(nom, c)); o.location, o.scale = (loc[0], loc[1], h - ep / 2 - (.0005 if nom == "texte" else 0)), (1, allonge, 1); R.append(o)
    bpy.context.view_layer.update(); return R[1], R[1].dimensions[0]


def cordage(P, r=.034, pas=.30, brins=3, nom="cordage", coul=(.26, .215, .15), n=26):
    """gros cordage d'amarrage à trois torons le long de P (points serrés) ; r : rayon du cordage"""
    P = np.asarray(P, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; m = int(L[-1] / .012); s = np.linspace(0, L[-1], m); P = np.stack([np.interp(s, L, P[:, i]) for i in range(3)], 1); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); a = np.cross(T, (0, 0, 1.)); a /= np.maximum(np.linalg.norm(a, axis=1, keepdims=True), 1e-6); b = np.cross(T, a); V, F, U = [], [], []; k0 = 0; rb = r * .54
    for k in range(brins):
        ph = s / pas * math.tau + k * math.tau / brins; c = P + (a * np.cos(ph)[:, None] + b * np.sin(ph)[:, None]) * (r - rb); t = np.linspace(0, math.tau, n, endpoint=False); W = c[:, None] + (a[:, None] * np.cos(t)[None, :, None] + b[:, None] * np.sin(t)[None, :, None]) * rb; V.append(W.reshape(-1, 3)); i, j = np.meshgrid(np.arange(m - 1), np.arange(n), indexing="ij"); F.append(np.stack([i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j], -1).reshape(-1, 4) + k0); U.append(np.stack(np.broadcast_arrays(s[:, None] / pas, t[None] / math.tau - s[:, None] / pas * 1.0, 0 * t[None]), -1).reshape(-1, 3)); k0 += m * n
    def f():
        m_ = material("fibre", coul, .85); q = N_(m_); uv = q.att("uv").outputs["Vector"]; se = q.n("ShaderNodeSeparateXYZ", Vector=uv).outputs; ob = q.n("ShaderNodeTexCoord").outputs["Object"]; fil = q.f("SINE", q.f("ADD", q.f("MULTIPLY", se[1], math.tau * 17), q.f("MULTIPLY", se[0], math.tau * 26))); g, t = q.bruit(ob, 9., 4., .6), q.bruit(ob, 160., 4., .7); c = q.mel(g, tuple(x * .45 for x in coul), tuple(x * 1.15 for x in coul)); c = q.mel(q.f("MULTIPLY", q.rampe(fil, -.2, -.95), .6), c, tuple(x * .18 for x in coul)); q.met(q.p.inputs["Base Color"], c); b_ = q.n("ShaderNodeBump", Height=q.f("ADD", q.f("MULTIPLY", fil, .0011), q.f("MULTIPLY", t, .0016)), Strength=1., Distance=1.); q.L(b_.outputs[0], q.p.inputs["Normal"]); return m_
    o = mesh(nom, np.concatenate(V), np.concatenate(F), memo("fibre", f), True); o.data.attributes.new("uv", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", np.concatenate(U).astype(np.float32).ravel()); return o
