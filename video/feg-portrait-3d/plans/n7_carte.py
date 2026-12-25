"""n7.py : « Mille ». Vue de dessus, fin d'après-midi : près de mille personnes en tenue de travail dessinent la carte du Gabon. 153 images, 24 i/s.
La caméra monte de 7,4 m à 89,5 m. Foule : 24 variantes animées (plans/n7_gens.py), semées par plans/n7_semis.py ; sol peint par plans/n7_sol.py."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
from b3d import *; import numpy as np, time, n7_carte_commun as K, n7_foule as F, n7_engins as G, n7_arbres as T
from n7_foule import Nd
from mathutils import noise
t0 = time.time(); S = reset(); rng = np.random.default_rng(2026); TEX = F.N7 + "/carte/"; x0, x1, y0, y1 = K.SOL; dit = lambda q: print("INFO %s %.1f s" % (q, time.time() - t0), flush=True)


# ------------------------------------------------------------------ sol
def m_sol():
    m = material("sol", (.2, .08, .04), .85, Specular_IOR_Level=.3); n = Nd(m); P = n.obj(); mp = n.N.new("ShaderNodeMapping"); mp.inputs["Location"].default_value = (-x0 / (x1 - x0), -y0 / (y1 - y0), 0); mp.inputs["Scale"].default_value = (1 / (x1 - x0), 1 / (y1 - y0), 1); n.L.new(P, mp.inputs["Vector"]); uv = mp.outputs[0]
    def carte(taille, rot):
        q = n.N.new("ShaderNodeMapping"); q.inputs["Scale"].default_value = (1 / taille,) * 3; q.inputs["Rotation"].default_value[2] = rot; n.L.new(P, q.inputs["Vector"]); return q.outputs[0]
    mac = n.img(TEX + "sol_couleur.jpg", uv, False, "EXTEND").outputs[0]; msk = n.img(TEX + "sol_masques.png", uv, True, "EXTEND").outputs[0]; sep = n.N.new("ShaderNodeSeparateColor"); n.L.new(msk, sep.inputs[0]); hum, prof, veg = sep.outputs[0], sep.outputs[1], sep.outputs[2]; fla = n.rampe(n.math("ADD", prof, n.math("MULTIPLY", n.math("SUBTRACT", n.bruit(P, 9., 3., .6), .5), .05)), .475, .53); fond = n.rampe(prof, .50, .95); L_ = LIB + "/texture/red_laterite_soil_stones/red_laterite_soil_stones_"
    u1, u2 = carte(2.05, .35), carte(1.62, 2.23); k = n.rampe(n.bruit(P, .9, 3., .6), .44, .56); d1, d2 = n.img(L_ + "diff_2k.jpg", u1, False).outputs[0], n.img(L_ + "diff_2k.jpg", u2, False).outputs[0]; det = n.mix(1., n.mix(k, d1, d2), (1 / .130, 1 / .049, 1 / .0275), "MULTIPLY")
    col = n.mix(.82, mac, n.mix(1., mac, det, "MULTIPLY")); n.L.new(n.mix(fla, col, n.mix(fond, (.075, .036, .021), (.030, .017, .012))), n.p.inputs["Base Color"])
    ru = n.rampe(hum, 0., 1., .88, .52, doux=False); n.L.new(n.math("ADD", n.math("MULTIPLY", ru, n.math("SUBTRACT", 1., fla)), n.math("MULTIPLY", fla, .035)), n.p.inputs["Roughness"]); n.L.new(n.rampe(fla, 0., 1., .28, 1.), n.p.inputs["Specular IOR Level"]); n.L.new(n.mix(fla, (1., 1., 1.), (1., .86, .70)), n.p.inputs["Specular Tint"]); n.L.new(n.rampe(n.math("MULTIPLY", fla, n.rampe(fond, 0., 1., .45, 1.)), 0., 1., 1.5, 1.85), n.p.inputs["IOR"])
    nm = n.N.new("ShaderNodeNormalMap"); n.L.new(n.math("MULTIPLY", n.math("SUBTRACT", 1., fla), 1.25), nm.inputs["Strength"]); n.L.new(n.mix(k, n.img(L_ + "nor_gl_2k.jpg", u1).outputs[0], n.img(L_ + "nor_gl_2k.jpg", u2).outputs[0]), nm.inputs["Color"])
    n.L.new(n.bosse(n.img(TEX + "sol_relief.png", uv, True, "EXTEND", "Cubic").outputs[0], .16, 1., nm.outputs[0]), n.p.inputs["Normal"]); return m


mesh("sol", [(-90, -60, 0), (90, -60, 0), (90, 60, 0), (-90, 60, 0)], [(0, 1, 2, 3)], m_sol())


def cailloux():
    m = material("caillou", (.2, .1, .06), .85); n = Nd(m); a = n.alea(); c = n.mix(n.rampe(a, .1, .5), (.105, .040, .022), (.27, .115, .060)); c = n.mix(n.rampe(a, .80, .84), c, (.34, .27, .20)); c = n.mix(n.rampe(a, .95, .955), c, (.120, .070, .050)); n.L.new(c, n.p.inputs["Base Color"]); import bmesh; Q = []
    for i in range(7):
        b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=2, radius=1.); s = rng.uniform(.55, 1.1, 3) * [1, 1, .62]
        for v in b.verts: q = v.co.copy(); v.co = Vector([q[j] * s[j] * (1 + .55 * noise.noise(q * 1.1 + Vector((9.1 * i, 0, 0))) + .18 * noise.noise(q * 2.7 + Vector((0, 5.3 * i, 0)))) for j in range(3)])
        me = bpy.data.meshes.new("caillou%d" % i); b.to_mesh(me); b.free(); me.materials.append(m); Q.append(bpy.data.objects.new("caillou%d" % i, me))
    P = np.r_[np.c_[np.array(K.DEPART) + rng.uniform(-1, 1, (9000, 2)) * [9, 5]], rng.uniform(-1, 1, (15000, 2)) * [62, 30]]; e = np.r_[.0042 * np.exp(rng.exponential(.52, 9000)), .013 * np.exp(rng.exponential(.36, 15000))].clip(0, .085); k = np.array([not any(((x - a) ** 2 + (y - b) ** 2) < l * l * 1.1 for a, b, l, _, _ in K.FLAQUES) for x, y in P]) & np.array([x < K.lisiere(y) - 1 for x, y in P])
    scatter("cailloux", Q, np.c_[P, e * .12][k], rot=np.c_[rng.normal(0, .25, (len(P), 2)), rng.random(len(P)) * math.tau][k], scale=e[k]); return int(k.sum())


dit("sol, %d cailloux" % cailloux())

# ------------------------------------------------------------------ foule
semis = np.load(F.N7 + "/carte/semis.npz"); P, bord, bande = semis["P"], semis["bord"], semis["bande"].copy(); N = len(P); D0 = np.array(K.DEPART); mats, tissu = F.matieres(); GENS = [F.personne(i, "v%02d" % i, mats, tissu) for i in range(24)]; dit("24 personnages")
# --- qui se tient où : jamais deux fois la même silhouette chez les voisins, et une distribution choisie pour le début du plan
D2 = ((P[:, None] - P[None]) ** 2).sum(-1); np.fill_diagonal(D2, 1e9); pres = np.argsort(D2, 1)[:, :9]; r0 = ((P - D0) ** 2 / [1, .20]).sum(1); num = np.full(N, -1); emploi = np.zeros(24)
for i in np.argsort(r0):
    pris = set(num[pres[i]]) | (set(num[np.argsort(r0)[:22]]) if r0[i] <= np.sort(r0)[21] else set()); c = [v for v in range(24) if v not in pris and not (v in (8, 12, 20) and emploi[v] >= 7)] or list(range(24)); w = np.exp(-(emploi[c] - emploi.min()) * .9); v = rng.choice(c, p=w / w.sum()); num[i] = v; emploi[v] += 1
# --- orientation : la foule regarde à peu près du même côté (vers le haut de l'image), chacun à sa façon ; quelques-uns se parlent
rz = math.pi + rng.normal(0, .42, N) - np.clip((P[:, 0] - D0[0]) / 6, -1, 1) * .22; duo = rng.random(N) < .17
for i in np.nonzero(duo)[0]: j = pres[i][0]; d = P[j] - P[i]; a = math.atan2(d[1], d[0]) + math.pi / 2; rz[i] = a + rng.normal(0, .25); rz[j] = a + math.pi + rng.normal(0, .3) if rng.random() < .6 else rz[j]
rz = np.where(np.abs((rz - math.pi + math.pi) % math.tau - math.pi) > 2.0, math.pi + rng.normal(0, .8, N), rz)                       # personne ne tourne franchement le dos à tous
# --- près de la limite, casques verts et jaunes se mêlent
yl = 6.75; mel = (np.abs(P[:, 1] - yl) < 1.5) & (np.abs(P[:, 0] - D0[0]) < 9) & (rng.random(N) < .30 * np.exp(-((P[:, 1] - yl) / 1.0) ** 2)); bande[mel] = 1 - np.minimum(bande[mel], 1); coul = F.habiller(bande, rng); ech = np.where(rng.random(N) < .5, 1., 1.) * rng.normal(1., .022, N).clip(.95, 1.05)
F.semer("foule", GENS, np.c_[P, np.zeros(N)], rz, ech, num, coul); dit("%d personnes, %d variantes" % (N, len(set(num))))

# ------------------------------------------------------------------ le chantier autour
M = G.matieres_site(); rs = np.random.default_rng(8); MOD = {"camion": G.camion(M, rs, True, "jaune", "camion"), "camion_vide": G.camion(M, rs, False, "blanc", "camion_vide"), "camion2": G.camion(M, rs, True, "blanc", "camion2"), "pelle": G.pelle(M, rs, 2.35), "rouleau": G.rouleau(M, rs), "chargeuse": G.chargeuse(M, rs), "pickup": G.pickup(M, rs), "pickup2": G.pickup(M, np.random.default_rng(1), "pickup2")}
def pose(o, x, y, a, z=0.): c = bpy.data.objects.new(o.name + "_i", o.data); c.location = (x, y, z); c.rotation_euler = (0, 0, math.radians(a)); return link(c)
for k, x, y, a in K.ENGINS: pose(MOD[k], x, y, a)
for i, (c, x, y, a, b) in enumerate(K.CONTENEURS): pose(G.conteneur(M, c, rs, 6.06, bool(b), "conteneur%d" % i), x, y, a)
for i, (x, y, a) in enumerate(K.BUSES): pose(G.buses(M, rs, ((5, 4, 3), (4, 3), (3, 2))[i], nom="buses%d" % i), x, y, a)
for i, (x, y, a) in enumerate(K.FERS): pose(G.fers(M, rs, (3, 2, 2)[i], (12., 9., 12.)[i], nom="fers%d" % i), x, y, a)
for i, (k, x, y, R, H) in enumerate(K.TAS): o = G.tas("tas%d" % i, R, H, M[k], rs); o.location = (x, y, 0); o.rotation_euler[2] = rs.random() * 6
pose(G.divers(M, rs), -48.6, -19.4, 6); pose(G.groupe(M, rs), -48.0, 9.6, 80); dit("chantier")
dit("foret, %d arbres" % T.foret(K.lisiere))

# ------------------------------------------------------------------ lumière, caméra, vie
hdri("qwantani_dawn_puresky", rot=float(os.environ.get("CIEL_ROT", 0)), strength=float(os.environ.get("CIEL", .95)), tint=(.86, .97, 1.20)); sun(Vector(K.SUN), float(os.environ.get("SOLEIL", 9.)), K.SOLEIL, .55); C = camera(lens=K.LENS)


def cible(r, t, pause=(.7, 2.2), dur=(.35, .7), amp=1., vals=(-1, 0, 0, 1), debut=None):
    """valeur qui va d'une pose à l'autre et s'y arrête : regard, appui… (déterministe)"""
    a, b, q = 0., float(r.choice(vals)) * r.uniform(.5, 1.) * amp, -r.uniform(0, 2.2) if debut is None else debut
    if debut is not None: b = a + float(r.choice([v for v in vals if v])) * amp; 
    while True:
        d = r.uniform(*dur)
        if t < q: return a
        if t < q + d: u = (t - q) / d; u = u * u * u * (u * (6 * u - 15) + 10); return a + (b - a) * u
        q += d + r.uniform(*pause); a, b = b, float(r.choice(vals)) * r.uniform(.45, 1.) * amp


VUES = [int(num[i]) for i in np.argsort(r0)[:22]]; EV = {VUES[k]: q for k, q in ((1, .10), (4, .32), (7, .52), (9, .22), (12, .72), (15, .45))}                     # qui bouge, et quand, pendant la première seconde
def vie(f):
    t = (f - 1) / K.IPS
    for i, o in enumerate(GENS):
        kb = o.data.shape_keys.key_blocks; r = lambda q: np.random.default_rng(1000 * i + q); ph = r(0).random(4) * 6.28; e = EV.get(i); tl = cible(r(1), t, (.9, 2.4), (.38, .75), .95, debut=e); tb = cible(r(2), t, (1.2, 3.0), (.7, 1.2), .8, debut=None if e is None else e + .12)
        V = dict(tete_g=max(0., tl), tete_d=max(0., -tl), tete_b=.35 + .35 * cible(r(3), t, (1., 2.5), (.4, .8)), buste_g=max(0., tb), buste_d=max(0., -tb), poids=.85 * cible(r(4), t, (1.4, 3.2), (.8, 1.3)) + .06 * math.sin(t * 1.3 + ph[0]), souffle=.5 + .5 * math.sin(t * math.tau / (3.1 + .5 * ph[1] / 6.28) + ph[1]), geste=.5 + .5 * math.sin(t * math.tau / (1.7 + .15 * ph[2]) + ph[2]) * (.6 + .4 * math.sin(t * 1.1 + ph[3])))
        for c, v in V.items(): kb[c].value = v; kb[c].keyframe_insert("value", frame=f)


def animate(f):
    x, y, z, cap, rou, tan = K.camera(f); C.location = (x, y, z); C.rotation_quaternion = Quaternion((0, 0, 1), cap) @ Quaternion((1, 0, 0), tan) @ Quaternion((0, 1, 0), rou); vie(f)


_c = [0.]
def _avant(*_): _c[0] = time.process_time()
def _apres(*_): q = time.process_time() - _c[0]; import resource; print("INFO processeur %.1f s, soit %.1f s sur 4 coeurs libres ; memoire %.2f Go" % (q, q / 4, resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1048576), flush=True)
bpy.app.handlers.render_pre.append(_avant); bpy.app.handlers.render_post.append(_apres)
dit("pret"); run("n7_carte", K.LAST, animate, [C], bounces=(2, 1, 1, 1, 3), clamp_indirect=5.0)
