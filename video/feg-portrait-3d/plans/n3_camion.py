"""Plan 3 : le vieux camion à plateau (modèle générique, sans marque). Tout est construit dans le repère du camion (voir n3_commun.py).
construit() → dict des objets à animer : caisse (partie suspendue), roues, essieu, bavette, chaînes, fûts, bouteilles…"""
from n3_outils import *
import os
import n3_commun as K
rng = np.random.default_rng(31)

# ================================================================ matières
def bois_ridelle():
    m = material("ridelle", rough=.8, Specular_IOR_Level=.35); nt, N, L, p = arbre(m); q = sep(nt, obj(nt)); Y0, Y1, Z0, Z1 = -1.5, 3.75, 1.24, 1.868
    uv = node(nt, "ShaderNodeCombineXYZ", {0: ramp(nt, q[1], Y0, Y1), 1: ramp(nt, q[2], Z0, Z1)}).outputs[0]
    L.new(image(nt, N3+"/ridelle_col.png", uv, False, "EXTEND"), p.inputs["Base Color"]); L.new(image(nt, N3+"/ridelle_rug.png", uv, True, "EXTEND"), p.inputs["Roughness"])
    return relief(m, image(nt, N3+"/ridelle_haut.png", uv, True, "EXTEND"), .0055, 1.)
def bois_brut(nom="bois_brut", axe_fil="y", teinte=(.62, .52, .44)):
    m = material(nom, rough=.85, Specular_IOR_Level=.3); nt, N, L, p = arbre(m); r = node(nt, "ShaderNodeObjectInfo").outputs["Random"]; o = obj(nt); aid = "weathered_brown_planks"
    # la photo a des planches le long de X : on tourne le repère selon le fil voulu
    rot = {"y": (0, 0, math.pi/2), "x": (0, 0, 0), "z": (0, math.pi/2, 0)}[axe_fil]; v = node(nt, "ShaderNodeMapping", {0: o, "Rotation": rot, "Scale": (.8,)*3}).outputs[0]
    c = mixc(nt, 1., image(nt, carte(aid, "diff"), v, False, boite=.2), teinte, "MULTIPLY"); L.new(c, p.inputs["Base Color"]); L.new(image(nt, carte(aid, "rough"), v, boite=.2), p.inputs["Roughness"]); relief(m, image(nt, carte(aid, "disp"), v, boite=.2), .006)
    return salir(m, .55, .75, taille=2.6)
def tole_rouillee(nom, aid="rusty_metal_05", taille=1.1, teinte=(1, 1, 1), sale=.5, dessus=.7, bas=None, tourne=False, metal=.25, graine=0., rel=.0012):
    m = material(nom, rough=.7, metal=metal); nt, N, L, p = arbre(m); v = ech(nt, obj(nt), 1/taille, (graine, graine*.37, graine*.71))
    c = mixc(nt, 1., image(nt, carte(aid, "diff"), v, False, boite=.25), teinte, "MULTIPLY"); L.new(c, p.inputs["Base Color"]); L.new(ramp(nt, image(nt, carte(aid, "rough"), v, boite=.25), 0, 1, .35, .95), p.inputs["Roughness"]); relief(m, image(nt, carte(aid, "disp"), v, boite=.25), rel)
    return salir(m, sale, dessus, bas, tourne=tourne, graine=graine)
def peinture_usee(nom, couleur, aid="rusty_metal_04", taille=1.0, usure=.5, sale=.45, dessus=.6, bas=None, tourne=False, brillant=.42, graine=0., rel=.0014):
    """peinture passée sur tôle : la photo de rouille n'apparaît que par plaques (bruit + arêtes)."""
    m = material(nom, rough=brillant); nt, N, L, p = arbre(m); o = obj(nt); v = ech(nt, o, 1/taille, (graine, graine*.37, graine*.71)); r = image(nt, carte("rusty_metal_05", "diff"), v, False, boite=.25); g = image(nt, carte(aid, "diff"), v, False, boite=.25)
    n = bruit(nt, ech(nt, o, 1., (graine,)*3), 2.3, 9., .4, .68); gris = node(nt, "ShaderNodeRGBToBW", {0: g}).outputs[0]; ecl = ramp(nt, math_(nt, "ADD", math_(nt, "MULTIPLY", n, .8), math_(nt, "MULTIPLY", gris, -.55)), .44-.30*usure, .50-.30*usure, 0, 1)
    pale = mixc(nt, ramp(nt, bruit(nt, o, 1.1, 5.), .35, .7), couleur, tuple(min(1, c*1.5+.03) for c in couleur)); L.new(mixc(nt, ecl, pale, mixc(nt, .5, r, (.12, .045, .02))), p.inputs["Base Color"])
    L.new(node(nt, "ShaderNodeMix", {0: ecl, 2: math_(nt, "ADD", ramp(nt, bruit(nt, o, 7., 6.), .3, .7, -.08, .14), brillant), 3: .85}).outputs[0], p.inputs["Roughness"]); relief(m, math_(nt, "SUBTRACT", 1., ecl), .0006); relief(m, image(nt, carte(aid, "disp"), v, boite=.25), rel*.4)
    return salir(m, sale, dessus, bas, tourne=tourne, graine=graine)
def caoutchouc(nom="gomme", poudre=1.):
    m = material(nom, (.022, .020, .019), .78, Specular_IOR_Level=.38 if poudre == 1 else 0.); nt, N, L, p = arbre(m); o = obj(nt); q = sep(nt, o); r = math_(nt, "SQRT", math_(nt, "ADD", math_(nt, "MULTIPLY", q[1], q[1]), math_(nt, "MULTIPLY", q[2], q[2]))); creux = lire_attr(nt, "creux")
    n1, n2, n3 = bruit(nt, o, 5.5, 8., .5, .64), bruit(nt, o, 38., 5.), bruit(nt, o, 160., 3.)
    # poussière : dans les creux, en cerne près de la jante, à l'épaule ; frottée sur les reliefs
    f = math_(nt, "ADD", math_(nt, "MULTIPLY", creux, .85), math_(nt, "MULTIPLY", ramp(nt, n1, .42, .72, doux=True), .27)); f = math_(nt, "ADD", f, math_(nt, "MULTIPLY", ramp(nt, r, .44, .515), ramp(nt, n1, .3, .6, .16, .60))); f = math_(nt, "ADD", f, math_(nt, "MULTIPLY", ramp(nt, r, .345, .275), .48)); f = math_(nt, "MULTIPLY", f, ramp(nt, n2, .25, .62, .55, 1.05)); f = math_(nt, "MULTIPLY", math_(nt, "MINIMUM", f, .93), poudre)
    c = mixc(nt, ramp(nt, n2, .3, .7), LAT, tuple(v*1.5 for v in LAT)); gomme = mixc(nt, ramp(nt, n1, .4, .7), (.017, .016, .016), (.042, .038, .035)); L.new(mixc(nt, f, gomme, c), p.inputs["Base Color"]); L.new(ramp(nt, f, 0, .8, .60, .95), p.inputs["Roughness"])
    return relief(relief(m, n3, .0008, .8), n2, .0016, .8)
def terre_seche(nom="boue"):
    m = material(nom, LAT, .95, Specular_IOR_Level=.2); nt, N, L, p = arbre(m); o = obj(nt); n = bruit(nt, o, 26., 7., .4); L.new(mixc(nt, ramp(nt, n, .3, .7), tuple(v*.70 for v in LAT), tuple(v*1.5 for v in LAT)), p.inputs["Base Color"]); return relief(m, n, .004)
def futs():
    """fûts de 200 litres : couleur par objet, rouille aux joncs, coulures noires depuis le bord, poussière sur le couvercle."""
    m = material("fut", rough=.5); nt, N, L, p = arbre(m); o = obj(nt); q = sep(nt, o); oi = node(nt, "ShaderNodeObjectInfo"); rnd = oi.outputs["Random"]; uv = node(nt, "ShaderNodeTexCoord").outputs["UV"]; D = os.path.join(LIB, "model", "barrel_03", "textures")
    d = image(nt, D+"/barrel_03_diff_2k.jpg", uv, False); lum = ramp(nt, node(nt, "ShaderNodeRGBToBW", {0: d}).outputs[0], .0, .24, 0, 2., ); dec = math_(nt, "MULTIPLY", rnd, 17.); ov = node(nt, "ShaderNodeVectorMath", {0: o, 1: node(nt, "ShaderNodeCombineXYZ", {0: dec, 1: dec, 2: dec}).outputs[0]}, operation="ADD").outputs[0]
    c = mixc(nt, 1., oi.outputs["Color"], node(nt, "ShaderNodeCombineColor", {0: lum, 1: lum, 2: lum}).outputs[0], "MULTIPLY"); n1, n2 = bruit(nt, ov, 3.2, 9., .5, .66), bruit(nt, ov, 19., 5.); c = mixc(nt, ramp(nt, bruit(nt, ov, 1.4, 4.), .40, .75, 0, .30), c, (.42, .40, .36))
    # jonc : cote z la plus proche de 0, 0,31, 0,62, 0,93
    zj = math_(nt, "ABSOLUTE", math_(nt, "SUBTRACT", math_(nt, "FRACT", math_(nt, "MULTIPLY_ADD", q[2], 1/.31, .5)), .5)); jon = ramp(nt, zj, .10, .02); rou = ramp(nt, math_(nt, "ADD", n1, math_(nt, "MULTIPLY", jon, .13)), .58, .66)
    r = image(nt, carte("rusty_metal_05", "diff"), ech(nt, ov, 1.3), False, boite=.25); c = mixc(nt, rou, c, r)
    ecl_ = ramp(nt, math_(nt, "ADD", math_(nt, "MULTIPLY", bruit(nt, ov, 17., 8., .3, .7), .7), math_(nt, "MULTIPLY", n1, .3)), .575, .605); c = mixc(nt, math_(nt, "MULTIPLY", ecl_, .85), c, mixc(nt, ramp(nt, n2, .4, .6), (.10, .040, .018), (.30, .27, .22)))
    ang = node(nt, "ShaderNodeMath", {0: q[0], 1: q[1]}, operation="ARCTAN2").outputs[0]; vc = node(nt, "ShaderNodeCombineXYZ", {0: math_(nt, "ADD", math_(nt, "MULTIPLY", ang, 5.), dec), 1: math_(nt, "MULTIPLY", q[2], .55), 2: 0.}).outputs[0]
    cou = math_(nt, "MULTIPLY", ramp(nt, bruit(nt, vc, .85, 3., .6), .60, .70, doux=True), ramp(nt, math_(nt, "ADD", q[2], math_(nt, "MULTIPLY", math_(nt, "SUBTRACT", n1, .5), 1.3)), .42, .86, doux=True)); c = mixc(nt, math_(nt, "MULTIPLY", cou, .72), c, (.030, .018, .011)); lien(nt, c, p.inputs["Base Color"])
    rg = image(nt, D+"/barrel_03_rough_2k.jpg", uv); rg = node(nt, "ShaderNodeMix", {0: rou, 2: ramp(nt, rg, 0, 1, .22, .75), 3: .85}).outputs[0]; lien(nt, node(nt, "ShaderNodeMix", {0: cou, 2: rg, 3: .28}).outputs[0], p.inputs["Roughness"])
    nm = node(nt, "ShaderNodeNormalMap", {"Color": image(nt, D+"/barrel_03_nor_gl_2k.exr", uv), "Strength": 1.}); L.new(nm.outputs[0], p.inputs["Normal"]); relief(m, n2, .0010, .5)
    return salir(m, .30, .62, (0., .5, .45), taille=4.)
def bouteille(nom):
    """bouteille de gaz fatiguée : peinture passée et farinée par plaques, rouille au pied, à l'épaule et dans les chocs, coulures, poussière ; chaque bouteille a son décalage et sa teinte."""
    m = material("bouteille_"+nom, rough=.55, Specular_IOR_Level=.35); nt, N, L, p = arbre(m); uv = node(nt, "ShaderNodeTexCoord").outputs["UV"]; D = os.path.join(LIB, "model", "propane_tank", "textures"); o = obj(nt); z = sep(nt, o)[2]
    rnd = node(nt, "ShaderNodeObjectInfo").outputs["Random"]; dec = math_(nt, "MULTIPLY", rnd, 23.); ov = node(nt, "ShaderNodeVectorMath", {0: o, 1: node(nt, "ShaderNodeCombineXYZ", {0: dec, 1: dec, 2: dec}).outputs[0]}, operation="ADD").outputs[0]; n1, n2, n3 = bruit(nt, ov, 5., 8., .5, .66), bruit(nt, ov, 26., 7., .3, .68), bruit(nt, ov, 2.6, 5.)
    c = image(nt, N3+"/bouteille_%s.png" % nom, uv, False); k = ramp(nt, math_(nt, "MULTIPLY_ADD", n3, .55, math_(nt, "MULTIPLY", rnd, .45)), .25, .75, .55, 1.02); c = mixc(nt, 1., c, node(nt, "ShaderNodeCombineColor", {0: k, 1: k, 2: k}).outputs[0], "MULTIPLY")
    c = mixc(nt, ramp(nt, n1, .36, .70, .22, .62), c, {"bleu": (.085, .115, .140), "vert": (.090, .115, .080), "orange": (.300, .125, .040)}[nom])                          # peinture farinée, moins vive
    zone = math_(nt, "ADD", ramp(nt, z, .13, .02, 0, .17), ramp(nt, z, .37, .47, 0, .10)); t = math_(nt, "ADD", math_(nt, "ADD", math_(nt, "MULTIPLY", n1, .55), math_(nt, "MULTIPLY", n2, .45)), zone); rou = ramp(nt, t, .575, .63)
    r = image(nt, carte("rusty_metal_05", "diff"), ech(nt, ov, 2.2), False, boite=.25); c = mixc(nt, math_(nt, "MULTIPLY", ramp(nt, t, .53, .58), .55), c, (.055, .030, .018)); c = mixc(nt, rou, c, r)
    ang = node(nt, "ShaderNodeMath", {0: sep(nt, o)[0], 1: sep(nt, o)[1]}, operation="ARCTAN2").outputs[0]; vc = node(nt, "ShaderNodeCombineXYZ", {0: math_(nt, "ADD", math_(nt, "MULTIPLY", ang, 4.), dec), 1: math_(nt, "MULTIPLY", z, .9), 2: 0.}).outputs[0]; cou = math_(nt, "MULTIPLY", ramp(nt, bruit(nt, vc, 1.3, 3., .5), .57, .70, doux=True), ramp(nt, z, .08, .42, .15, 1.)); c = mixc(nt, math_(nt, "MULTIPLY", cou, .60), c, (.045, .022, .012)); lien(nt, c, p.inputs["Base Color"])
    rg = ramp(nt, image(nt, D+"/propane_tank_rough_2k.exr", uv), 0, 1, .40, .98); lien(nt, node(nt, "ShaderNodeMix", {0: rou, 2: rg, 3: .9}).outputs[0], p.inputs["Roughness"]); L.new(math_(nt, "MULTIPLY", image(nt, D+"/propane_tank_metal_2k.exr", uv), .6), p.inputs["Metallic"]); L.new(node(nt, "ShaderNodeNormalMap", {"Color": image(nt, D+"/propane_tank_nor_gl_2k.exr", uv)}).outputs[0], p.inputs["Normal"]); relief(m, n2, .0010, .6)
    return salir(m, .42, .60, (0., .30, .60), taille=5.)

# ================================================================ roue 10.00-20
def pneu(mat, col):
    d = [(.098, .262), (.110, .266), (.120, .283), (.130, .312), (.1365, .348), (.1385, .384), (.1365, .418), (.132, .448), (.1275, .473), (.1225, .491), (.113, .505), (.100, .5135), (.082, .5185), (.055, .5222), (.028, .5243), (0, .525)]; d = np.array(d+[(-a, r) for a, r in d[-2::-1]])
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(d, axis=0).T))]; ns, nt_ = 176, 960; t = np.linspace(0, s[-1], ns); from numpy import interp
    A, R = interp(t, s, d[:, 0]), interp(t, s, d[:, 1]); A = np.convolve(np.pad(A, 2, "edge"), np.ones(5)/5, "valid"); R = np.convolve(np.pad(R, 2, "edge"), np.ones(5)/5, "valid"); dA, dR = np.gradient(A), np.gradient(R); l = np.hypot(dA, dR); na, nr = dR/l, -dA/l                      # normale vers l'extérieur
    if (nr*(R-.40)).sum() < 0: na, nr = -na, -nr
    th = np.arange(nt_)*math.tau/nt_; TH, AA = np.meshgrid(th, A, indexing="ij"); RR = np.broadcast_to(R, TH.shape); NP = 44; P = math.tau/NP; e = lambda x, w, b: K.lis(w/2-np.abs(x), -b, b)
    cote = np.sign(AA); ph = (TH/P+np.where(cote > 0, 0, .5)+.30*np.abs(AA)/.12*cote) % 1.0-.5                                             # sculpture usée : pavés d'épaule en quinconce, sillon central en zigzag
    ep = e(ph, .36, .035)*K.lis(np.abs(AA), .036, .046)*K.lis(RR, .472, .486); tri = np.abs((TH/P*1.0) % 1.0-.5)*2; zg = e(AA-(.018*(tri*2-1)), .011, .0025)*K.lis(RR, .51, .515); lam = e((TH/P*3) % 1.0-.5, .10, .03)*K.lis(.034-np.abs(AA), 0, .006)*K.lis(RR, .51, .515)*.35
    creux = np.maximum(np.maximum(ep, zg), lam); dep = -.0095*creux; fl = K.lis(.470-RR, 0, .004)
    for r0, h, w in ((.462, .0022, .0045), (.345, .0016, .0035), (.300, .0022, .004), (.284, -.002, .004)): dep = dep+h*np.exp(-((RR-r0)/w)**2)*(np.abs(AA) > .09)
    dep = dep+.0009*np.sin(TH*180)*np.exp(-((RR-.452)/.006)**2)*fl; X, Y = AA*8+3*np.cos(TH)*RR*4, RR*np.sin(TH)*4; dep = dep+.0030*(K.fbm(X+50, Y+50, 1.1, 71, 3)-.5)+.0012*(K.fbm(X*3+90, Y*3+20, 3.0, 75, 3)-.5)
    coupe = np.zeros_like(TH)
    for _ in range(26): c0, r0, a_, L_ = rng.random()*6.283, rng.uniform(.40, .50), rng.normal(0, .5), rng.uniform(.008, .03); u = (TH-c0+math.pi) % math.tau-math.pi; x, y = u*RR, RR-r0; xr, yr = x*math.cos(a_)+y*math.sin(a_), -x*math.sin(a_)+y*math.cos(a_); coupe = np.maximum(coupe, np.exp(-(xr/L_)**2-(yr/.0016)**2)*(AA > .05))
    dep -= .0025*coupe; creux = np.maximum(creux, .8*coupe); RR = RR+dep*nr; AA = AA+dep*na; V = np.stack([AA, RR*np.sin(TH), RR*np.cos(TH)], -1).reshape(-1, 3); i = np.arange(nt_)[:, None]; j = np.arange(ns-1)[None]; a = i*ns+j; b = ((i+1) % nt_)*ns+j
    F = np.stack([a, b, b+1, a+1], -1).reshape(-1, 4); me = bpy.data.meshes.new("pneu"); me.from_pydata([tuple(v) for v in V], [], F.tolist()); me.materials.append(mat); me.polygons.foreach_set("use_smooth", [True]*len(me.polygons)); me.update(); o = link(bpy.data.objects.new("pneu", me), col); attribut(o, "creux", creux); return o
def jante(mats, col, avant=False):
    """jante à cercle : gouttière profonde, voile à six ajours, huit écrous, moyeu, valve. Axe +x = vers l'extérieur ; la face d'appui est au fond."""
    JAUNE, ROUILLE, BOUE, NOIR = mats; G = Lot()
    G.tour([(.108, .262), (.1125, .2655), (.1165, .273), (.117, .282), (.1135, .2875), (.1085, .287), (.106, .281), (.104, .272), (.098, .2595), (.090, .2505), (.078, .2475), (.040, .2455), (-.030, .2440), (-.088, .2445), (-.104, .250), (-.110, .262)], 128)
    c0 = 2.6/57.3; G.tour([(.1085, .2615), (.1215, .2615), (.1255, .2645), (.1265, .270), (.1245, .2765), (.1195, .280), (.1125, .2805), (.1085, .278)], 150, a0=c0, a1=math.tau-c0, ferme=True, mat=0)                              # cercle de verrouillage fendu
    b = G.objet("jante_fer", JAUNE, angle=30, col=col)
    D = Lot(); face = [(-.040, .2432), (-.047, .2395), (-.060, .2320), (-.080, .2215), (-.104, .2085), (-.126, .1945), (-.143, .1800), (-.1520, .1680), (-.1555, .1560), (-.1565, .1450), (-.1565, .0800)]; dos = [(a-.0095, r+.0005) for a, r in face[::-1]]; D.tour(face+dos, 144, ferme=True)
    v = D.objet("voile", JAUNE, angle=30, col=col)
    T = Lot()
    for q in range(6):                                                    # ajours oblongs
        t = q*math.tau/6+.26; n = 20; u = np.arange(n)*math.tau/n; lx, lr = .0165, .0135; px = np.where(np.cos(u) >= 0, lx, -lx)+lr*np.cos(u)*1.15; py = lr*1.12*np.sin(u); rr, tt = .2080+py, t+px/.208; V = [(a, r*math.sin(w), r*math.cos(w)) for a in (-.20, -.02) for r, w in zip(rr, tt)]
        T.ajoute(V, [tuple(range(n))[::-1], tuple(range(n, 2*n))]+[(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)])
    k = T.objet("ajours", NOIR, lisse=False); m = v.modifiers.new("ajours", "BOOLEAN"); m.object, m.solver, m.operation = k, "EXACT", "DIFFERENCE"; bv = v.modifiers.new("b", "BEVEL"); bv.width, bv.segments, bv.limit_method, bv.angle_limit = .0022, 2, "ANGLE", math.radians(50); applique(v); bpy.data.objects.remove(k); v.data.polygons.foreach_set("use_smooth", [True]*len(v.data.polygons)); v.data.set_sharp_from_angle(angle=math.radians(38))
    if avant:                                                             # roue avant simple : le voile bombe vers l'extérieur, moyeu et écrous de ce côté-là
        H = Lot(); H.tour([(.160, .112), (.166, .110), (.190, .100), (.225, .094), (.232, .088), (.236, .070), (.250, .064), (.256, .052), (.257, 0)], 64, sens=-1, mat=0)
        for q in range(8): t = q*math.tau/8+.10; y, z = .1375*math.sin(t), .1375*math.cos(t); H.ecrou((-.165, y, z), .0192, .0235, "x", rng.random()*6.28, sens=-1, mat=1); H.tour([(.188, .0098), (.204, .0096), (.207, 0)], 12, loc=(0, y, z), sens=-1, mat=1)
        h = H.objet("moyeu_av", [ROUILLE, JAUNE], angle=32, col=col); N_ = Lot(); N_.tour([(-.02, .243), (-.02, .10), (-.02, 0)], 40, sens=-1); return [b, v, h, N_.objet("fond_av", NOIR, col=col)]
    H = Lot(); H.tour([(-.160, .114), (-.138, .112), (-.131, .1060), (-.060, .0990), (-.020, .0935), (.030, .0915), (.034, .0960), (.050, .0960), (.053, .0930), (.054, .0600), (.0565, .0555), (.092, .0540), (.098, .0495), (.101, .0350), (.1015, .0)], 80, mat=0)
    for q in range(8):
        t = q*math.tau/8+.10; y, z = .1375*math.sin(t), .1375*math.cos(t)
        H.tour([(-.1565, .0265), (-.1500, .0255), (-.1480, .0205)], 20, loc=(0, y, z), mat=1); H.ecrou((-.150, y, z), .0192, .0235, "x", rng.random()*6.28, mat=1); H.tour([(-.128, .0098), (-.1130+rng.uniform(-.004, .004), .0096), (-.1100, .0075), (-.1095, 0)], 12, loc=(0, y, z), mat=1)
    for q in range(8):
        t = q*math.tau/8+.49; y, z = .0765*math.sin(t), .0765*math.cos(t); H.ecrou((.0525, y, z), .0112, .0095, "x", rng.random()*6.28, mat=1); H.tour([(.060, .0052), (.0655+rng.uniform(-.001, .002), .0050), (.067, 0)], 10, loc=(0, y, z), mat=1)
    H.ecrou((.1005, 0, 0), .0150, .0085, "x", .3, mat=1)
    H.tube([(-.055, .2300, .0), (-.030, .2360, 0), (.020, .2385, 0), (.070, .2365, .002)], .0045, 10, mat=1); H.tube([(.066, .2367, .002), (.086, .2360, .003)], .0062, 10, mat=1)
    h = H.objet("moyeu", [ROUILLE, JAUNE], angle=32, col=col)
    # boue séchée tassée dans l'angle du voile et de la gouttière
    B = Lot(); nt_, na = 220, 9; th = np.arange(nt_)*math.tau/nt_; V = []; 
    for j in range(na):
        u = j/(na-1); a = -.052+.085*u; ep = .016*np.clip(K.fbm(np.cos(th)*2.6+9, np.sin(th)*2.6+a*30+9, 1.0, 81, 4)*1.9-.72, 0, 1)*math.sin(math.pi*min(1, u*.9+.12))-.0012; r = .2447-ep; V.append(np.stack([np.full(nt_, a), r*np.sin(th), r*np.cos(th)], 1))
    B.ajoute(np.concatenate(V), [(j*nt_+i, (j+1)*nt_+i, (j+1)*nt_+(i+1) % nt_, j*nt_+(i+1) % nt_) for j in range(na-1) for i in range(nt_)]); b2 = B.objet("boue", BOUE, col=col, angle=60)
    N_ = Lot(); N_.tour([(-.185, .245), (-.19, .10), (-.19, 0)], 40); f = N_.objet("fond", NOIR, col=col); return [b, v, h, b2, f]

# ================================================================ camion
def construit():
    S = bpy.context.scene; A = {}
    RID, BRUT, PLAN = bois_ridelle(), bois_brut(), bois_brut("bois_travers", "x", (.50, .42, .36)); FER = tole_rouillee("fer_rouille", sale=.45, bas=(1.05, 1.30, .35)); CHASSIS = tole_rouillee("chassis", teinte=(.30, .27, .26), sale=.62, dessus=.8, metal=.1, graine=3.)
    BLEU = peinture_usee("fer_bleu", (.030, .075, .110), usure=.42, sale=.42, graine=1.3); AILE = peinture_usee("aile", (.050, .095, .120), usure=.62, sale=.55, dessus=.8, bas=(.55, 1.12, .55), graine=5.1); CAB = peinture_usee("cabine", (.050, .092, .094), usure=.42, sale=.46, dessus=.45, bas=(1.0, 1.7, .5), brillant=.34, graine=8.7)
    JAUNE = peinture_usee("jante", (.46, .36, .20), usure=.56, sale=.62, dessus=0, tourne=True, brillant=.5, taille=.55, graine=2.1); MOYEU = tole_rouillee("moyeu", teinte=(.75, .7, .65), sale=.55, tourne=True, taille=.45, graine=4.4); GOMME = caoutchouc(); BOUE = terre_seche(); NOIR = material("noir", (.006, .005, .005), 1.)
    TOILE_ = material("sangle", (.30, .20, .055), .9); salir(TOILE_, .55, .4, taille=9.); ACIER = tole_rouillee("chaine", "rusty_metal_02", .3, (.45, .40, .36), sale=.35, metal=.7)
    caisse = link(bpy.data.objects.new("caisse", None)); A["caisse"] = caisse; piece = []
    def P(o, parent=caisse): o.parent = parent; piece.append(o); return o
    # ---- roues : une collection pneu + jante, posée six fois
    cr = bpy.data.collections.new("roue"); pn = pneu(GOMME, cr); jante((JAUNE, MOYEU, BOUE, NOIR), cr); A["roues"] = []; cv = bpy.data.collections.new("roue_av"); ETAT = rng.bit_generator.state; pneu(caoutchouc("gomme_av", .42), cv); rng.bit_generator.state = ETAT; jante((JAUNE, MOYEU, BOUE, NOIR), cv, True)
    for nom, cote, y, xs in (("ar_d", 1, 0, (K.X_EXT, K.X_INT)), ("ar_g", -1, 0, (K.X_EXT, K.X_INT)), ("av_d", 1, K.EMPAT, (.985,)), ("av_g", -1, K.EMPAT, (.985,))):
        e = link(bpy.data.objects.new("essieu_"+nom, None)); A["roues"].append((e, cote, y))
        for i, x in enumerate(xs):
            q = link(bpy.data.objects.new("roue_"+nom+str(i), None)); q.instance_type, q.instance_collection = "COLLECTION", cr if len(xs) == 2 else cv; q.parent = e; ext = (i == 0 and len(xs) == 2); q.location = (cote*x, 0, 0); q.rotation_euler = (rng.random()*6.28 if i else (.35 if cote > 0 else 1.9), 0, 0 if (cote > 0) == ext else math.pi)
    # ---- pont arrière et lames (suivent les roues)
    E = Lot(); E.tour([(-.62, .062), (-.26, .070), (-.19, .125), (-.12, .185), (0, .205), (.12, .185), (.19, .125), (.26, .070), (.62, .062)], 36); 
    for s in (-1, 1):
        E.tour([(.50*s-.0, .15), (.60*s, .19), (.66*s, .205)], 32, sens=1)
        for k in range(8):
            L_ = .72-.075*k; y = np.linspace(-L_, L_, 15); z = .115+.013*k-.012*0+.10*(y/.72)**2-.0; V = np.array([(s*.50+a*.04, yy, zz-b*.0062) for yy, zz in zip(y, z-k*0) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]); F = [(4*i+j, 4*i+(j+1) % 4, 4*i+4+(j+1) % 4, 4*i+4+j) for i in range(14) for j in range(4)]+[(3, 2, 1, 0), (56, 57, 58, 59)]; V[:, 2] = V[:, 2]*1.0-.026*0; E.ajoute(V, F)
        for y in (-.07, .07): E.tube([(s*.45, y, -.08), (s*.45, y, .23), (s*.50, y, .245), (s*.55, y, .23), (s*.55, y, -.08)], .010)
    pont = E.objet("pont", CHASSIS); A["pont"] = pont
    # ---- châssis, traverses, plancher
    C = Lot()
    for s in (-1, 1): C.boite((.008, 7.3, .225), (s*.46, 2.15, .905)); C.boite((.075, 7.3, .010), (s*.425, 2.15, 1.013)); C.boite((.075, 7.3, .010), (s*.425, 2.15, .797)); C.boite((.09, 5.25, .085), (s*.425, 1.12, 1.063))
    for y in (-1.40, -.62, .70, 1.9, 3.1, 4.4, 5.7): C.boite((.86, .07, .16), (0, y, .905))
    C.tube([(0, .25, .55), (0, 2.0, .66), (0, 4.0, .78)], .045, 14); C.tube([(.25, 4.6, .62), (.28, 2.9, .60), (.30, 1.6, .58), (.34, .95, .60), (.52, .75, .64), (.62, .66, .66)], .032, 12)
    P(C.objet("chassis", CHASSIS, .0025, 1))
    B = Lot()
    for i in range(9): B.boite((2.30, .075, .095), (0, -1.40+i*.635, 1.158))
    P(B.objet("traverses", PLAN, .004, 1)); B = Lot(); x = -1.165
    while x < 1.15: w = min(rng.uniform(.145, .165), 1.165-x); B.boite((w-.007, 5.22+rng.normal(0, .01), .036), (x+w/2, 1.12+rng.normal(0, .006), 1.232+rng.normal(0, .0015)), rotm(0, rng.normal(0, .006), rng.normal(0, .0008))); x += w
    P(B.objet("plancher", BRUT, .003, 1))
    # ---- longeron de rive, poteaux, crochets à corde
    G = Lot()
    for s in (-1, 1):
        G.boite((.008, 5.32, .128), (s*1.232, 1.125, 1.180)); G.boite((.060, 5.32, .008), (s*1.203, 1.125, 1.241)); G.boite((.060, 5.32, .008), (s*1.203, 1.125, 1.119))
        for y in np.arange(-1.2, 3.6, .56): y = y+rng.normal(0, .01); G.tube([(s*1.236, y, 1.150), (s*1.262, y, 1.148), (s*1.268, y, 1.128), (s*1.266, y+.012, 1.090), (s*1.262, y+.035, 1.080), (s*1.258, y+.052, 1.092)], .0065, 8)
        for y in (-1.505, .54, 3.755):
            z1 = 1.905+rng.normal(0, .006); G.boite((.052, .076, z1-1.10), (s*1.214, y, (z1+1.10)/2), rotm(rng.normal(0, .004), rng.normal(0, .006), 0)); G.boite((.006, .115, .20), (s*1.240, y, 1.215))
            for dy in (-.04, .04):
                for z in (1.15, 1.275): G.ecrou((s*1.243, y+dy, z), .0105, .009, "x", rng.random()*6, s)
    for y in (-1.545, 3.795): G.boite((2.46, .008, .128), (0, y, 1.180))
    P(G.objet("rive", FER, .0022, 2))
    # ---- ridelles : quatre planches par panneau, un peu voilées, bouts inégaux
    R = Lot(); BA = Lot(); Q = Lot(); clous = np.load(N3+"/clous.npy"); pas, hp = .153, .147
    def planche(y0, y1, z0, s):
        n = 44; y = np.linspace(y0+rng.normal(0, .004), y1+rng.normal(0, .004), n); a, b, c = rng.random(3)*6.28; dx = .0042*np.sin(y*1.3+a)+.0020*np.sin(y*3.1+b)+rng.normal(0, .0015); dz = .0022*np.sin(y*1.1+c)+rng.normal(0, .001); tw = .010*np.sin(y*.8+b); k = .0032; xo, xi = 1.226, 1.199
        sec = [(xo, z0+k), (xo, z0+hp-k), (xo-k, z0+hp), (xi+k, z0+hp), (xi, z0+hp-k), (xi, z0+k), (xi+k, z0), (xo-k, z0)]; V = np.array([(s*(x_+d+t*(z-z0-hp/2)), yy, z+e) for yy, d, e, t in zip(y, dx, dz, tw) for x_, z in sec]); F, M = [], []
        for i in range(n-1):
            for j in range(8): f = (i*8+j, i*8+(j+1) % 8, i*8+8+(j+1) % 8, i*8+8+j); (R if (s > 0 and j in (0, 1, 7)) else BA).F.append(None); (R if (s > 0 and j in (0, 1, 7)) else BA).F.pop(); F.append(f if s < 0 else f[::-1]); M.append(0 if (s > 0 and j in (0, 1, 7)) else 1)
        F += [tuple(range(8)), tuple(range((n-1)*8, n*8))[::-1]]; M += [1, 1]; R.V.append(V); R.F += [tuple(i+R.n for i in f) for f in F]; R.M += M; R.n += len(V)
    for s in (1, -1):
        for a, b in K.SECT:
            for p in range(4): planche(a, b, K.RID[0]+p*pas, s)
            for yb in np.linspace(a+.10, b-.10, 3 if b-a < 2.5 else 4): BA.boite((.042, .062, .60), (s*1.176, yb, 1.553), rotm(rng.normal(0, .004), 0, 0))
    P(R.objet("ridelle", [RID, BRUT], angle=40)); P(BA.objet("tasseaux", BRUT, .003, 1))
    for yb, zb in clous: Q.tour([(0, .0115), (.0022, .0108), (.0042, .0075), (.0050, 0)], 10, loc=(1.2265+.003, yb, zb))
    for a, b in K.SECT:                                                     # charnières plates sur la planche du bas
        for yh in (a+.30, b-.34):
            Q.boite((.005, .050, .135), (1.2325, yh, 1.318), rotm(rng.normal(0, .02))); Q.tube([(1.236, yh-.034, 1.247), (1.236, yh+.034, 1.247)], .0095, 12)
            for z in (1.285, 1.345): Q.ecrou((1.235, yh, z), .0095, .007, "x", rng.random()*6)
    for z in (1.40, 1.70): Q.tube([(1.240, .47, z), (1.262, .485, z+.004), (1.266, .54, z), (1.262, .60, z-.004), (1.240, .612, z)], .0055, 8)               # verrous
    P(Q.objet("ferrures", FER, 0))
    # ---- aile arrière : arc de tôle cabossé, bord roulé, pattes
    W = Lot(); n, m = 60, 16; t = np.radians(np.linspace(14, 172, n)); xx = np.linspace(.575, 1.238, m); T_, X_ = np.meshgrid(t, xx, indexing="ij"); r = .590+.006*vit(X_*2.2, T_*1.4, 0*T_, 3)+.0022*vit(X_*6, T_*5, 0*T_, 4); r -= .024*np.exp(-((T_-1.98)/.13)**2-((X_-1.20)/.09)**2)      # deux gros coups
    V = np.stack([X_, r*np.cos(T_), .525+r*np.sin(T_)], -1).reshape(-1, 3); W.ajoute(V, [(i*m+j, i*m+j+1, i*m+m+j+1, i*m+m+j) for i in range(n-1) for j in range(m-1)]); W.tube(V.reshape(n, m, 3)[:, -1], .0085, 10); W.ajoute(np.concatenate([V.reshape(n, m, 3)[:, -1], V.reshape(n, m, 3)[:, -1]*np.array([1, .957, 1.])+np.array([0, 0, -.026*0])-np.stack([0*t, 0*t, .024*np.sin(t)], 1)]), [(i, i+1, n+i+1, n+i) for i in range(n-1)]); W.tube(V.reshape(n, m, 3)[0], .006, 8); W.tube(V.reshape(n, m, 3)[-1], .006, 8)
    o = W.objet("aile", AILE, angle=60); so = o.modifiers.new("ep", "SOLIDIFY"); so.thickness = .002; P(o); o2 = link(bpy.data.objects.new("aile_g", o.data)); o2.scale[0] = -1; P(o2)
    Z = Lot(); Z.tube([(.62, .10, 1.10), (.62, .10, 1.13)], .01)
    # ---- réservoir de carburant, bouteille d'air, coffre
    U = Lot(); U.boite((.50, .92, .42), (.80, 1.74, .775)); o = U.objet("reservoir", BLEU, .055, 5); P(o); U = Lot()
    for y in (1.45, 2.02): U.boite((.512, .042, .432), (.80, y, .775)); 
    o = U.objet("sangles_reservoir", FER, .056, 5); P(o); U = Lot(); U.tour([(.985, .046), (1.006, .046), (1.012, .040), (1.012, 0)], 24, "z", (.92, 1.36, 0)); U.tour([(.66, .0), (.665, .06), (.69, .098), (.72, .112), (1.12, .112), (1.15, .098), (1.175, .06), (1.18, 0)], 32, "y", (.70, 0, .83)); U.boite((.02, .05, .26), (.70, .80, .93)); U.boite((.02, .05, .26), (.70, 1.05, .93)); P(U.objet("air", CHASSIS))
    # ---- feu arrière, traverse, crochet
    U = Lot(); U.boite((2.30, .06, .11), (0, -1.50, 1.045)); U.tour([(-1.545, .062), (-1.560, .062), (-1.566, .056)], 28, "y", (1.02, 0, 1.045), sens=1); P(U.objet("traverse_ar", FER, .003, 2)); U = Lot(); U.tour([(-1.560, .054), (-1.572, .050), (-1.578, .03), (-1.580, 0)], 28, "y", (1.02, 0, 1.045)); P(U.objet("feu", material("feu", (.35, .012, .008), .18)))
    # ---- hayon arrière (planches brutes) et haie de cabine
    U = Lot()
    for p in range(4): U.boite((2.36, .027, hp), (0, -1.500+rng.normal(0, .002), K.RID[0]+p*pas+hp/2), rotm(0, rng.normal(0, .003), 0))
    P(U.objet("hayon", BRUT, .003, 1)); U = Lot()
    for x in (-1.10, -.37, .37, 1.10): U.tube([(x, 3.775, 1.13), (x, 3.775, 2.40)], .021, 14)
    U.tube([(-1.16, 3.775, 2.415), (1.16, 3.775, 2.415)], .024, 14); U.tube([(-1.12, 3.775, 1.98), (1.12, 3.775, 1.98)], .016, 12); P(U.objet("haie", BLEU))
    # ---- cabine : coque creuse, lunette arrière à droite seulement, pare-brise, vitre de portière
    U = Lot(); U.boite((2.16, 1.62, 1.86), (0, 4.68, 1.67)); o = U.objet("cabine", CAB, .15, 7); o.data.polygons.foreach_set("use_smooth", [True]*6); V = np.empty(24); o.data.vertices.foreach_get("co", V); V = V.reshape(-1, 3); h = V[:, 2] > 2; V[h, 0] *= .93; V[h & (V[:, 1] > 5), 1] -= .16; V[h & (V[:, 1] < 4.5), 1] += .05; o.data.vertices.foreach_set("co", V.ravel())
    sb = o.modifiers.new("dome", "SUBSURF"); sb.subdivision_type, sb.levels, sb.render_levels = "SIMPLE", 2, 2; applique(o); Vv = np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get("co", Vv); Vv = Vv.reshape(-1, 3); haut = K.lis(Vv[:, 2], 2.2, 2.6); Vv[:, 2] += haut*(.045*(1-(Vv[:, 0]/1.05)**2)*(1-((Vv[:, 1]-4.6)/.8)**2)+.006*vit(Vv[:, 0]*3, Vv[:, 1]*3, Vv[:, 2], 9)); Vv[:, 0] += .004*vit(Vv[:, 1]*3, Vv[:, 2]*3, 0*Vv[:, 0], 10); o.data.vertices.foreach_set("co", Vv.ravel())
    so = o.modifiers.new("ep", "SOLIDIFY"); so.thickness, so.offset = .035, -1; T = Lot(); T.boite((.62, .5, .36), (.47, 3.95, 2.22)); T.boite((1.76, .7, .56), (0, 5.42, 2.12)); T.boite((.5, .80, .50), (1.05, 4.62, 2.13)); T.boite((.5, .80, .50), (-1.05, 4.62, 2.13)); T.tour([(-1.4, .0), (-1.4, .605), (-.60, .605), (-.60, 0)], 72, loc=(0, K.EMPAT, .515)); T.tour([(.60, .0), (.60, .605), (1.4, .605), (1.4, 0)], 72, loc=(0, K.EMPAT, .515)); c = T.objet("baies", NOIR, .05, 4); applique(c); b = o.modifiers.new("baies", "BOOLEAN"); b.object, b.solver = c, "EXACT"; applique(o); bpy.data.objects.remove(c)
    o.data.polygons.foreach_set("use_smooth", [True]*len(o.data.polygons)); o.data.set_sharp_from_angle(angle=math.radians(40)); P(o)
    U = Lot()
    for s_ in (-1, 1):
        t0_, t1_ = -math.pi/2-.42, math.pi/2+.42; U.tour([(1.055, .600), (1.118, .604), (1.130, .611), (1.132, .620), (1.126, .628), (1.060, .636)], 64, loc=(0, K.EMPAT, .515), a0=t0_, a1=t1_, sens=s_); U.tour([(.60, 0), (.60, .604), (1.075, .604)], 64, loc=(0, K.EMPAT, .515), a0=t0_, a1=t1_, sens=-s_, mat=1)
        for (y_, z_, dy, dz) in ((3.985, 1.62, .010, 1.44), (5.135, 1.80, .010, 1.05), (4.10, .905, .24, .010)): U.boite((.012, dy, dz), (s_*(1.078 if z_ < 1.7 else 1.074), y_, z_), mat=1)
        U.tube([(s_*1.080, 4.12, 1.60), (s_*1.112, 4.125, 1.605), (s_*1.114, 4.16, 1.607), (s_*1.112, 4.235, 1.607), (s_*1.080, 4.24, 1.603)], .0085, 10, mat=2); U.boite((.006, .055, .075), (s_*1.082, 4.185, 1.595), mat=2)
        for z_ in (1.20, 1.98): U.tube([(s_*1.083, 5.12, z_-.05), (s_*1.083, 5.12, z_+.05)], .013, 10, mat=2)
        U.boite((.30, .34, .030), (s_*.98, 4.03, .565), mat=2); U.boite((.02, .03, .30), (s_*.90, 3.90, .70), mat=2); U.boite((.02, .03, .30), (s_*.90, 4.16, .70), mat=2)
    U.boite((2.36, .10, .20), (0, 5.72, .66), mat=2); U.boite((1.9, .16, .30), (0, 5.52, .92), mat=1); P(U.objet("carrosserie", [CAB, NOIR, FER], .003, 2))
    VERRE = material("vitre", (.75, .82, .80), .06, Transmission_Weight=1., Thin_Wall=True, IOR=1.5); nt, N, L, p = arbre(VERRE); bv_ = bruit(nt, obj(nt), 3., 7.); sale = math_(nt, "ADD", ramp(nt, bv_, .38, .78, .03, .17), math_(nt, "MULTIPLY", ramp(nt, sep(nt, obj(nt))[2], 2.02, 1.86), ramp(nt, bruit(nt, obj(nt), 11., 5.), .3, .7, .08, .42))); dif = node(nt, "ShaderNodeBsdfDiffuse", {0: (.30, .19, .12, 1)}); mx = node(nt, "ShaderNodeMixShader", {0: sale, 1: p.outputs[0], 2: dif.outputs[0]}); L.new(mx.outputs[0], next(n for n in N if n.type == "OUTPUT_MATERIAL").inputs[0])
    U = Lot(); U.boite((.66, .004, .40), (.47, 3.915, 2.22)); U.boite((1.80, .004, .60), (0, 5.40, 2.12), rotm(.10)); U.boite((.004, .84, .54), (1.035, 4.62, 2.13)); P(U.objet("vitres", VERRE)); U = Lot()
    y0 = 3.893; c = [(.47+a, y0, 2.22+b) for a, b in ((-.27, -.18), (.27, -.18), (.31, -.14), (.31, .14), (.27, .18), (-.27, .18), (-.31, .14), (-.31, -.14), (-.27, -.18))]; U.tube(c, .012, 8); P(U.objet("joint", GOMME if False else material("joint", (.012, .012, .012), .6)))
    U = Lot(); U.boite((1.9, .14, .75), (0, 4.28, 1.72), rotm(-.12)); P(U.objet("banquette", material("skai", (.05, .022, .014), .6), .05, 4))
    # ---- rétroviseur droit, gouttière, feux de gabarit, tuyau d'admission
    MR = [float(v) for v in os.environ.get("MIROIR", "-.005,.07").split(",")]                           # rétroviseur : il montre le chargement, la piste derrière et une bande de ciel (tourné vers la cabine, il n'attrapait que du blanc)
    U = Lot(); U.tube([(1.05, 5.22, 1.62), (1.20, 5.24, 1.66), (1.365, 5.22, 1.78), (1.385, 5.20, 1.95), (1.385, 5.20, 2.36), (1.33, 5.21, 2.44), (1.03, 5.16, 2.46)], .0105, 12); U.boite((.05, .03, .06), (1.385, 5.195, 2.15)); P(U.objet("bras", FER)); U = Lot(); U.boite((.190, .042, .345), (1.405, 5.165, 2.145), rotm(MR[0], 0, MR[1])); P(U.objet("retro", FER, .018, 4)); U = Lot(); U.boite((.166, .002, .318), tuple(np.array((1.405, 5.165, 2.145))+rotm(MR[0], 0, MR[1])@np.array((0, -.0226, 0))), rotm(MR[0], 0, MR[1])); g = P(U.objet("glace", material("glace", (.80, .84, .84), .035, 1.)))
    A["glace"] = g; U = Lot(); 
    for x in (-.62, .62): U.boite((.075, .05, .035), (x, 5.02, 2.655)); 
    P(U.objet("gabarits", material("orange", (.55, .16, .01), .3), .012, 3)); U = Lot(); U.tube([(1.012, 3.98, 2.44), (1.022, 4.6, 2.475), (1.012, 5.15, 2.44)], .012, 8); P(U.objet("gouttiere", CAB))
    # ---- bavette (pendule), chaîne de verrou
    U = Lot(); n = 9; z = np.linspace(0, -.74, n); V = np.array([(x, -.012*(k/8)**2+.010*math.sin(x*5), zz) for k, zz in enumerate(z) for x in np.linspace(-.315, .315, 12)]); U.ajoute(V, [(i*12+j, i*12+12+j, i*12+13+j, i*12+j+1) for i in range(n-1) for j in range(11)]); bav = U.objet("bavette", GOMME, angle=70); attribut(bav, "creux", np.clip(K.fbm(V[:, 0]*3+5, V[:, 2]*3+5, 1.5, 91, 4)*1.6-.45, 0, 1)); so = bav.modifiers.new("e", "SOLIDIFY"); so.thickness = .009; bav.location = (.905, -.705, 1.085); P(bav); A["bavette"] = bav
    def chaine(nom, n, loc, pas_=.030, f=.0042):
        U = Lot()
        for i in range(n): u = np.arange(17)*math.tau/16; a, b = .0095*np.cos(u), .0190*np.sin(u); c = np.stack([a if i % 2 else 0*a, 0*a if i % 2 else a, -pas_*i-.012+b], 1); U.tube(c, f, 7, bouts=False)
        U.tube([(0, 0, -pas_*n+.012), (0, .006, -pas_*n-.02), (0, .020, -pas_*n-.045), (0, .036, -pas_*n-.036), (0, .040, -pas_*n-.018)], .006, 8); o = U.objet(nom, ACIER); o.location = loc; P(o); return o
    A["chaines"] = [chaine("chaine_poteau", 9, (1.272, .555, 1.395)), chaine("chaine_ar", 11, (1.262, -1.49, 1.42)), chaine("chaine_av", 7, (1.268, 3.72, 1.58))]
    # ================================================================ chargement
    F0 = next(iter(ph_model("barrel_03", "2k").values())); F0.data.materials.clear(); F0.data.materials.append(futs()); A["charge"] = []; MEF = []
    f1 = link(bpy.data.objects.new("fut_fin", F0.data.copy())); [f1.data.attributes.remove(f1.data.attributes[a]) for a in ("custom_normal",) if a in f1.data.attributes]; sb = f1.modifiers.new("fin", "SUBSURF"); sb.subdivision_type, sb.levels, sb.render_levels = "SIMPLE", 2, 2; applique(f1); fin_ = f1.data.copy(); bpy.data.objects.remove(f1)
    for v_ in range(5):                                                   # cinq fûts cabossés différemment
        me = fin_.copy(); [me.attributes.remove(me.attributes[a]) for a in ("custom_normal",) if a in me.attributes]; Vf = np.empty(len(me.vertices)*3); me.vertices.foreach_get("co", Vf); Vf = Vf.reshape(-1, 3); rf = np.hypot(Vf[:, 0], Vf[:, 1]); mur = K.lis(rf, .20, .29); g_ = np.random.default_rng(500+v_)
        for _ in range(5): a_, zc, la_, ha_, pr_ = g_.random()*6.283, g_.uniform(.12, .84), g_.uniform(.05, .16), g_.uniform(.05, .13), g_.uniform(.006, .024); da = (np.arctan2(Vf[:, 1], Vf[:, 0])-a_+math.pi) % math.tau-math.pi; k_ = 1-pr_/.317*np.exp(-(da*.317/la_)**2-((Vf[:, 2]-zc)/ha_)**2)*mur; Vf[:, 0] *= k_; Vf[:, 1] *= k_
        me.vertices.foreach_set("co", Vf.ravel()); me.polygons.foreach_set("use_smooth", [True]*len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(38)); MEF.append(me)
    print("INFO fût :", len(F0.data.vertices), "→", len(fin_.vertices), "sommets, UV", [u.name for u in fin_.uv_layers], flush=True)
    TEINTES = [(.020, .085, .215), (.260, .024, .013), (.022, .125, .062), (.460, .235, .022), (.070, .180, .280), (.330, .310, .260), (.310, .085, .018)]; ordre = [0, 3, 1, 4, 2, 0, 5, 1, 3, 0, 2, 4, 6, 0, 1, 2, 3, 5, 0, 4, 1, 6]; k = 0
    for i, y in enumerate((-1.13, -.52, .09, .70, 1.31, 1.92)):
        for j, x in enumerate((.865, .262, -.342, -.946)):
            if (i, j) in ((5, 3), (4, 3)): continue
            o = link(bpy.data.objects.new("fut", MEF[(k*3+i) % 5])); o.parent = caisse; o.location = (x+rng.normal(0, .010), y+rng.normal(0, .010)+(.03 if j % 2 else 0), K.PLATEAU); o.rotation_euler = (rng.normal(0, .004), rng.normal(0, .004), rng.random()*6.28); o.scale = (.915, .915, .945*rng.uniform(.995, 1.005)); o.color = (*TEINTES[ordre[k % len(ordre)]], 1); k += 1; A["charge"].append((o, o.location.copy(), o.rotation_euler.copy(), j < 2))
    B0 = next(iter(ph_model("propane_tank", "2k").values())); MB = [bouteille(c) for c in ("bleu", "vert", "orange")]; MES = []
    for m in MB: q = B0.data.copy(); q.materials.clear(); q.materials.append(m); [q.attributes.remove(q.attributes[a]) for a in ('custom_normal',) if a in q.attributes]; q.polygons.foreach_set('use_smooth', [True]*len(q.polygons)); q.set_sharp_from_angle(angle=math.radians(24)); MES.append(q)
    H = .602
    for niv in (0, 1):
        for i, y in enumerate((2.44, 2.79, 3.14, 3.49)):
            for j in range(6):
                x = 1.005-.345*j
                if niv == 1 and rng.random() < .10 and j > 1: continue
                c = [(0, 2, 1, 0, 2, 1), (1, 0, 2, 0, 1, 2), (2, 1, 0, 2, 1, 0), (0, 2, 0, 1, 2, 0)][i][(j+niv) % 6]; o = link(bpy.data.objects.new("bouteille", MES[c])); o.parent = caisse; o.location = (x+rng.normal(0, .006), y+rng.normal(0, .006), K.PLATEAU+niv*(H-.022)); o.rotation_euler = (rng.normal(0, .006), rng.normal(0, .006), rng.random()*6.28); o.scale = (.93, .93, H/.554); A["charge"].append((o, o.location.copy(), o.rotation_euler.copy(), j < 3))
    # sangles : ruban plat par-dessus les fûts, corde autour des bouteilles
    U = Lot()
    def ruban(ch, l=.048, e=.0028):
        P_ = np.asarray(ch, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P_, axis=0), axis=1))]; u = np.linspace(0, s[-1], int(s[-1]/.03)); Q_ = np.stack([np.interp(u, s, P_[:, k]) for k in range(3)], 1); Q_ = np.stack([np.convolve(np.pad(Q_[:, k], 2, "edge"), np.ones(5)/5, "valid") for k in range(3)], 1); T = np.gradient(Q_, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; la = np.array([0, 1., 0]); N_ = np.cross(T, la); N_ /= np.linalg.norm(N_, axis=1)[:, None]; la = np.cross(N_, T); V = np.stack([Q_-la*l/2-N_*e/2, Q_+la*l/2-N_*e/2, Q_+la*l/2+N_*e/2, Q_-la*l/2+N_*e/2], 1).reshape(-1, 3); n = len(Q_); U.ajoute(V, [(4*i+j, 4*i+(j+1) % 4, 4*i+4+(j+1) % 4, 4*i+4+j) for i in range(n-1) for j in range(4)])
    for y, d in ((-1.245, .05), (.355, -.04)):
        zt = 2.098; ch = [(1.262, y, 1.105), (1.262, y, 1.30), (1.250, y+.2*d, 1.80), (1.236, y+.3*d, 1.880), (1.155, y+.5*d, zt-.012), (1.10, y+.5*d, zt)]+[(x, y+d*(1-x), zt-.018*(1 if k % 2 else 0)) for k, x in enumerate(np.linspace(.86, -.94, 7))]+[(-1.155, y+d*2, zt-.012), (-1.236, y+d*2, 1.88), (-1.262, y+d*2, 1.105)]; ruban(ch)
    P(U.objet("sangles", TOILE_, angle=50)); U = Lot()
    # corde à trois torons : deux tours serrés autour du groupe de bouteilles ; elle s'appuie sur chaque flanc, rentre entre deux bouteilles, tourne au coin ; nœud et bouts libres
    Vb = np.empty(len(MES[0].vertices)*3); MES[0].vertices.foreach_get("co", Vb); Vb = Vb.reshape(-1, 3); hb = Vb[:, 2].max(); mil_ = (Vb[:, 2] > .30*hb) & (Vb[:, 2] < .60*hb); RB = .93*float(np.hypot(Vb[mil_, 0], Vb[mil_, 1]).max()); print("INFO bouteille : rayon %.3f m, haut %.3f m" % (RB, hb*H/.554), flush=True)
    def tour(z0, creux, dz, xfin):
        r_, YB, xb = RB+.0075, (2.44, 2.79, 3.14, 3.49), 1.005; ch = [(x, YB[0]-r_+(creux*.6 if k % 2 else 0), z0-.012+(-.010 if k % 2 else 0)) for k, x in enumerate(np.arange(-.03, .99, .1725))]
        ch += [(xb+r_*math.sin(a), YB[0]-r_*math.cos(a), z0-.012+.012*a/1.571) for a in np.radians((12, 30, 48, 66, 84))]
        for k, yb in enumerate(YB):
            zb = z0+dz*(k+.3)+(.006 if k % 2 else -.004); ch += [(xb+r_-.0045, yb-.045, zb-.002), (xb+r_, yb, zb), (xb+r_-.0045, yb+.045, zb-.002)]
            if k < 3: ch += [(xb+r_-creux, yb+.175, zb+dz*.5-.013)]
        return np.array(ch+[(xfin, 3.66, z0+dz*4), (xfin-.05, 3.75, z0+dz*4+.01)])
    def corde_(corde, pas_=.0045):
        d_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(corde, axis=0), axis=1))]; u = np.linspace(0, d_[-1], max(8, int(d_[-1]/pas_))); C_ = np.stack([np.interp(u, d_, corde[:, k]) for k in range(3)], 1); C_ = np.stack([np.convolve(np.pad(C_[:, k], 5, "edge"), np.ones(11)/11, "valid") for k in range(3)], 1); T_ = np.gradient(C_, axis=0); T_ /= np.linalg.norm(T_, axis=1)[:, None]; a_ = np.cross(T_, [.3, .1, .9]); a_ /= np.linalg.norm(a_, axis=1)[:, None]; b_ = np.cross(T_, a_)
        for k in range(3): ph_ = u/.030*math.tau+k*math.tau/3; U.tube(C_+.0040*(np.cos(ph_)[:, None]*a_+np.sin(ph_)[:, None]*b_), .0043, 6)
    corde_(tour(2.195, .030, .006, 1.176)); corde_(tour(2.055, .036, -.004, 1.168))
    XN, YN, ZN = 1.005+RB-.018, 2.612, 2.186; tn = np.linspace(0, 3.2*math.tau, 110); U.tube(np.stack([XN+.0150*np.cos(tn), YN-.021+.042*tn/tn[-1], ZN+.0150*np.sin(tn)], 1), .0066, 7)
    corde_(np.array([(XN+.012, YN+.012, ZN), (XN+.032, YN+.018, ZN-.030), (XN+.030, YN+.030, ZN-.085), (XN+.024, YN+.026, ZN-.150), (XN+.030, YN+.034, ZN-.205)])); corde_(np.array([(XN+.010, YN-.014, ZN), (XN+.030, YN-.024, ZN-.022), (XN+.034, YN-.036, ZN-.070), (XN+.026, YN-.030, ZN-.112)]))
    CORDE = material("corde", (.21, .145, .080), .95, Specular_IOR_Level=.15); salir(CORDE, .5, .3, taille=9.); P(U.objet("corde", CORDE, angle=70)); U = Lot()
    for y in (-1.245, .355): U.boite((.030, .075, .115), (1.272, y, 1.40), rotm(0, .02, 0)); U.tube([(1.29, y-.035, 1.45), (1.30, y, 1.47), (1.29, y+.035, 1.45)], .006, 8)
    P(U.objet("cliquets", ACIER, .004, 2)); A["pieces"] = piece; return A
