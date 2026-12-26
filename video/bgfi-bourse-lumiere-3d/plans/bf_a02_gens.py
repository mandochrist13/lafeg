"""bf_a02_gens.py : la famille assise sur le seuil (A02), toujours floue → lib/bf/a02_g_pere.npz, a02_g_mere.npz, a02_g_enfant.npz (v, f, c = couleur linéaire par sommet)
Corps MakeHuman et vêtements CC0 posés avec MPFB (outil seulement) ; réutilise, sans les modifier, les fonctions de n9a_gens.py et poselib.py. Coiffures, pagne et couleurs : création originale. Origine : le bord du siège, sous le bassin ; ils regardent vers -Y ; le sol est 0,34 m plus bas."""
import bpy, sys, os, math, time, numpy as np
B3D = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); exec(compile(open(B3D + "/plans/n9a_gens.py").read().split("\nfor i, sp in enumerate(V):")[0], "n9a_gens", "exec")); OUT = B3D + "/lib/bf"
SOL = -.34; PEAU, CHEVEUX = np.array((.105, .052, .030)), np.array((.010, .008, .008))


def anneaux(P, W, E, n=28, dents=0.):
    """manche souple autour d'un chemin : P (m, 3), demi-largeurs W (en x), demi-épaisseurs E"""
    P, W, E = np.asarray(P, float), np.asarray(W, float), np.asarray(E, float); t = np.linspace(0, 1, len(P)); u = np.linspace(0, 1, 26); P = np.stack([np.interp(u, t, P[:, k]) for k in range(3)], 1)
    for _ in range(3): P[1:-1] = P[1:-1] * .5 + (P[:-2] + P[2:]) * .25
    W, E = np.interp(u, t, W), np.interp(u, t, E); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); b = np.cross(T, (1, 0, 0)); b /= np.linalg.norm(b, axis=1, keepdims=True); a = np.arange(n) / n * math.tau; g = 1 + dents * np.cos(a * 9)[None] * u[:, None]; V_ = P[:, None] + np.array([1., 0, 0]) * (W[:, None] * np.cos(a) * g)[..., None] + b[:, None] * (E[:, None] * np.sin(a) * g)[..., None]; i, j = np.meshgrid(np.arange(25), np.arange(n), indexing="ij"); i, j = i.ravel(), j.ravel(); return V_.reshape(-1, 3), np.stack([i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j], 1), np.repeat(u, n), np.tile(a, 26)


def wax(p, q, c1, c2, c3):
    """imprimé simple : pastilles et chevrons"""
    a = np.sin(p * 46) * np.sin(q * 5); b = np.sin(p * 46 + q * 5) * .5 + .5; c = np.where((a > .35)[:, None], c2, c1); return np.where(((np.abs(a) < .10) & (b > .3))[:, None], c3, c)


GENS = {
    "pere": dict(corps=dict(gender=1., age=.60, muscle=.62, weight=.56, proportions=.6, height=.56), habit=SYS + "male_casualsuit04", buste=(26, 0, 4), tete=(24, -10, 3), haut=(.34, .42, .56), bas=(.050, .055, .075), pieds=((.13, -.50), (.15, -.44)), mains=(((.035, -.46, .17), (1, .2, -.4), (-.7, .1, -.7), (-.3, -.9, -.45)), ((.045, -.47, .15), (1, .2, -.4), (-.7, .1, -.7), (-.3, -.9, -.45)))),
    "mere": dict(corps=dict(gender=0., age=.56, muscle=.50, weight=.62, proportions=.55, height=.50), habit=SYS + "female_casualsuit02", buste=(8, -7, -10), tete=(-28, 12, -9), haut=(.62, .20, .045), bas=(.62, .20, .045), pieds=((.07, -.46), (.07, -.48)), mains=(((.10, -.34, .19), (1, .1, -.5), (-.1, 0, -1), (-.35, -.9, -.1)), ((.40, -.10, .36), (.5, .8, -.6), (-.6, -.6, -.4), (.35, -.75, -.55)))),
    "enfant": dict(corps=dict(gender=0., age=.150, muscle=.5, weight=.5, proportions=.5, height=.5), habit=SYS + "male_casualsuit02", buste=(10, 9, 6), tete=(18, -6, 12), haut=(.80, .56, .13), bas=(.055, .11, .24), pieds=((.09, -.36), (.08, -.30)), mains=(((.07, -.26, .12), (1, .1, -.4), (0, 0, -1), (-.2, -.95, -.2)), ((.07, -.25, .12), (1, .1, -.4), (0, 0, -1), (-.2, -.95, -.2)))),
}


def faire(nom):
    t0 = time.time(); c = GENS[nom]
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    bm = HumanService.create_human(mask_helpers=True, detailed_helpers=True, extra_vertex_groups=True, feet_on_ground=True, scale=.1, macro_detail_dict=dict(c["corps"], cupsize=.45, firmness=.6, race={"asian": 0., "caucasian": 0., "african": 1.})); r = HumanService.add_builtin_rig(bm, "default"); d = c["habit"]; mh = next(f for f in os.listdir(d) if f.endswith(".mhclo")); vt = HumanService.add_mhclo_asset(d + "/" + mh, bm, asset_type="Clothes", subdiv_levels=0, material_type="MAKESKIN")
    for o in (bm, vt):
        for m in o.modifiers:
            if m.type == "SUBSURF": m.show_viewport = m.show_render = False
    for pb in r.pose.bones: pb.rotation_mode = "QUATERNION"; pb.matrix_basis = Matrix()
    upd(); dg = bpy.context.evaluated_depsgraph_get; v0 = lire(bm, dg())[0]; H = float(v0[:, 2].max()); k = H / 1.75; hz = head(r, "upperleg01.L").z; fesse = .095 * k; dz = fesse - hz; dy = -.02
    av, co, to = c["buste"]
    for b, w in (("spine05", .30), ("spine04", .15), ("spine03", .25), ("spine02", .30)): rot(r, b, (1, 0, 0), av * w); rot(r, b, (0, 1, 0), co * w); rot(r, b, (0, 0, 1), to * w)
    la, tg, rr = c["tete"]
    for b, w in (("neck01", .25), ("neck02", .15), ("neck03", .20), ("head", .40)): rot(r, b, (0, 0, 1), la * w); rot(r, b, (1, 0, 0), tg * w); rot(r, b, (0, 1, 0), rr * w)
    for s, q, (px, py), (P, pole, paume, dm) in (("L", 1, c["pieds"][0], c["mains"][0]), ("R", -1, c["pieds"][1], c["mains"][1])):
        ik2(r, "upperleg01." + s, "lowerleg01." + s, "foot." + s, Vector((q * px, py - dy, SOL + .085 * k - dz)), Vector((q * .18, -1, .9)))
        fo = head(r, "foot." + s); to_ = Vector((q * .25, -1, -.32)).normalized()
        try: ph = head(r, "toe1-1." + s); rotw(r, "foot." + s, (ph - fo).normalized().rotation_difference(to_))
        except KeyError: pass
        w_ = lambda a: Vector((q * a[0], a[1], a[2])); ik2(r, "upperarm01." + s, "lowerarm01." + s, "wrist." + s, Vector((q * P[0], P[1] - dy, P[2] - dz)), w_(pole)); palm_to(r, s, w_(paume)); hand_dir(r, s, w_(dm), .8); fingers(r, s, REL, ABD, POUCE)
    VC, FC, li, uv = lire(bm, dg()); VV, FV, li2, uv2 = lire(vt, dg()); T_ = np.array([0, dy, dz]); VC += T_; VV += T_; top = float(VC[:, 2].max()); hp = np.array(head(r, "head")) + T_; cr = VC[VC[:, 2] > top - .16 * k]; c0 = np.array([cr[:, 0].mean(), (cr[:, 1].min() + cr[:, 1].max()) / 2, top - .115 * k]); D = VC - c0; R_ = np.linalg.norm(D, axis=1); U = D / np.maximum(R_, 1e-6)[:, None]; tr = R_ < .17 * max(k, .8); lace = math.radians(la * .9 + to); av_ = np.array([math.sin(lace), -math.cos(lace), 0.]); devant = U @ av_; lat = np.array([av_[1], -av_[0], 0.]); hz_ = np.array([0, 0, 1.])
    ligne = np.where(devant > 0, .34 + .30 * devant, .34 + .95 * devant); ch = np.clip((U[:, 2] - ligne) / .16, 0, 1) * tr; ch = ch * ch * (3 - 2 * ch); ep = {"pere": .006, "mere": .022, "enfant": .008}[nom]; VC = VC + U * (ep * ch)[:, None]; foul = np.array((.60, .33, .06)); haut = CHEVEUX if nom != "mere" else foul; CC = PEAU * (1.15 if nom == "enfant" else 1.) * (1 - ch[:, None]) + haut * ch[:, None]; extra = []
    if nom == "mere":
        for a_, b_, h_, r_ in ((-.055, .0, .115, (.062, .056, .050)), (-.02, .05, .140, (.045, .036, .040)), (-.02, -.045, .146, (.042, .036, .038))): v, f = boule(c0 + av_ * a_ + lat * b_ + hz_ * h_, np.array(r_), g=3); extra.append((v, f, np.tile(foul, (len(v), 1)) * (.8 + .35 * np.sin(v[:, :1] * 160) * np.sin(v[:, 2:] * 130))))
    if nom == "enfant":
        for b_ in (-.078, .078): v, f = boule(c0 + av_ * -.02 + lat * b_ + hz_ * .085, np.array((.050, .050, .048)), g=5); extra.append((v, f, np.tile(CHEVEUX, (len(v), 1))))
    zc = VV[:, 2]; bas = (np.hypot(VV[:, 1] + .02, VV[:, 2] - .10) > .19 * k) & (zc < .20 * k) | (zc < .085 * k); cv = np.where(bas[:, None], np.array(c["bas"]), np.array(c["haut"]))
    if nom == "mere":
        kn = [np.array(head(r, "lowerleg01." + s)) + T_ for s in "LR"]; an = [np.array(head(r, "foot." + s)) + T_ for s in "LR"]; g_, a_ = (kn[0] + kn[1]) / 2, (an[0] + an[1]) / 2; wk = abs(kn[0][0] - kn[1][0]) / 2 + .085; v, f, u, th = anneaux([(0, .02, .14), (0, -.10, .105), (0, g_[1] * .6, g_[2] * .85), g_ + (0, -.005, .0), (g_ + a_) / 2 + (0, -.02, 0), a_ + (0, -.01, -.01)], [.19, .20, wk + .03, wk, wk * 1.02, wk * 1.10], [.13, .115, .095, .088, .10, .115], dents=.03); extra.append((v, f, wax(u, th, np.array((.62, .20, .045)), np.array((.78, .66, .42)), np.array((.045, .075, .20))))); cv = wax(VV[:, 2] * .9 + .1, VV[:, 0] * 14, np.array((.62, .20, .045)), np.array((.78, .66, .42)), np.array((.045, .075, .20)))
    Vs, Fs, Cs, n = [VC, VV], [FC, FV + len(VC)], [CC, cv], len(VC) + len(VV)
    for v, f, co_ in extra: Vs.append(v); Fs.append(f + n); Cs.append(co_); n += len(v)
    np.savez_compressed(OUT + "/a02_g_%s.npz" % nom, v=np.concatenate(Vs).astype(np.float32), f=np.concatenate(Fs).astype(np.int32), c=np.concatenate(Cs).astype(np.float32)); print("INFO %s : taille debout %.2f m, tete a %.2f, genoux %s, %d sommets, %.1f s" % (nom, H, top, np.round(np.array(head(r, "lowerleg01.L")) + T_, 2), n, time.time() - t0), flush=True)


for n_ in (sys.argv[sys.argv.index("--") + 1].split(",") if "--" in sys.argv else GENS): faire(n_)
print("INFO GENS TERMINE")
