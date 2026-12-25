"""n7.py : « Derrière eux ». Vue de dessus, à la verticale, sur la plateforme d'un grand chantier : près de mille casques sous un ciel couvert ; le drone descend ; le soleil passe
sous les nuages et derrière chaque casque se lève l'ombre d'une famille, vraiment là, debout à côté de l'ouvrier. 153 images, 24 i/s.
Deux couches par image, calculées et débruitées séparément : <image>.exr (ciel couvert) et couches/<image>.exr (soleil seul, à partir de l'image F_SOLEIL). La finition (n7_fini.py) les assemble.
Personnes : plans/n7_familles.py + n7_proches.py ; placement : n7_semis.py ; sol peint : n7_sol.py ; engins, lisière : n7_engins.py, n7_arbres.py."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
from b3d import *; import numpy as np, time, resource, n7_commun as K, n7_familles as FA, n7_foule as F, n7_engins as G, n7_arbres as T
from n7_foule import Nd
from mathutils import noise
t0 = time.time(); S = reset(); rng = np.random.default_rng(2026); TEX = F.N7 + "/tex/"; x0, x1, y0, y1 = K.SOL; dit = lambda q: print("INFO %s %.1f s" % (q, time.time() - t0), flush=True)


# ------------------------------------------------------------------ sol
def m_sol():
    m = material("sol", (.2, .08, .04), .85, Specular_IOR_Level=.3); n = Nd(m); P = n.obj(); mp = n.N.new("ShaderNodeMapping"); mp.inputs["Location"].default_value = (-x0 / (x1 - x0), -y0 / (y1 - y0), 0); mp.inputs["Scale"].default_value = (1 / (x1 - x0), 1 / (y1 - y0), 1); n.L.new(P, mp.inputs["Vector"]); uv = mp.outputs[0]
    def carte(taille, rot):
        q = n.N.new("ShaderNodeMapping"); q.inputs["Scale"].default_value = (1 / taille,) * 3; q.inputs["Rotation"].default_value[2] = rot; n.L.new(P, q.inputs["Vector"]); return q.outputs[0]
    mac = n.img(TEX + "sol_couleur.jpg", uv, False, "EXTEND").outputs[0]; msk = n.img(TEX + "sol_masques.png", uv, True, "EXTEND").outputs[0]; sep = n.N.new("ShaderNodeSeparateColor"); n.L.new(msk, sep.inputs[0]); hum, prof, veg = sep.outputs[0], sep.outputs[1], sep.outputs[2]; pr = n.math("ADD", prof, n.math("MULTIPLY", n.math("SUBTRACT", n.bruit(P, 3.2, 4., .6), .5), .14)); fla = n.rampe(pr, .30, .56); boue = n.math("MULTIPLY", n.rampe(pr, .0, .30), n.math("SUBTRACT", 1., fla)); fond = n.rampe(prof, .50, .95); L_ = LIB + "/texture/red_laterite_soil_stones/red_laterite_soil_stones_"
    u1, u2 = carte(2.05, .35), carte(1.62, 2.23); k = n.rampe(n.bruit(P, .9, 3., .6), .44, .56); d1, d2 = n.img(L_ + "diff_2k.jpg", u1, False).outputs[0], n.img(L_ + "diff_2k.jpg", u2, False).outputs[0]; det = n.mix(1., n.mix(k, d1, d2), (1 / .130, 1 / .049, 1 / .0275), "MULTIPLY")
    col = n.mix(.80, mac, n.mix(1., mac, det, "MULTIPLY")); col = n.mix(1., col, n.mix(boue, (1., 1., 1.), (.74, .70, .67)), "MULTIPLY"); n.L.new(n.mix(fla, col, n.mix(fond, (.155, .068, .034), (.095, .042, .022))), n.p.inputs["Base Color"])      # flaques : eau trouble, ocre au bord, brune au centre, large liseré de boue mouillée
    ru = n.rampe(hum, 0., 1., .88, .52, doux=False); n.L.new(n.math("ADD", n.math("MULTIPLY", ru, n.math("SUBTRACT", 1., fla)), n.math("MULTIPLY", fla, .035)), n.p.inputs["Roughness"]); n.L.new(n.rampe(fla, 0., 1., .28, .5), n.p.inputs["Specular IOR Level"]); n.L.new(n.rampe(fla, 0., 1., 1.5, 1.33), n.p.inputs["IOR"])
    nm = n.N.new("ShaderNodeNormalMap"); n.L.new(n.math("MULTIPLY", n.math("SUBTRACT", 1., fla), 1.25), nm.inputs["Strength"]); n.L.new(n.mix(k, n.img(L_ + "nor_gl_2k.jpg", u1).outputs[0], n.img(L_ + "nor_gl_2k.jpg", u2).outputs[0]), nm.inputs["Color"])
    n.L.new(n.bosse(n.img(TEX + "sol_relief.png", uv, True, "EXTEND", "Cubic").outputs[0], .16, 1., nm.outputs[0]), n.p.inputs["Normal"]); return m


mesh("sol", [(-110, -75, 0), (110, -75, 0), (110, 75, 0), (-110, 75, 0)], [(0, 1, 2, 3)], m_sol())


def cailloux():
    m = material("caillou", (.2, .1, .06), .85); n = Nd(m); a = n.alea(); c = n.mix(n.rampe(a, .1, .5), (.105, .040, .022), (.27, .115, .060)); c = n.mix(n.rampe(a, .80, .84), c, (.215, .115, .070)); c = n.mix(n.rampe(a, .95, .955), c, (.120, .062, .042)); n.L.new(c, n.p.inputs["Base Color"]); import bmesh; Q = []
    for i in range(7):
        b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=2, radius=1.); s = rng.uniform(.55, 1.1, 3) * [1, 1, .62]
        for v in b.verts: q = v.co.copy(); v.co = Vector([q[j] * s[j] * (1 + .55 * noise.noise(q * 1.1 + Vector((9.1 * i, 0, 0))) + .18 * noise.noise(q * 2.7 + Vector((0, 5.3 * i, 0)))) for j in range(3)])
        me = bpy.data.meshes.new("caillou%d" % i); b.to_mesh(me); b.free(); me.materials.append(m); Q.append(bpy.data.objects.new("caillou%d" % i, me))
    P = np.r_[np.c_[np.array(K.CIBLE) + rng.uniform(-1, 1, (9000, 2)) * [14, 7]], rng.uniform(-1, 1, (15000, 2)) * [62, 31]]; e = np.r_[.0042 * np.exp(rng.exponential(.50, 9000)), .013 * np.exp(rng.exponential(.36, 15000))].clip(0, .080); k = np.array([not any(((x - a) ** 2 + (y - b) ** 2) < l * l * 1.1 for a, b, l, _, _ in K.FLAQUES) for x, y in P]) & np.array([x < K.lisiere(y) - 1 for x, y in P])
    scatter("cailloux", Q, np.c_[P, e * .12][k], rot=np.c_[rng.normal(0, .25, (len(P), 2)), rng.random(len(P)) * math.tau][k], scale=e[k]); return int(k.sum())


dit("sol, %d cailloux" % cailloux())

# ------------------------------------------------------------------ les familles
semis = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "n7_semis.npz")); P, rz, num, final = semis["P"], semis["rz"], semis["num"], semis["gid"] >= 10000; N = len(P); mats, tissu = F.matieres_familles(); NOMS = [p["nom"] for p in FA.PERSONNES]
GENS = [F.proche(p["nom"], mats, tissu, angle=p["a"]) for p in FA.PERSONNES]; dit("%d personnages" % len(GENS)); loin = np.clip((np.hypot(P[:, 0], 1.6 * P[:, 1]) - 13) / 14, 0, 1); coul = F.vetir([NOMS[i] for i in num], final, loin, np.random.default_rng(17)); ech = np.where(final, 1., np.random.default_rng(6).normal(1., .025, N).clip(.94, 1.06)) * (1 + .20 * loin)
CASQUES = [i for i, p in enumerate(FA.PERSONNES) if p.get("casque")]; LOINS = [F.proche(NOMS[i], mats, tissu, cles=False, angle=FA.PERSONNES[i]["a"], large=1.13) for i in CASQUES]; num2 = np.array([len(GENS) + CASQUES.index(i) if i in CASQUES and l > .25 else i for i, l in zip(num, loin)])      # au loin, les casques restent un peu plus larges que nature
FOULE = F.semer("foule", GENS + LOINS, np.c_[P, np.where(np.isin(semis["gid"], K.HORS_CHAMP), -40., 0.)], rz, ech, num2, coul); dit("%d personnes, dont %d casques" % (N, int(semis["casque"].sum())))

# ------------------------------------------------------------------ le chantier autour
M = G.matieres_site(); rs = np.random.default_rng(8); MOD = {"camion": G.camion(M, rs, True, "jaune", "camion"), "camion_vide": G.camion(M, rs, False, "blanc", "camion_vide"), "camion2": G.camion(M, rs, True, "blanc", "camion2"), "pelle": G.pelle(M, rs, 2.35), "rouleau": G.rouleau(M, rs), "chargeuse": G.chargeuse(M, rs), "pickup": G.pickup(M, rs), "pickup2": G.pickup(M, np.random.default_rng(1), "pickup2")}
def pose(o, x, y, a, z=0.): c = bpy.data.objects.new(o.name + "_i", o.data); c.location = (x, y, z); c.rotation_euler = (0, 0, math.radians(a)); return link(c)
for k, x, y, a in K.ENGINS: pose(MOD[k], x, y, a)
for i, (c, x, y, a, b) in enumerate(K.CONTENEURS): pose(G.conteneur(M, c, rs, 6.06, bool(b), "conteneur%d" % i), x, y, a)
for i, (x, y, a) in enumerate(K.BUSES): pose(G.buses(M, rs, ((5, 4, 3), (4, 3), (3, 2))[i], nom="buses%d" % i), x, y, a)
for i, (x, y, a) in enumerate(K.FERS):                                                 # construits (les tirages au sort suivants en dépendent) mais plus posés : vus de haut, ils se lisaient comme des échelles fantômes
    _f = G.fers(M, rs, (3, 2, 2)[i], (12., 9., 12.)[i], nom="fers%d" % i)
    if "FERS" in os.environ: pose(_f, x, y, a)
if "FERS_C" in os.environ: _f = pose(G.fers(M, np.random.default_rng(5), 5, 12., nom="fers_c"), *K.FERS_CENTRE[:3]); _f.scale = (K.FERS_CENTRE[3],) * 3      # retiré le 25/12 à 19 h 30 : vu de haut, ce lot de fers se lisait comme une grille fantôme au milieu de la foule
for i, (k, x, y, R, H) in enumerate(K.TAS): o = G.tas("tas%d" % i, R, H, M[k + "_tas"], rs); o.location = (x, y, 0); o.rotation_euler[2] = rs.random() * 6; G.eboulis(o, R, M, k, i)
dit("chantier"); dit("foret, %d arbres" % T.foret(K.lisiere, x1=60., evite=[(x, y, R * 1.45) for k, x, y, R, _ in K.TAS if k == "gravier"]))


# ------------------------------------------------------------------ lumière : un ciel couvert, un peu plus clair au zénith, une fente chaude à l'horizon du côté du soleil ; le soleil, à part
def ciel():
    w = bpy.data.worlds.new("ciel"); S.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear(); bg, so = nt.nodes.new("ShaderNodeBackground"), nt.nodes.new("ShaderNodeOutputWorld"); nt.links.new(bg.outputs[0], so.inputs[0]); n = Nd.__new__(Nd); n.m, n.nt, n.N, n.L, n.p = w, nt, nt.nodes, nt.links, bg; d = nt.nodes.new("ShaderNodeTexCoord").outputs["Generated"]; x, y, z = n.xyz(d); c = n.mix(n.rampe(z, -.02, .9), (.60, .70, .86), (.92, 1.0, 1.12))
    nu = n.bruit(d, 3.2, 4., .6); c = n.mix(1., c, n.mix(n.rampe(nu, .32, .70), (.80, .82, .86), (1.14, 1.12, 1.10)), "MULTIPLY"); lueur = n.math("MULTIPLY", n.rampe(z, .34, .02), n.rampe(n.math("MULTIPLY", y, -1.), .35, .95)); n.L.new(n.mix(n.math("MULTIPLY", lueur, float(os.environ.get("LUEUR", .55))), c, (2.4, 1.75, 1.15)), bg.inputs["Color"]); return bg.inputs["Strength"]
FORCE_CIEL = float(os.environ.get("CIEL", 1.)); fc = ciel(); fc.default_value = FORCE_CIEL; SOL_ = sun(Vector(K.SUN), 9., K.SOLEIL, .55); SOL_.hide_render = True; C = camera(lens=60)

# ------------------------------------------------------------------ caméra et vie : tout est immobile jusqu'à l'image K.GESTES - 1, puis chacun respire et l'enfant fait signe
GO = K.GESTES; T0 = (GO - 2) / K.IPS; T_PETIT = 122 / K.IPS          # le petit perché part un peu après le bras de l'enfant ; à la coupe, ses bras sont grands ouverts
def signe(t):
    """poids des poses du salut : le bras se lève en K.LEVE secondes, puis l'avant-bras bat"""
    V = dict.fromkeys(("s1", "s2", "s3", "s4", "s5", "s6"), 0.); u = (t - K.T_SIGNE) / K.LEVE
    if u <= 0: return V
    if u < 1: q = K.doux(u) * 4; i = min(3, int(q)); V["s%d" % (i + 1)] = q - i; 
    if 0 < u < 1:
        if i: V["s%d" % i] = 1 - (q - i)
        return V
    b = math.sin((t - K.T_SIGNE - K.LEVE) * math.tau / .40) * min(1., (t - K.T_SIGNE - K.LEVE) / .10); V["s5" if b > 0 else "s6"] = abs(b); V["s4"] = 1 - abs(b); return V


def vie(f, cle=True):
    t = (f - 1) / K.IPS; e = K.doux((t - T0) / .55)
    for i, o in enumerate(GENS):
        kb = o.data.shape_keys.key_blocks; r = np.random.default_rng(1000 + i); a = r.uniform(0, 6.28, 5); s = lambda k, per: math.sin((t - T0) * math.tau / per + a[k]) - math.sin(a[k]); V = dict(tete_g=max(0., .30 * e * s(0, 2.9)), tete_d=max(0., -.30 * e * s(0, 2.9)), tete_b=.16 * e * s(1, 2.3), poids=.55 * e * s(2, 2.6), souffle=.50 * e * s(3, 2.6))
        if "s1" in kb: V.update(signe(t))
        if "petit_b" in kb: tp = max(0., t - T_PETIT); u = tp * math.tau; ep = K.doux(tp / .55); V["petit_b"] = ep * (.5 - .5 * math.cos(u / .62)); V["petit_p"] = ep * .75 * math.sin(u / 1.24)                 # le petit perché balance les bras et se penche
        for c, v in V.items():
            kb[c].value = v
            if cle and (f >= GO - 2 or f <= 0): kb[c].keyframe_insert("value", frame=f)


def animate(f):
    x, y, w, rot = K.camera(f); C.location = (*K.CIBLE, K.H_HELICO); C.rotation_quaternion = Quaternion((0, 0, 1), rot); C.data.lens = 36. * K.H_HELICO / w; vie(min(f, K.LAST + 1))


def cadrer(sc, *_):
    """le zoom et le décentrement de l'objectif, après chaque changement d'image : l'appareil ne bouge pas, reste à la verticale du dernier cadre, et l'on ne prend dans le champ que la partie voulue"""
    f = sc.frame_current; x, y, w, rot = K.camera(f); dx, dy = x - K.CIBLE[0], y - K.CIBLE[1]; C.location = (*K.CIBLE, K.H_HELICO); C.rotation_quaternion = Quaternion((0, 0, 1), rot); C.data.lens = 36. * K.H_HELICO / w; c, s = math.cos(rot), math.sin(rot); C.data.shift_x, C.data.shift_y = (dx * c + dy * s) / w, (-dx * s + dy * c) / w
    vie(K.instant(f), False); r = sc.render; r.use_border = f >= K.VIVES; r.use_crop_to_border = False
    if r.use_border:                                                                      # seuls les gens qui bougent, et leurs ombres
        h = w * r.resolution_y / r.resolution_x; a, b, e, g = K.FENETRE; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = max(0., (a - x) / w + .5), min(1., (b - x) / w + .5), max(0., (e - y) / h + .5), min(1., (g - y) / h + .5)


# ------------------------------------------------------------------ calcul : couche du soleil d'abord (dans couches/), puis la couche du ciel par run()
F_SOLEIL = 52; _c = [0.]
def _avant(*_): _c[0] = time.process_time()
def _apres(*_): q = time.process_time() - _c[0]; print("INFO processeur %.1f s, soit %.1f s sur 4 coeurs libres ; memoire %.2f Go" % (q, q / 4, resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1048576), flush=True)
bpy.app.handlers.render_pre.append(_avant); bpy.app.handlers.render_post.append(_apres)


def couche_soleil(out):
    if S.camera.data.animation_data: S.camera.data.animation_data_clear()
    S.camera.animation_data_clear(); bpy.app.handlers.frame_change_post.append(cadrer); S.cycles.use_animated_seed = False
    for o in GENS: o.data.shape_keys.animation_data_clear()
    A = parse(); cd = os.path.join(out, "couches"); os.makedirs(cd, exist_ok=True); a, b = (int(q) for q in A.frames.split("-")) if A.frames else (0, 0); fr = [int(q) for q in A.still.split(",")] if A.still else list(range(a, b + 1, A.step)); spp = S.cycles.samples; S.cycles.samples = max(4, int(round(spp * .67))); fc.default_value = 0.; SOL_.hide_render = False
    for f in fr:
        p = os.path.join(cd, "%04d.exr" % f)
        if (f < F_SOLEIL or (K.VUES[0] <= f < K.VIVES and K.camera(f)[2] > K.SOLEIL_DES)) or (os.path.exists(p) and not A.force and (not A.still or "SOLEIL_FAIT" in os.environ)): continue
        S.frame_set(f); S.render.filepath = p[:-4] + "_part"
        with turn(): t1 = time.time(); bpy.ops.render.render(write_still=True); t2 = time.time()
        os.replace(p[:-4] + "_part.exr", p); print("IMAGE n7 %d, couche du soleil : %.1f s de calcul" % (f, t2 - t1), flush=True)
    S.cycles.samples = spp; fc.default_value = FORCE_CIEL; SOL_.hide_render = True


dit("pret"); run("n7", K.LAST, animate, [C], before=couche_soleil, bounces=(2, 1, 1, 1, 3), clamp_indirect=5.0)
