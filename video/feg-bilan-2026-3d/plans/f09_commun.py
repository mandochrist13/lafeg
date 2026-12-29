"""f09_commun.py : ce que partagent les plans du lot C (f09_guide, f10_cv, f11_salles, f18_charles). À importer après b3d.reset(). Mètres.
  pose_tel(T, c, x, y, rz, H)       téléphone debout dans sa cale, écran vers -y quand rz = 0 (rz = -pi/2 : écran vers -x)
  eteint(T), ampoule_en(A, p)       écran vraiment noir ; ampoule déplacée
  ardoise(mot, loc, rz, incl, l)    petite ardoise d'écolier à cadre de bois, mot à la craie (images de plans/f09_ardoises.py)
  blondir(m)                        matière de copeau frais, blond et veiné, à partir de mat_copeau()
  ruban_pose(x, y, cap, graine, …)  copeau de rabot : ruban fin, sa queue à plat, sa boucle debout en (x, y) ; ce sont eux, peu nombreux, que l'on voit dans f09, f10, f11
  sciure_eclats(centre, rayon, …)   sciure et éclats plats autour d'un point (rien dans les zones « libre »)
  copeaux_poses(zone, n, …)         (anciens petits copeaux roulés ; plus employés : ils ressemblaient à des roses)
  treteaux(loc, rz)                 un panneau sur deux tréteaux : l'ouvrage du menuisier, au loin
  note_point(d, cam, LAST)          écrit <d>/point.json (focale, distance de mise au point, ouverture) : la finition en tire le flou de l'écran (f09_ecran.flou_px)
  Vif(nom, V0, F, mat, forme)       maillage recalculé à chaque image par forme(f) ; appeler vivre() avant run()"""
import sys, os, json
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")]
from ch_outils import *
import ch_atelier as _A
modele = _A._ajoute; ARDOISES = "/tmp/claude-0/s/484716051818/scratchpad/feg26/ardoises/"; H0 = .88


def eteint(T, reflet=.12):
    """l'écran calculé est vraiment noir (sinon l'image de la matière se devine sous la capture posée à la finition)"""
    nt = T["reglages"]["force"].id_data; p = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"); k = p.inputs["Base Color"]
    for l in list(k.links): nt.links.remove(l)
    k.default_value = (.004, .004, .005, 1); p.inputs["Specular IOR Level"].default_value = reflet; return T


def ampoule_en(A, p):
    """déplace l'ampoule, son fil, sa douille et sa lumière (tricherie de cadre)"""
    d = Vector(p) - AMP
    for o in bpy.data.objects:
        if o.name.split(".")[0] in ("fil", "douille", "ampoule", "filament") or o == A["bulbe"]: o.location = o.location + d
    return d


def pose_tel(T, c, x, y, rz=0., H=H0, incl=9.):
    eteint(T)
    c.location = (x, y, H); c.rotation_euler = (0, 0, rz)
    T["vide"].matrix_world = Matrix.Translation((x, y, H)) @ Matrix.Rotation(rz, 4, "Z") @ Matrix.Translation((0, -.0062, .012)) @ Matrix.Rotation(math.radians(-incl), 4, "X") @ Matrix.Translation((0, 0, T["H"] / 2)); bpy.context.view_layer.update(); return T["vide"].matrix_world.copy()


def ardoise(mot, loc, rz=0., incl=14., l=.15, nom="ardoise", bois=None):
    """debout, face vers -y quand rz = 0, penchée en arrière de incl degrés ; l : largeur du cadre"""
    e = vide(nom, loc); e.rotation_euler = (math.radians(-incl), 0, rz); e.rotation_mode = "XYZ"; h = l * .72; w = .115 * l; ep = .055 * l; b = Bois(77); m = bois or bois_("cadre_ardoise", "okoume_veneer", .6, (.50, .29, .15), (.25, .60), .12, .9, .9, .7, .30, 1.6)
    for z, k in ((w / 2, 1), (h - w / 2, -1)): b.piece((l, ep, w), (0, 0, z), 0, .0012)
    for x in (-1, 1): b.piece((w, ep * .98, h - 2 * w + .0004), (x * (l - w) / 2, 0, h / 2), 2, .0010)
    o = b.objet(nom + "_cadre", m); o.parent = e; p = material("ardoise_" + mot, (.030, .033, .037), .60); uv = uvco(p); t = N_(p, "ShaderNodeSeparateColor", {0: image(p, ARDOISES + mot + ".png", uv, True, "EXTEND")}).outputs[0]
    n = noise(p, objco(p), 90, 5, .65); ray = noise(p, objco(p), 1., 3, .6, scl=(26, 26, 420)); c = mixc(p, remap(p, n, .30, .75), (.020, .023, .027), (.046, .050, .055)); c = mixc(p, math_(p, "MULTIPLY", remap(p, ray, .60, .74), .25), c, (.13, .14, .145)); c = mixc(p, math_(p, "MULTIPLY", t, .97, clamp_=True), c, (.80, .785, .745)); wire(p, c, "Base Color"); wire(p, math_(p, "MULTIPLY_ADD", t, .35, .52, clamp_=True), "Roughness"); wire(p, bump(p, math_(p, "ADD", math_(p, "MULTIPLY", n, .4), t), .00020, .5), "Normal")
    a, b0, z0, z1 = -(l / 2 - w * .92), l / 2 - w * .92, w * .92, h - w * .92; V = np.array([(a, -ep * .18, z0), (b0, -ep * .18, z0), (b0, -ep * .18, z1), (a, -ep * .18, z1)], float); r = (b0 - a) / (z1 - z0) / (2400 / 1680); U = np.array([(0, 0), (1, 0), (1, 1), (0, 1)], float); U = (U - .5) * ((1, 1 / r) if r > 1 else (r, 1)) + .5; q = npmesh(nom + "_pierre", V, np.array([[0, 1, 2, 3]]), p, None, U); q.parent = e; return e


def blondir(m):
    """copeau d'okoumé frais : blond, fines veines brunes, plages claires (la même matière que le long copeau de f11_salles)"""
    p = principled(m); c0 = p.inputs["Base Color"].links[0].from_socket; uv = uvco(m); veine = noise(m, etire(m, uv, (5, 420, 1)), 1., 4, .6); large = noise(m, etire(m, uv, (14, 60, 1)), 1., 3, .5)
    b = mixc(m, .55, c0, (.86, .60, .31)); b = mixc(m, math_(m, "MULTIPLY", remap(m, veine, .46, .68), .55), b, (.55, .30, .13)); b = mixc(m, math_(m, "MULTIPLY", remap(m, large, .50, .72), .30), b, (.95, .74, .44)); wire(m, b, "Base Color"); wire(m, bump(m, veine, .0004, .5), "Normal")
    t = next((n for n in m.node_tree.nodes if n.type == "BSDF_TRANSLUCENT"), None)
    if t: m.node_tree.links.new(b, t.inputs[0])
    return m


def sciure_eclats(centre, rayon=.30, libre=(), graine=5, H=H0, grains=2600, eclats=60, bornes=None, mat=None):
    """poussière de bois et éclats plats sur l'établi, autour d'un point. libre : [(x, y, r), …] ; bornes : (x0, x1, y0, y1)"""
    g = np.random.default_rng(graine); mc = mat or bpy.data.materials.get("copeau_pose") or blondir(mat_copeau("copeau_pose")); cx, cy = centre; ok = lambda x, y: all((x - a) ** 2 + (y - b) ** 2 > r ** 2 for a, b, r in libre) and (bornes is None or (bornes[0] < x < bornes[1] and bornes[2] < y < bornes[3])); E = []
    for i in range(5): k = 6; a = np.sort(g.uniform(0, TAU, k)); r = g.uniform(.5, 1, k); v = np.stack([r * np.cos(a) * g.uniform(.8, 2.4), r * np.sin(a) * .8, g.uniform(-.18, .18, k)], 1); E.append(mesh("eclat%d" % i, v.tolist(), [tuple(range(k))], mc))
    for nom, m, t0, t1, ray in (("eclats", eclats, .0008, .0024, rayon * 1.05), ("sciure", grains, .00018, .00055, rayon * .95)):
        d = ray * np.sqrt(g.uniform(0, 1, m * 3)); a = g.uniform(0, TAU, m * 3); x, y = cx + d * np.cos(a), cy + d * np.sin(a); k = np.array([ok(u, v) for u, v in zip(x, y)]); x, y = x[k][:m], y[k][:m]; q = len(x); scatter(nom, E, np.stack([x, y, np.full(q, H + .0006)], 1), np.stack([g.uniform(-.3, .3, q), g.uniform(-.3, .3, q), g.uniform(0, TAU, q)], 1), g.uniform(t0, t1, q))
    return mc


def ruban_pose(x, y, cap=0., graine=1, ech=1., H=H0, queue=.075, tours=1.35, r0=.021, r1=.0125, larg=.019, pas=.0065, vrille=.13, mat=None):
    """copeau de rabot posé sur l'établi : un long ruban souple, la queue à plat, puis une boucle ou une boucle et demie ; la boucle est debout en (x, y), son axe à l'équerre de cap (degrés, vus de dessus : direction de la queue vers la boucle).
    r0, r1 : rayon au début et à la fin de la boucle ; larg : largeur ; pas : décalage par tour (la même forme que les rubans de f04_charniere et f05_prise)"""
    g = np.random.default_rng(700 + graine); Lb = TAU * (r0 + r1) / 2 * tours; n, k = 320, 11; s = np.linspace(0, queue + Lb, n); u = np.clip((s - queue * .45) / (queue * .55), 0, 1); u = u * u * (3 - 2 * u); w = np.clip((s - queue) / Lb, 0, 1); f1, f2 = g.uniform(0, 6, 2); cb = u / (r0 + (r1 - r0) * w) + (1 - u) * (1.8 * np.sin(s * 38 + f1) + 1.2 * np.sin(s * 91 + f2))
    ds = s[1] - s[0]; th = np.r_[0, np.cumsum((cb[1:] + cb[:-1]) / 2 * ds)]; am = (th[1:] + th[:-1]) / 2; X = np.r_[0, np.cumsum(np.cos(am) * ds)]; Z = np.r_[0, np.cumsum(np.sin(am) * ds)]; Y = pas * np.clip(th, 0, None) / TAU * (1 + .25 * np.sin(th * .8 + g.uniform(0, 6))) + .003 * np.sin(s * 14 + g.uniform(0, 6))
    N = np.stack([-np.sin(th), 0 * th, np.cos(th)], 1); a = vrille * np.sin(s * 11 + g.uniform(0, 6)) * np.clip(s / .03, 0, 1); W = np.cos(a)[:, None] * np.array([[0, 1., 0]]) + np.sin(a)[:, None] * N; t = np.linspace(-1, 1, k); bo = lambda q: 1 + .030 * np.sin(s * 210 + q) + .035 * np.sin(s * 77 + 2 * q); lg = np.where(t[None] < 0, bo(g.uniform(0, 6))[:, None], bo(g.uniform(0, 6))[:, None]) * larg / 2
    de = .010 * np.interp(t, np.linspace(-1, 1, 7), g.random(7)); fi = .012 * np.interp(t, np.linspace(-1, 1, 7), g.random(7)); S = de[None] + (s / s[-1])[:, None] * (s[-1] - de - fi)[None]; I = lambda A: np.stack([np.interp(S[:, j], s, A[:, c]) for j in range(k) for c in range(3)], 1).reshape(n, k, 3)      # bouts déchirés de biais
    P = I(np.stack([X, Y, Z], 1)) + I(W) * (t[None] * lg)[..., None] + I(N) * (.0009 * t[None] ** 2 + .0004 * np.sin(S * 60 + 3 * t[None]))[..., None]; P[..., 2] -= P[..., 2].min(); uv = np.stack([S + graine * .37, t[None] * lg + g.uniform(0, 3)], -1); c = np.array([X[-60:].mean(), Y[-60:].mean()])
    o = npmesh("ruban%d" % graine, P.reshape(-1, 3), grille(n, k, False), mat or bpy.data.materials.get("copeau_pose") or blondir(mat_copeau("copeau_pose")), None, uv.reshape(-1, 2))
    for q, v in (("bord", 0.), ("bout", 0.), ("al", g.random())): attribut(o, q, np.full(n * k, v))
    for pl in o.data.polygons: pl.use_smooth = True
    q = math.radians(cap); o.rotation_euler = (0, 0, q); o.scale = (ech,) * 3; o.location = (x - ech * (c[0] * math.cos(q) - c[1] * math.sin(q)), y - ech * (c[0] * math.sin(q) + c[1] * math.cos(q)), H + .0002); return o


def copeaux_poses(centre, n=34, rayon=.30, libre=(), graine=5, H=H0, grains=2600, mat=None, mini=.35, bornes=None):
    """copeaux enroulés, éclats et sciure sur l'établi. libre : [(x, y, r), …] zones à laisser vides ; bornes : (x0, x1, y0, y1)"""
    g = np.random.default_rng(graine); mc = mat or bpy.data.materials.get("copeau_pose") or blondir(mat_copeau("copeau_pose")); cx, cy = centre; ok = lambda x, y, m=0.: all((x - a) ** 2 + (y - b) ** 2 > (r + m) ** 2 for a, b, r in libre) and (bornes is None or (bornes[0] < x < bornes[1] and bornes[2] < y < bornes[3]))
    V = [copeau("cp%d" % i, 40 + i, mc, .17, .021, .0058, .0145, .008) for i in range(7)]; P = []
    while len(P) < n:
        d, a = rayon * math.sqrt(g.uniform(.02, 1)), g.uniform(0, TAU); x, y = cx + d * math.cos(a), cy + d * math.sin(a)
        if ok(x, y, .016): P.append((x, y, H + .0085))
    s = g.uniform(mini, 1.0, n); P = np.array(P); P[:, 2] = H + .0118 * s; scatter("copeaux_poses", V, P, np.stack([g.uniform(-.25, .25, n), g.uniform(-.2, .2, n), g.uniform(0, TAU, n)], 1), s)
    E = []                                                             # éclats plats et sciure
    for i in range(5):
        k = 6; a = np.sort(g.uniform(0, TAU, k)); r = g.uniform(.5, 1, k); v = np.stack([r * np.cos(a) * g.uniform(.8, 2.4), r * np.sin(a) * .8, g.uniform(-.18, .18, k)], 1); E.append(mesh("eclat%d" % i, v.tolist(), [tuple(range(k))], mc))
    for nom, m, t0, t1, ray in (("eclats", int(grains * .06), .0010, .0028, rayon * 1.05), ("sciure", grains, .00022, .00062, rayon * .95)):
        d = ray * np.sqrt(g.uniform(0, 1, m * 2)); a = g.uniform(0, TAU, m * 2); x, y = cx + d * np.cos(a), cy + d * np.sin(a); k = np.array([ok(u, v) for u, v in zip(x, y)]); x, y = x[k][:m], y[k][:m]; q = len(x); scatter(nom, E, np.stack([x, y, np.full(q, H + .0006)], 1), np.stack([g.uniform(-.3, .3, q), g.uniform(-.3, .3, q), g.uniform(0, TAU, q)], 1), g.uniform(t0, t1, q))
    return mc


def copeau_pose(x, y, rz=0., ech=1., graine=1, H=H0, rx=0., ry=0., mat=None, **k):
    """un beau copeau posé à la main"""
    o = copeau("beau%d" % graine, graine, mat or bpy.data.materials.get("copeau_pose") or blondir(mat_copeau("copeau_pose")), **k); o.scale = (ech,) * 3; o.rotation_euler = (rx, ry, rz); V = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get("co", V); M = np.array(Euler_(rx, ry, rz)); o.location = (x, y, H - (V.reshape(-1, 3) @ M.T)[:, 2].min() * ech + .0002); return o


def Euler_(rx, ry, rz):
    from mathutils import Euler
    return Euler((rx, ry, rz)).to_matrix()


def chute(x, y, z=H0, rz=0., l=.17, p=.055, h=.028, graine=91, mat=None):
    """chute de bois brut"""
    b = Bois(graine); b.piece((l, p, h), (0, 0, h / 2), 0, .0012); o = b.objet("chute%d" % graine, mat or bpy.data.materials["okoume_brut"]); o.location = (x, y, z); o.rotation_euler = (0, 0, rz); return o


def treteaux(loc=(1.5, .3), rz=0., L=2.0, l=.62, mat=None, vieux=None, H=.86):
    """un panneau brut posé sur deux tréteaux (long de L selon y)"""
    e = vide("treteaux", (loc[0], loc[1], 0)); e.rotation_euler = (0, 0, rz); b = Bois(83)
    for y in (-L * .33, L * .33):
        b.piece((l * 1.05, .075, .060), (0, y, H - .050), 0, .003)
        for sx in (-1, 1):
            for sy in (-1, 1): a = math.radians(11) * sy; c = math.radians(7) * sx; M = np.array([[math.cos(c), 0, math.sin(c)], [0, 1, 0], [-math.sin(c), 0, math.cos(c)]]) @ np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]]); b.piece((.055, .035, H - .07), (sx * l * .42, y + sy * .085, (H - .08) / 2), 2, .002, 2, M)
    o = b.objet("pieds", vieux or bpy.data.materials["vieux_bois"]); o.parent = e; b = Bois(84)
    for i in range(3): b.piece((l / 3 - .002, L, .034), (-l / 3 + i * l / 3, 0, H), 1, .002)
    o = b.objet("ouvrage", mat or bpy.data.materials["okoume_brut"]); o.parent = e; return e


def note_point(d, cam, derniere):
    s = bpy.context.scene; J = {}
    for f in range(1, derniere + 1): s.frame_set(f); J[str(f)] = [cam.data.lens, cam.data.dof.focus_distance, cam.data.dof.aperture_fstop]
    os.makedirs(d, exist_ok=True); json.dump(J, open(os.path.join(d, "point.json"), "w"))


class Vif:
    tous = []
    def __init__(s, nom, V0, F, mat, forme, uv=None, att=None):
        s.o = npmesh(nom, V0, F, mat, None, uv); s.forme, s.f = forme, None; Vif.tous.append(s)
        for k, v in (att or {}).items(): attribut(s.o, k, np.full(len(V0), v) if np.ndim(v) == 0 else v)
    def maj(s, f):
        if s.f != f: s.f = f; s.o.data.vertices.foreach_set("co", np.asarray(s.forme(f), np.float32).ravel()); s.o.data.update()


def _suivre(sc, dg=None):
    for v in Vif.tous: v.maj(sc.frame_current)


def vivre(): bpy.app.handlers.frame_change_post.append(_suivre)
