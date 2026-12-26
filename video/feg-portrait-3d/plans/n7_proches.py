"""n7_proches.py : fabrique les 36 personnes des familles du plan n7 (à lancer une fois par plans/n7_proches.sh) → lib/n7/p_<nom>.npz
Corps et vêtements CC0 de MakeHuman posés avec MPFB (outil seulement) ; jupes, pagnes, foulards, coiffures, casques, gilets, canne, porte-bébé : création originale.
Choix des personnes : variable PROCHES=nom1,nom2 (sinon toutes)."""
import os, sys
os.environ["N7_MODULE"] = "1"; sys.path.insert(0, (os.path.join(os.path.dirname(os.path.abspath(__file__)), "..") + "/plans")); sys.dont_write_bytecode = True
from n7_gens import *; import n7_familles as FA; from mathutils import noise
VET2 = {**VET, "raye": "male_casualsuit03", "court_f": "female_casualsuit02", "chemisier": "female_elegantsuit01", "tee_g": "male_casualsuit06"}; V3 = Vector
CLE5 = ["tete_g", "tete_d", "tete_b", "poids", "souffle"]; SIGNE = [(30, 50), (64, 98), (98, 142), (130, 168), (128, 146), (131, 190)]
unit = lambda v: V3(v).normalized()


def bras_vers(r, s, C, o, f):
    """main posée au point C (repère naturel de la personne)"""
    S = head(r, "upperarm01." + s); g = 1 if s == "L" else -1; k = o["k"]; d = unit(C - S)
    if o.get("prise"): dm, pole, pa, doi = V3(o.get("d", (-g * .55, -.60, .15))), V3(o.get("pole", (g, .2, -.9))), V3(o.get("paume", (-g * .3, .5, -.4))), POING; e = .062
    elif o.get("dans"): dm, pole, pa, doi = V3(o.get("d", (d.x, d.y, d.z * .45 - .15))), V3(o.get("pole", (g * .5, .5, -1))), V3(o.get("paume", (d.x * .5, d.y * .5, -.8))), PLAT; e = .085
    else: dm, pole, pa, doi = V3(o.get("d", d + V3((0, 0, -.12)))), V3(o.get("pole", (g * .4, 1, -.5))), V3(o.get("paume", (d.x, .3, 0))), POING if o.get("petit") else REL; e = .070
    dm.normalize(); ik2(r, "upperarm01." + s, "lowerarm01." + s, "wrist." + s, C - dm * e * k, pole); palm_to(r, s, pa); hand_dir(r, s, dm, .9); palm_to(r, s, pa, (0, 0, 1)); fingers(r, s, doi, ABD, POUCE)


def poser3(r, sp, H0, sc, cle=None, assis=None):
    k = H0 / 1.75; f = FA.C[sp["c"]][0] == 0
    for pb in r.pose.bones: pb.rotation_mode = "QUATERNION"; pb.matrix_basis = Matrix()
    upd(); zc = r.data.bones["foot.L"].head_local.z; dx, pd, pg = sp["bassin"], sp["pd"], sp["pg"]; av, co, to = sp["buste"]; p = dx * k; roulis = -dx * 90
    if cle == "poids": p = -dx * k * .6; roulis = dx * 55
    if cle == "souffle": av -= 1.6
    if not assis: rot(r, "root", (0, 1, 0), roulis); ro = r.pose.bones["root"]; ro.matrix = Matrix.Translation((p, (.018 * av / 10) * k, -.006 * k)) @ ro.matrix; upd()
    for b, w in (("spine05", .2), ("spine03", .4), ("spine02", .4)): rot(r, b, (0, 1, 0), (-roulis * .95 + co) * w); rot(r, b, (1, 0, 0), av * w); rot(r, b, (0, 0, 1), to * w)
    rot(r, "spine01", (1, 0, 0), 3.0 + .35 * max(0, av - 4))
    ang = math.radians(sp["a"]); ca, sa = math.cos(-ang), math.sin(-ang)
    def local(G): x, y, z = G[0] - sp["x"], G[1] - sp["y"], G[2]; return V3((x * ca - y * sa, x * sa + y * ca, z)) / sc
    if assis:                                                                          # enfant porté : pieds et mains donnés depuis l'entrejambe, en mètres
        E = (head(r, "upperleg01.L") + head(r, "upperleg01.R")) / 2 - V3((0, 0, .055 * k)); 
        for s, g in (("R", -1), ("L", 1)):
            x, y, z = assis["pied"]; ik2(r, "upperleg01." + s, "lowerleg01." + s, "foot." + s, E + V3((g * x, y, z)) / sc, V3((g * assis.get("ecart", .5), -1, .35))); 
            x, y, z = assis.get("mains", {}).get(s, assis["main"]); ik2(r, "upperarm01." + s, "lowerarm01." + s, "wrist." + s, E + V3((g * x, y, z)) / sc, V3((g, .1, -.5))); palm_to(r, s, (0, 0, -1)); hand_dir(r, s, (-g * .4, -.9, -.1), .9); fingers(r, s, PLAT, ABD, POUCE)
        la, ta, rr = assis.get("tete", (0, 0, 0))
    else:
        for s, (x, y, a) in (("R", pd), ("L", pg)):
            g = 1 if s == "L" else -1; ik2(r, "upperleg01." + s, "lowerleg01." + s, "foot." + s, (g * x * k, y * k, zc), (.16 * g, -1, 0))
            q = r.pose.bones["foot." + s].matrix.to_quaternion(); rotw(r, "foot." + s, r.data.bones["foot." + s].matrix_local.to_quaternion() @ q.inverted()); d = head(r, "toe3-1." + s) - head(r, "foot." + s); rot(r, "foot." + s, (0, 0, 1), g * a - math.degrees(math.atan2(d.x, -d.y)))
        Mb = matrice_os(r, "spine01"); R3 = Mb.to_3x3(); dos = abs((sp["a"] + 180) % 360 - 180) > 90; B = {}
        for q, v in sp["bras"].items(): B[q if q in "LR" else ("L" if (q == "+") != dos else "R")] = v
        for s in "LR":
            g = 1 if s == "L" else -1; v = B[s]; rot(r, "clavicle." + s, (0, 1, 0), -g * 2.6 if cle == "souffle" else g * 3.0)
            if cle in SG and s == SG[cle][0]:                                            # le salut : bras levé de côté, avant-bras qui bat
                (u, w), S_ = SG[cle][1], head(r, "upperarm01." + s); u, w = math.radians(u), math.radians(w); L1, L2 = (head(r, "lowerarm01." + s) - S_).length, (head(r, "wrist." + s) - head(r, "lowerarm01." + s)).length; d1, d2 = unit((g * math.sin(u), -.10, -math.cos(u))), unit((g * math.sin(w), -.16, -math.cos(w)))
                ik2(r, "upperarm01." + s, "lowerarm01." + s, "wrist." + s, S_ + d1 * L1 + d2 * L2, d1); palm_to(r, s, (0, -1, 0)); hand_dir(r, s, d2, .9); palm_to(r, s, (0, -1, 0), (0, 0, 1)); fingers(r, s, PLAT, {2: 9., 3: 2.5, 4: -4., 5: -11.}, POUCE); continue
            if isinstance(v, str):
                (x, y, z), pole, paume, dirm, doigts = BRAS[v]; x -= .012 * f * (x > .1); W = lambda q: R3 @ V3((g * q[0], q[1], q[2])); ik2(r, "upperarm01." + s, "lowerarm01." + s, "wrist." + s, Mb @ (V3((g * x, y, z)) * k), W(pole)); palm_to(r, s, W(paume)); hand_dir(r, s, W(dirm), .9); palm_to(r, s, W(paume), (0, 0, 1)); fingers(r, s, doigts, ABD, POUCE)
            else: bras_vers(r, s, local(v[1]), {"k": k, "petit": sp["H"] < 1.4, **v[2]}, f)
        la, ta, rr = sp["tete"]
    if cle == "tete_g": la += 26
    if cle == "tete_d": la -= 26
    if cle == "tete_b": ta += 14
    for b, w in (("neck01", .22), ("neck02", .18), ("neck03", .20), ("head", .40)): rot(r, b, (0, 0, 1), la * w)
    ax = Q((0, 0, 1), la * .8) @ V3((1, 0, 0))
    for b, w in (("neck01", .25), ("neck03", .25), ("head", .5)): rotw(r, b, Quaternion(ax, math.radians(ta * w))); rotw(r, b, Quaternion(Q((0, 0, 1), la) @ V3((0, 1, 0)), math.radians(rr * w)))
    upd()
SG = {}


# ------------------------------------------------------------------ étoffes tombantes : enveloppe convexe du corps, tranche par tranche
TH = np.arange(72) / 72 * math.tau; UU = np.c_[np.cos(TH), np.sin(TH)]; COSD = np.cos(TH[:, None] - TH[None])
def rayon(p2):
    h = (p2 @ UU.T).max(0); return np.where(COSD > .10, h[None] / np.maximum(COSD, .10), 9.).min(1)
def anneaux(pts, zs, aisance, pente, dz_max, c, k):
    """rayon de l'étoffe à chaque hauteur : au moins le corps, jamais plus rentrant que « pente » (m/m) ; pente > 0 : la jupe s'évase"""
    R, prec = [], None; dz = max(dz_max, 1.2 * abs(zs[1] - zs[0]))
    for i, z in enumerate(zs):
        b = pts[np.abs(pts[:, 2] - z) < dz]; r = rayon(b[:, :2] - c) + aisance * k if len(b) > 3 else (prec if prec is not None else np.full(72, .12 * k))
        if prec is not None: r = np.maximum(r, prec + (zs[i - 1] - z) * pente)
        r = (np.roll(r, 1) + 2 * r + np.roll(r, -1)) / 4; R.append(r); prec = r
    return np.array(R)
def etoffe(R, zs, c, ferme=.010):
    """anneaux → sommets, avec un retour intérieur en bas et en haut"""
    P = [np.c_[c + R[i][:, None] * UU, np.full(72, zs[i])] for i in range(len(zs))]; P += [np.c_[c + (R[-1] - ferme * .6)[:, None] * UU, np.full(72, zs[-1] + .001)], np.c_[c + (R[-1] - ferme * 1.6)[:, None] * UU, np.full(72, zs[-1] + .09)]]; return np.concatenate(P).astype(np.float32)
def faces_anneaux(n, m=72):
    j = np.arange(m); return np.concatenate([np.stack([i * m + j, (i + 1) * m + j, (i + 1) * m + (j + 1) % m, i * m + (j + 1) % m], 1) for i in range(n - 1)]).astype(np.int32)


# ------------------------------------------------------------------ coiffures (repère : centre du crâne d'un adulte, avant = -Y)
def boule(c, r, n=18, m=12, bosse=.06, ech=22., seed=0., ecrase=(1, 1, 1)):
    P = []
    for i in range(m + 1):
        t = i / m * math.pi
        for j in range(n): f = j / n * math.tau; d = V3((math.sin(t) * math.cos(f), math.sin(t) * math.sin(f), math.cos(t))); q = 1 + bosse * noise.noise(d * ech * r * 6 + V3((seed, 0, 0))) + bosse * .6 * noise.noise(d * ech * r * 15 + V3((0, seed, 0))); P.append(V3(c) + V3((d.x * ecrase[0], d.y * ecrase[1], d.z * ecrase[2])) * r * q)
    return np.array(P, np.float32), np.concatenate([np.stack([i * n + np.arange(n), i * n + (np.arange(n) + 1) % n, (i + 1) * n + (np.arange(n) + 1) % n, (i + 1) * n + np.arange(n)], 1)[:, ::-1] for i in range(m)]).astype(np.int32)
def reunir(L):
    V_, F_, d = [], [], 0
    for v, f in L: V_.append(np.asarray(v, np.float32)); F_.append(np.asarray(f) + d); d += len(v)
    return np.concatenate(V_), np.concatenate(F_).astype(np.int32)
def calotte(v, F, ep, seed, bosse=.35):
    """cheveux courts : la peau du crâne au-dessus de la ligne des cheveux, décollée de ep mètres (repère du crâne)"""
    x, y, z = v.T; zl = np.interp(y, [-.115, -.075, -.03, .02, .06, .11], [.052, .046, .010, -.005, -.060, -.082]); ok = (z > zl) & (np.linalg.norm(v, axis=1) < .165) & ~((np.abs(x) > .076) & (z < .034) & (y < .045)); Fs = F[ok[F].all(1)]; ids, inv = np.unique(Fs, return_inverse=True); Fs = inv.reshape(-1, 4); p = v[ids]; n = normales(p, Fs); E = np.concatenate([Fs[:, [0, 1]], Fs[:, [1, 2]], Fs[:, [2, 3]], Fs[:, [3, 0]]]); Es = np.sort(E[E[:, 0] != E[:, 1]], 1); u, c = np.unique(Es, axis=0, return_counts=True); b = np.zeros(len(ids), bool); b[u[c == 1].ravel()] = True
    d = p / np.maximum(np.linalg.norm(p, axis=1, keepdims=True), 1e-6); n = n * .4 + d * .6; q = np.array([noise.noise(V3(a) * 60 + V3((seed, 0, 0))) + .6 * noise.noise(V3(a) * 140 + V3((0, seed, 0))) for a in p]); return (p + n * (np.where(b, .001, ep * (1 + bosse * q)))[:, None]).astype(np.float32), Fs.astype(np.int32)
def foulard(rng, bas=False):
    """foulard noué : bandeau au front, volume vers l'arrière, plis en biais, nœud"""
    n, m = 48, 18; P = []; ph = rng.uniform(0, 6.28)
    for i in range(m + 1):
        t = i / m
        for j in range(n):
            f = j / n * math.tau; cx, cy = math.sin(f), -math.cos(f); av = (1 - cy) / 2 if False else (1 + math.cos(f)) / 2; zb = .040 * av - .062 * (1 - av); haut = (.128 if bas else .158) + (0 if bas else .018 * (1 - av)); r = (1 - t ** (2.6 if not bas else 2.2)) ** .5 if t < 1 else 0.; gon = 1 + (.03 if bas else .16) * math.sin(math.pi * min(1, t * 1.25)) ; a, b = .0865 * gon, .1080 * gon; pli = .0042 * math.sin(7 * t * 3.1 + 2.0 * f + ph) + .0025 * math.sin(3 * f - 9 * t + ph); z = zb + (haut - zb) * t; r = max(r, .02)
            P.append(((a * r + pli * r) * cx, (b * r + pli * r) * cy + .010 + (.0 if bas else .026) * t, z + pli * .6))
    F = np.concatenate([np.stack([i * n + np.arange(n), i * n + (np.arange(n) + 1) % n, (i + 1) * n + (np.arange(n) + 1) % n, (i + 1) * n + np.arange(n)], 1) for i in range(m)]); L = [(np.array(P, np.float32), F)]
    if bas: L += [boule((.012, .118, -.052), .020, bosse=.2), boule((-.016, .124, -.066), .017, bosse=.2)]
    else: L += [boule((.040, -.062, .118), .026, bosse=.25, seed=2., ecrase=(1.25, .8, .9)), boule((-.012, -.076, .108), .022, bosse=.25, seed=5., ecrase=(1.1, .8, 1.1))]
    return reunir(L)
def coiffure2(genre, v, F, rng):
    s = float(rng.uniform(0, 50)); L = []
    if genre in ("court",): return [(*calotte(v, F, .0085, s), 6)]
    if genre == "afro": return [(*calotte(v, F, .052, s, .20), 6)]
    if genre in ("foulard", "foulard_bas"): return [(*foulard(rng, genre == "foulard_bas"), 9)]
    L.append(calotte(v, F, .0070, s, .25))
    if genre == "chignon": L += [boule((0, .098, .036), .060, bosse=.10, seed=s, ecrase=(1.30, .95, .85))]
    if genre == "couettes": L += [boule((g * .098, .030, .070), .049, bosse=.12, seed=s + g) for g in (-1, 1)]
    if genre in ("queue", "chignon_bas"):
        t = np.linspace(0, 1, 12)
        if genre == "queue": L.append(tubes([(np.c_[.006 * np.sin(5 * t), .098 + .060 * np.sin(t * 2.4), .020 - .20 * t], .034 * np.array([.4, .75, .95, 1.05, 1.05, 1, .95, .9, .8, .65, .45, .12]))], 12))
        else: L.append(boule((0, .120, -.050), .040, bosse=.12, seed=s))
    if genre == "tresses":
        ch = []
        for q in range(26):
            a = math.radians(-128 + 256 * q / 25); x, y = .088 * math.sin(a), .010 + .094 * math.cos(a); t = np.linspace(0, 1, 10); Lg = rng.uniform(.27, .34); ch.append((np.c_[x * (1 + .16 * t) + rng.normal(0, .004) * t, y * (1 + .10 * t), .030 - Lg * t], .0072 * (1 - .3 * t) * (1 + .18 * np.sin(t * 60))))
        L.append(tubes(ch, 6))
    return [(*reunir(L), 6)]


def gilet_de(v, Fq, comp, haut, hab, k):
    """gilet : torse du vêtement (tiré du repos), lissé, décollé (repris de n7_gens.py)"""
    ce = v[Fq].mean(1) / k; ax = np.abs(ce[:, 0]); sel = (ax < .178) & (ce[:, 2] > .86) & (ce[:, 2] < 1.52) & np.array([comp[a] in haut for a in Fq[:, 0]])
    if hab == "salopette": sel = (ax < .178) & (ce[:, 2] > .90) & (ce[:, 2] < 1.52)
    sel &= ~((ce[:, 1] < 0) & (ax < np.clip((ce[:, 2] - 1.16) * .30, 0, 1)) & (ce[:, 2] > 1.17)); sel &= ~((ax < .070) & (ce[:, 2] > 1.455)); fn = np.cross(v[Fq[:, 2]] - v[Fq[:, 0]], v[Fq[:, 3]] - v[Fq[:, 1]]); fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-9); cc = (v[Fq].mean(1) - np.array([0, .01, 0])); cc[:, 2] = 0; sel &= (fn * cc).sum(1) + np.maximum(fn[:, 2], 0) * .08 > 0
    Fg = Fq[sel]; idg, inv = np.unique(Fg, return_inverse=True); Fg = inv.reshape(-1, 4); E = np.concatenate([Fg[:, [0, 1]], Fg[:, [1, 2]], Fg[:, [2, 3]], Fg[:, [3, 0]]]); E = E[E[:, 0] != E[:, 1]]; Es = np.sort(E, 1); u, ix, cnt = np.unique(Es, axis=0, return_index=True, return_counts=True); bord = E[ix[cnt == 1]]; deg = np.zeros(len(idg)); np.add.at(deg, u[:, 0], 1); np.add.at(deg, u[:, 1], 1); surb = np.zeros(len(idg), bool); surb[bord.ravel()] = True
    def gilet(vp):
        p = vp[idg].astype(np.float64); vb = p.copy()
        for it in range(12):
            s = np.zeros_like(p); np.add.at(s, u[:, 0], p[u[:, 1]]); np.add.at(s, u[:, 1], p[u[:, 0]]); q = s / np.maximum(deg, 1)[:, None]; sb = np.zeros_like(p); db = np.zeros(len(p)); np.add.at(sb, bord[:, 0], p[bord[:, 1]]); np.add.at(sb, bord[:, 1], p[bord[:, 0]]); np.add.at(db, bord.ravel(), 1); q = np.where(surb[:, None], sb / np.maximum(db, 1)[:, None], q); w = np.where(surb, .62, .50)[:, None]; p = p * (1 - w) + q * w
        n_ = normales(p, Fg); ex = p + n_ * (.016 * k); d = ((vb + n_ * .009 * k - ex) * n_).sum(1); ex = ex + n_ * np.maximum(d, 0)[:, None]; return np.concatenate([ex, ex[bord].reshape(-1, 3) - n_[bord].reshape(-1, 3) * .013 * k]).astype(np.float32)
    nb = len(bord); a0 = len(idg); return gilet, np.r_[Fg, np.stack([bord[:, 1], bord[:, 0], a0 + 2 * np.arange(nb), a0 + 2 * np.arange(nb) + 1], 1)], np.concatenate([v[idg], v[idg][bord].reshape(-1, 3)])


PORTES = {  # enfants portés : (corps, taille, habit, coiffure, entrejambe dans le repère du porteur (m), angle, posture)
    "epaules": dict(c="e2", H=.98, hab="tee_g", court=.52, coif="court", souliers="shoes06", ou=(.185, .020, 1.490), a=0, assis=dict(pied=(.080, -.190, -.235), ecart=.25, main=(.265, -.040, .560), mains2={"L": (.330, -.050, .455), "R": (.215, -.050, .590)}, tete=(0, 0, -4))),
    "bras": dict(c="e2", H=.84, hab="tee_g", court=.52, coif="court", souliers="shoes05", ou=(.265, -.055, 1.150), a=-42, assis=dict(pied=(.110, -.120, -.150), main=(.060, -.170, .240), ecart=.9, tete=(-16, 6, 4))),
    "dos": dict(c="bebe", H=.70, hab="tee_g", coif="court", souliers=None, ou=(0, .165, .985), a=0, assis=dict(pied=(.180, -.125, -.090), main=(.060, -.060, .150), ecart=1.6, tete=(38, 10, 8)))}


def fabriquer3(sp, porte=None):
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    for c in (bpy.data.meshes, bpy.data.armatures, bpy.data.materials, bpy.data.images):
        for x in list(c):
            if x.users == 0: c.remove(x)
    petit = None; genre_porte = "epaules" if sp.get("epaules") else "bras" if sp.get("porte") else "dos" if sp.get("bebe") else None
    if genre_porte: q = PORTES[genre_porte]; petit = fabriquer3({**FA.DEB, "nom": sp["nom"] + "_petit", "x": 0, "y": 0, "bassin": 0, "pd": (.06, 0, 0), "pg": (.06, 0, 0), "bras": {}, **q}, porte=q)
    petit2 = fabriquer3({**FA.DEB, "nom": sp["nom"] + "_petit", "x": 0, "y": 0, "bassin": 0, "pd": (.06, 0, 0), "pg": (.06, 0, 0), "bras": {}, **q, "assis": {**q["assis"], "mains": q["assis"]["mains2"]}}, porte=q) if genre_porte == "epaules" else None      # le même, bras balancés : une forme clé
    if genre_porte:
        for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    t0 = time.time(); nom, hab = sp["nom"], sp["hab"]; rng = np.random.default_rng(sum(ord(q) * (i + 7) for i, q in enumerate(nom))); ge, ag, mu, po, ta, pr, cib = FA.C[sp["c"]]
    bm = HumanService.create_human(mask_helpers=True, detailed_helpers=True, extra_vertex_groups=True, feet_on_ground=True, scale=.1, macro_detail_dict={"gender": float(ge), "age": ag, "muscle": mu, "weight": po, "proportions": pr, "height": ta, "cupsize": .45, "firmness": .6, "race": {"asian": 0., "caucasian": 0., "african": 1.}})
    for n, w in cib.items(): TargetService.load_target(bm, TargetService.target_full_path(n), weight=w, name=n)
    r = HumanService.add_builtin_rig(bm, "default"); hb = VET2[hab]; add = lambda g, q: HumanService.add_mhclo_asset("%s/clothes/%s/%s.mhclo" % (SYS, g, q), bm, asset_type="Clothes", subdiv_levels=0, material_type="MAKESKIN")
    vt = add(hb, hb); sh = add(sp["souliers"], sp["souliers"]) if sp.get("souliers") else None; ch = add("fedora01", "fedora01") if sp.get("coif") == "chapeau" else None; objs = [o for o in (bm, vt, sh, ch) if o]
    for o in objs:
        for m in o.modifiers:
            if m.type == "SUBSURF": m.show_viewport = m.show_render = False
            if o is bm and m.type == "MASK" and hb.split("_")[1] in (m.vertex_group or "").lower() + m.name.lower() and (sp.get("court") or porte): m.show_viewport = m.show_render = False
    if "MASQUES" in os.environ: print("INFO masques", [(m.name, m.type, getattr(m, "vertex_group", "")) for m in bm.modifiers])
    upd(); dg = bpy.context.evaluated_depsgraph_get
    for pb in r.pose.bones: pb.rotation_mode = "QUATERNION"; pb.matrix_basis = Matrix()
    upd(); B0 = [lire(o, dg(), True) for o in objs]; H0 = float(B0[0][0][:, 2].max()); k = H0 / 1.75; sc = sp["H"] / H0
    v, ls, lt, li, uv = B0[1]; comp = composantes(len(v), ls, lt, li); zmax = {c: v[comp == c][:, 2].max() for c in np.unique(comp)}; zmin = {c: v[comp == c][:, 2].min() for c in np.unique(comp)}; Fh = quads_de(ls, lt, li)
    if hab == "salopette": haut = {c for c in zmax if zmax[c] > 1.30 * k and zmin[c] > .95 * k and np.abs(v[comp == c][:, 0]).max() > .24 * k}
    else: haut = {c for c in zmax if zmax[c] > 1.22 * k or zmin[c] > 1.0 * k}
    seul = len([c for c in zmax if (comp == c).sum() > 1200]) == 1 and hab != "salopette"; c4 = v[Fh].mean(1) / k
    if seul: haut = set(zmax); mh = np.where((c4[:, 2] > 1.035) | (np.abs(c4[:, 0]) > .25), 1, 2).astype(np.int32)
    else: mh = np.array([1 if comp[li[s]] in haut else 2 for s in ls], np.int32)
    garde = np.ones(len(ls), bool)
    if sp.get("jupe"): garde &= mh != 2
    if sp.get("court"): garde &= ~((mh == 2) & (c4[:, 2] < sp["court"]))
    # vêtements plus amples, avec de vrais plis
    rp = v / k; rx, rz = np.abs(rp[:, 0]), rp[:, 2]; gr = V3((*rng.uniform(0, 50, 3),)); nz = lambda e, dec=0: np.array([noise.noise(V3(q) * e + gr + V3((dec, 0, 0))) for q in rp]); n1, n2, n3 = nz(7.), nz(16., 9.), nz(3.2, 4.); bv = np.zeros(len(v), bool); bv[li[np.isin(np.repeat(np.arange(len(ls)), lt), np.nonzero(mh == 2)[0])]] = True; fen = lambda x, c, w: np.exp(-((x - c) / w) ** 2)
    jambe = np.where(bv & (rz < .86), .020 - .006 * np.clip((rz - .45) / .4, 0, 1) + .010 * fen(rz, .10, .12), 0) + np.where(bv & (rz >= .86), .007, 0); plis = np.where(bv, (.011 * fen(rz, .16, .13) + .006 * fen(rz, .52, .09) + .005 * fen(rz, .86, .07)) * np.sin(rz * 2 * math.pi / .062 + 5.0 * n1 + 3 * n3) + .008 * n1 + .004 * n2, 0)
    bras_ = np.clip((rx - .20) / .10, 0, 1); aa = np.hypot(rx - .17, rz - 1.42); plis = np.where(~bv, (.006 + .010 * bras_ + .006 * fen(rz, 1.06, .10)) * .75 + (.008 * bras_ * fen(aa, .30, .12) + .004 * bras_ + .005 * fen(rz, 1.05, .08) * (1 - bras_)) * np.sin(aa * 2 * math.pi / .055 + 4.5 * n1) + .007 * n1 + .003 * n2, plis)
    enf = ((jambe + plis) * (.8 if hab == "veste" else .55 if hab in ("femme", "court_f", "chemisier") else 1.) * np.clip((rz - .035) / .03, 0, 1) * k).astype(np.float32); ampleur = lambda vp: (vp + normales(vp, Fh) * enf[:, None]).astype(np.float32); f_gilet = None
    if sp.get("gilet"): f_gilet, Fgil, rep_g = gilet_de(v, Fh, comp, haut, hab, k)
    # tête : casque, cheveux, foulard
    hd, hls, hlt, hli, _ = B0[0]; zt = r.data.bones["head"].head_local.z; hh = H0 - zt; tm = hd[hd[:, 2] > H0 - .55 * hh]; larg = float(np.percentile(np.abs(tm[:, 0]), 92) * 2); crane = hd[hd[:, 2] > H0 - .30 * hh]; cy = float((crane[:, 1].min() + crane[:, 1].max()) / 2); e = larg / .152; cc = np.array([0, cy - .004 * e, H0 - .112 * e]); attache = []; print("INFO %s : taille naturelle %.3f, echelle %.3f, tete %.3f x %.3f (e %.2f)" % (nom, H0, sc, larg, hh, e))
    if sp.get("casque"): Cv, Cf = casque(); inc = Q((1, 0, 0), rng.normal(-3, 2)) @ Q((0, 0, 1), rng.normal(0, 3)); attache.append(("head", (np.array([inc @ V3(p) for p in Cv]) * (1.0 + .02 * (ge - .5)) * (e if e < .94 else 1.) + cc).astype(np.float32), Cf, 5, cc))
    if sp.get("coif") and sp["coif"] != "chapeau":
        Fb = quads_de(hls, hlt, hli)
        for Hv, Hf, mt in coiffure2(sp["coif"] if not (sp.get("casque") and sp["coif"] in ("queue", "tresses", "chignon_bas")) else sp["coif"], (hd - cc) / e, Fb, rng):
            if sp.get("casque"): bas = Hv[:, 2] < .012; Hv = np.where(bas[:, None], Hv, Hv * [.86, .86, .55]) 
            attache.append(("head", (Hv * e + cc).astype(np.float32), Hf, mt, cc))
    SG.clear(); cles = list(CLE5)
    if sp.get("signe"):
        for j, a in enumerate(SIGNE): SG["s%d" % (j + 1)] = ("L" if abs((sp["a"] + 180) % 360 - 180) < 90 else "R", a); cles.append("s%d" % (j + 1))
    assis = sp.get("assis"); poser3(r, sp, H0, sc, None, assis); fixes = []
    if sp.get("canne"):
        ang = math.radians(-sp["a"]); X, Y = sp["canne"][0] - sp["x"], sp["canne"][1] - sp["y"]; lx, ly = (X * math.cos(ang) - Y * math.sin(ang)) / sc, (X * math.sin(ang) + Y * math.cos(ang)) / sc; t = np.linspace(0, 1, 9); a = np.linspace(0, math.pi * .85, 7)
        h = .835 / sc; fixes.append((*tubes([(np.r_[np.c_[lx + .012 * (1 - t), ly - .02 * (1 - t), t * (h - .02)], np.c_[np.full(7, lx), ly + .032 - .032 * np.cos(a), h + .034 * np.sin(a)][1:]], np.r_[.0125 * np.ones(9), .0135 * np.ones(6)])], 8), 8))
    if petit:                                                                          # l'enfant porté suit le dos du porteur
        Mi = np.array(matrice_os(r, "spine02").inverted()); pv = petit["v"] / sc
        for a_, (fa, mt) in enumerate(petit["blocs"]): attache.append(("spine02", (pv @ Mi[:3, :3].T + Mi[:3, 3]).astype(np.float32), fa, mt, None))
    sel0 = (np.abs(B0[0][0][:, 0]) < .27 * k) & (B0[0][0][:, 2] < 1.12 * k); sel1 = (np.abs(v[:, 0]) < .24 * k) & (v[:, 2] < 1.12 * k); tor0 = (np.abs(B0[0][0][:, 0]) < .19 * k) & (B0[0][0][:, 2] > .78 * k) & (B0[0][0][:, 2] < 1.36 * k); tor1 = (np.abs(v[:, 0]) < .19 * k) & (v[:, 2] > .78 * k) & (v[:, 2] < 1.36 * k); ph = rng.uniform(0, 6.28, 8); J = sp.get("jupe")
    if J:
        zj = np.linspace((1.045 if J["robe"] else 1.030) * k, J["bas"] * k, 26); wj = ((zj[0] - zj) / (zj[0] - zj[-1])) ** 1.25; ns = {"evasee": (6, 9, 13), "droite": (4, 7, 10), "pagne": (3, 5, 8)}[J["forme"]]
        fold = sum(a * np.sin(n * TH[None] + ph[i] + 1.3 * wj[:, None] * (i - 1)) for i, (n, a) in enumerate(zip(ns, (.55, .75, .35)))) * wj[:, None] * J["plis"]
    def tout():
        L = [lire(o, dg()) for o in objs]; L[1] = ampleur(L[1])
        if f_gilet: L.append(f_gilet(L[1]))
        if J:
            pts = np.concatenate([L[0][sel0], L[1][sel1]]); c = np.append(((head(r, "upperleg01.L") + head(r, "upperleg01.R")) / 2).to_tuple()[:2], []); R = anneaux(pts, zj, .009, {"evasee": J["ample"], "droite": J["ample"], "pagne": -.13}[J["forme"]], .012 * k, c, k)
            if J["forme"] == "pagne": s_ = (TH - 5.25) % math.tau; R = R + (.010 * np.exp(-s_ / .8) * k)[None]
            L.append(etoffe(R * (1 + fold), zj, c))
        porte_v = None
        for os_, pv, _, _, _ in attache:
            M_ = np.array(matrice_os(r, os_)); q = (pv @ M_[:3, :3].T + M_[:3, 3]).astype(np.float32); L.append(q)
            if os_ == "spine02": porte_v = q
        if sp.get("bebe"):
            zb = np.linspace(1.255 / sc, .895 / sc, 16); q = porte_v[porte_v[:, 2] < 1.245 / sc]; pts = np.concatenate([L[0][tor0], L[1][tor1], q]); c = np.append(head(r, "spine03").to_tuple()[:2], []) + [0, .04]; R = anneaux(pts, zb, .008, -.35, .014 * k, c, k); u = (zb[0] - zb) / (zb[0] - zb[-1]); L.append(etoffe(R * (1 + .012 * np.sin(9 * u[:, None] * 3 + 2 * np.sin(TH)[None] + ph[0]) * np.sin(math.pi * u)[:, None]), zb, c))
        for pv, _, _ in fixes: L.append(pv)
        return np.concatenate(L)
    base = tout(); D = []
    if not assis:
        for c in cles: poser3(r, sp, H0, sc, c); D.append(tout() - base)
        if petit2:                                                                      # petit_b : les bras se balancent ; petit_p : il se penche
            poser3(r, sp, H0, sc); jj = [j for j, a_ in enumerate(attache) if a_[0] == "spine02"]; ou = np.array(PORTES["epaules"]["ou"]); w_ = math.radians(9); q0 = petit["v"] - ou; pen = np.c_[q0[:, 0] * math.cos(w_) + q0[:, 2] * math.sin(w_), q0[:, 1], q0[:, 2] * math.cos(w_) - q0[:, 0] * math.sin(w_)]; hp = np.clip(q0[:, 2] / .12, 0, 1)[:, None]; pen = q0 + (pen - q0) * hp + ou
            for nk, vv in (("petit_b", petit2["v"]), ("petit_p", pen)):
                old = [attache[j] for j in jj]
                for j in jj: attache[j] = ("spine02", ((vv / sc) @ Mi[:3, :3].T + Mi[:3, 3]).astype(np.float32), *attache[j][2:])
                D.append(tout() - base); cles.append(nk)
                for j, a_ in zip(jj, old): attache[j] = a_
    LS, LT, LI, UV, MT, RP, BL = [], [], [], [], [], [], []; dv = dl = 0
    def ajoute(ls, lt, li, uv, mt, rp, g=None):
        nonlocal dv, dl
        if g is not None and not g.all(): ij = np.repeat(np.arange(len(ls)), lt); kk = g[ij]; li, uv = li[kk], uv[kk]; lt, mt = lt[g], mt[g]; ls = np.r_[0, np.cumsum(lt)[:-1]]
        LS.append(ls + dl); LT.append(lt); LI.append(li + dv); UV.append(uv); MT.append(mt); RP.append(rp); dl += len(li); dv += len(rp)
    def ajoute_q(F, rp, mt):
        F = np.asarray(F); tri = F[:, 2] == F[:, 3]; n_ = np.where(tri, 3, 4); s_ = np.r_[0, np.cumsum(n_)[:-1]]; li_ = np.concatenate([f[:m] for f, m in zip(F, n_)]) if tri.any() else F.ravel(); ajoute(s_.astype(np.int32), n_.astype(np.int32), li_.astype(np.int32), np.zeros((len(li_), 2), np.float32), np.full(len(F), mt, np.int32), rp)
    mts = [0, None, 4, 9] if sh else [0, None, 9]
    for b, mt in zip(B0, mts): m_ = mh if mt is None else np.full(len(b[1]), mt, np.int32); ajoute(b[1], b[2], b[3], b[4], m_, b[0] / k, garde if mt is None else None)
    if f_gilet: ajoute_q(Fgil, rep_g / k, 3)
    if J: n_ = len(zj) + 2; i0 = dv; ajoute_q(faces_anneaux(n_), base[i0:i0 + n_ * 72] / k, 10)
    for os_, pv, pf, mt, c in attache:
        if isinstance(pf, tuple): i0 = dv; ls_, lt_, li_, uv_, mt_, rp_ = pf; ajoute(ls_, lt_, li_, uv_, mt_, rp_)
        else: ajoute_q(pf, (pv - c) if c is not None else pv, mt)
    if sp.get("bebe"): i0 = dv; ajoute_q(faces_anneaux(18), base[i0:i0 + 18 * 72] / k, 9)
    for pv, pf, mt in fixes: ajoute_q(pf, pv, mt)
    T = dict(ls=np.concatenate(LS), lt=np.concatenate(LT), li=np.concatenate(LI), uv=np.concatenate(UV).astype(np.float32), mt=np.concatenate(MT).astype(np.int8), rp=np.concatenate(RP).astype(np.float32)); assert len(T["rp"]) == len(base), (len(T["rp"]), len(base))
    if assis:                                                                          # rendu dans le repère du porteur, en mètres
        E = np.array((head(r, "upperleg01.L") + head(r, "upperleg01.R")) / 2 - V3((0, 0, .055 * k))); q = (base - E) * sc; a = math.radians(porte["a"]); q = np.c_[q[:, 0] * math.cos(a) - q[:, 1] * math.sin(a), q[:, 0] * math.sin(a) + q[:, 1] * math.cos(a), q[:, 2]] + np.array(porte["ou"]); mt = T["mt"].astype(np.int32); mt = np.where(mt == 1, 9, np.where(mt == 2, 2, mt)); mt = np.where(mt == 2, 11, mt); return {"v": q, "blocs": [((T["ls"], T["lt"], T["li"], T["uv"], mt, T["rp"]), None)]}
    np.savez_compressed(OUT + "/p_%s.npz" % nom, v=(base * sc).astype(np.float32), d=np.stack([(q * sc) for q in D]).astype(np.float16), cles=np.array(cles), h=np.float32(sp["H"]), habit=hb, **T); print("INFO %s : %d sommets, %d faces, %.1f s" % (nom, len(base), len(T["ls"]), time.time() - t0), flush=True)


L_ = os.environ.get("PROCHES"); L_ = L_.split(",") if L_ else [p["nom"] for p in FA.PERSONNES]
for p in sorted(FA.PERSONNES, key=lambda q: L_.index(q["nom"]) if q["nom"] in L_ else 99):                       # les personnes demandées d'abord, puis celles qui manquent
    if p["nom"] in L_ or not os.path.exists(OUT + "/p_%s.npz" % p["nom"]):
        try: fabriquer3(p)
        except Exception: import traceback; traceback.print_exc(); print("INFO ECHEC", p["nom"], flush=True)
print("INFO PROCHES TERMINE")
