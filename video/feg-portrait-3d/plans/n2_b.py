"""Plan n2 : « Remonter le temps ». Sur le bureau de p3, une montre de gousset ancienne, debout contre un livre et un carnet. La trotteuse bat, s'arrête, puis tout repart à l'envers :
aiguilles, jours et nuits, et les quatre tambours de l'année qui reculent de 2026 à 1959. 24 i/s, 113 images ; instants et lois dans n2_commun.py.
Repère : bureau à z = 0 (mètres), x vers la droite, y vers le fond ; la montre est à l'origine, son cadran regarde la caméra (-y), couché de 20° en arrière. Les pièces de la montre sont en millimètres dans son propre repère."""
import sys, os; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H_, "..", "tools")); sys.path.insert(0, H_)
from b3d import *
import numpy as np
S = reset()
from n2_base import *
import n2_commun as K
from n2_commun import RC, FY, RI, RO, PAS, RT, FENTE, sec
LAST = K.DERNIERE; D2 = os.path.join(LIB, "n2"); E_ = lambda k, d: float(os.environ.get(k, d)); VUE = os.environ.get("VUE", "")
if not all(os.path.exists(os.path.join(D2, k)) for k in ("cadran_b.png", "tambour.png", "verre.png", "flinque.png", "usure.png")):
    import subprocess; subprocess.run([os.path.join(ROOT, "venv", "bin", "python"), os.path.join(H_, "n2_textures.py")], check=True)
rg = np.random.default_rng(12); TAU = 2*math.pi

# ================================================================ outils de tour (mm)
def arrondi(P, seg=6):
    """profil (r, z[, rayon d'arrondi]) → points et normales exactes ; la matière est à droite du sens de parcours"""
    P = [(p[0], p[1], p[2] if len(p) > 2 else 0.0) for p in P]; pts, nor = [], []
    seg_n = lambda a, b: (lambda dx, dz: np.array([dz, -dx])/max(1e-9, math.hypot(dx, dz)))(b[0]-a[0], b[1]-a[1])
    for i, p in enumerate(P):
        c = np.array(p[:2]); na = seg_n(P[i-1], p) if i else None; nb = seg_n(p, P[i+1]) if i < len(P)-1 else None
        if na is None: pts.append(c); nor.append(nb); continue
        if nb is None: pts.append(c); nor.append(na); continue
        rho = p[2]; cr = na[0]*nb[1]-na[1]*nb[0]; an = math.atan2(cr, float(na @ nb))
        if rho <= 0 or abs(an) < 1e-3: pts += [c, c]; nor += [na, nb]; continue
        t = min(rho*math.tan(abs(an)/2), .48*math.hypot(*(c-np.array(P[i-1][:2]))), .48*math.hypot(*(np.array(P[i+1][:2])-c))); rho = t/math.tan(abs(an)/2); s = 1 if an > 0 else -1
        ta = np.array([-na[1], na[0]]); a0 = c-ta*t; ce = a0-na*rho*s                 # centre de l'arc
        for k in range(seg+1): q = an*k/seg; n = np.array([na[0]*math.cos(q)-na[1]*math.sin(q), na[0]*math.sin(q)+na[1]*math.cos(q)]); pts.append(ce+n*rho*s); nor.append(n)
    return np.array(pts), np.array(nor)
def grille(m, n, ferme=True):
    j = np.arange(n if ferme else n-1); i = np.arange(m-1)[:, None]*n; k = (j+1) % n; return np.stack([i+j, i+k, i+n+k, i+n+j], -1).reshape(-1, 4)
def uv_plan(o, L=48.0, d=(0, 0)):
    """UV par projection de face, en tuiles de L mm (coordonnées du maillage)"""
    V = np.empty(len(o.data.vertices)*3, np.float32); o.data.vertices.foreach_get("co", V); V = V.reshape(-1, 3)[:, :2]*1e3/L+np.array(d, np.float32); vi = np.empty(len(o.data.loops), np.int32); o.data.loops.foreach_get("vertex_index", vi); o.data.uv_layers.new(name="UVMap").data.foreach_set("uv", V[vi].astype(np.float32).ravel()); return o
def attribut(o, nom, v): o.data.attributes.new(nom, "FLOAT", "POINT").data.foreach_set("value", np.asarray(v, np.float32))
def tour(nom, P, mat, n=192, centre=(0, 0), M=None, parent=None, creux=None, seg=6, cannelures=None):
    """solide de révolution autour de z. cannelures : (nombre, profondeur, r mini) : le rayon ondule au-delà de r mini"""
    p, q = arrondi(P, seg); n = n if cannelures is None else cannelures[0]*8; a = np.arange(n)*TAU/n; c, s = np.cos(a), np.sin(a); r = np.repeat(p[:, :1], n, 1); m = len(p)
    N = np.stack([q[:, :1]*c, q[:, :1]*s, np.repeat(q[:, 1:], n, 1)], -1)
    if cannelures: k, pr, r0 = cannelures; w = np.abs(np.sin(a*k/2))**.7; g = np.clip((r-r0)/.35, 0, 1); r = r-pr*g*(1-w)
    V = np.stack([r*c, r*s, np.repeat(p[:, 1:], n, 1)], -1)
    if cannelures:
        dt = np.roll(V, -1, 1)-np.roll(V, 1, 1); dp = np.gradient(V, axis=0); X = np.cross(dt, dp); X /= np.linalg.norm(X, axis=-1, keepdims=True)+1e-12; N = X*g[..., None]+N*(1-g[..., None])
    V, N = V.reshape(-1, 3), N.reshape(-1, 3); V = V+np.array([centre[0], centre[1], 0]); arc = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]/48; J, I = np.arange(n)[None], np.arange(m-1)[:, None]; k_ = max(1, round(TAU*float(p[:, 0].max())/48)); d0 = rg.random(2)
    UV = np.stack([np.stack([J+0*I, J+1+0*I, J+1+0*I, J+0*I], -1)/n*k_+d0[0], arc[np.stack([I+0*J, I+0*J, I+1+0*J, I+1+0*J], -1)]+d0[1]], -1).reshape(-1, 2)
    if M is not None: M = np.array(M); V, N = V @ M[:3, :3].T+M[:3, 3], N @ M[:3, :3].T
    o = npmesh(nom, V*1e-3, grille(m, n), mat, N); o.parent = parent; o.data.uv_layers.new(name="UVMap").data.foreach_set("uv", UV.astype(np.float32).ravel())
    if creux is not None: attribut(o, "creux", np.repeat(np.interp(np.arange(m), np.linspace(0, m-1, len(creux)), creux) if len(creux) != m else creux, n))
    return o
def plaque(nom, ext, trou, z, mat, parent, n=256, m=24, z2=None, L=52.0, chanfrein=0.0):
    """anneau plat entre deux contours paramétrés par l'angle (fonctions → (x, y)) ; UV = position / L ; z2 : paroi du trou jusqu'à cette hauteur"""
    a = np.arange(n)*TAU/n; A, B = np.array([ext(t) for t in a]), np.array([trou(t) for t in a]); V, N = [], []
    for k in range(m+1): t = 1-(k/m); V.append(np.c_[B+(A-B)*t, np.full(n, z)]); N.append(np.tile([0, 0, 1.], (n, 1)))
    if z2 is not None:
        T = np.roll(B, -1, 0)-np.roll(B, 1, 0); T /= np.linalg.norm(T, axis=1, keepdims=True); In = np.c_[-T[:, 1], T[:, 0], np.zeros(n)]                      # vers l'intérieur du trou
        for k in range(1, 5): q = k/4*math.pi/2; V.append(np.c_[B, np.full(n, z)]+In*chanfrein*math.sin(q)+np.array([0, 0, -chanfrein*(1-math.cos(q))])); N.append(In*math.sin(q)+np.array([0, 0, math.cos(q)]))
        V.append(np.c_[B+In[:, :2]*chanfrein, np.full(n, z2)]); N.append(In)
    V, N = np.concatenate(V), np.concatenate(N); o = npmesh(nom, V*1e-3, grille(len(V)//n, n), mat, N); vi = np.empty(len(o.data.loops), np.int32); o.data.loops.foreach_get("vertex_index", vi)
    o.data.uv_layers.new(name="UVMap").data.foreach_set("uv", (V[:, :2]/L+.5)[vi].astype(np.float32).ravel()); o.parent = parent; return o

# ================================================================ matières
def attr(m, nom): return N_(m, "ShaderNodeAttribute", attribute_name=nom).outputs["Fac"]
def tex(nom): return os.path.join(D2, nom)
def usure(m, uv=None, ech=None, dec=(0, 0, 0)):
    """patine, rayures, grain (0 à 1) : une lecture d'image"""
    uv = uv or N_(m, "ShaderNodeTexCoord").outputs["UV"]
    if ech: uv = N_(m, "ShaderNodeMapping", {"Vector": uv, "Scale": ech, "Location": dec}).outputs[0]
    return N_(m, "ShaderNodeSeparateColor", {0: image(m, tex("usure.png"), uv)}).outputs
def or_use(nom, clair=(.91, .675, .315), sombre=(.52, .31, .115), r=(.07, .20), ray=1.0):
    """or jaune patiné : brillance inégale, rayures d'usage, creux ternis (attribut « creux »)"""
    m = material(nom, clair, .2, 1.0); t = usure(m); cr = attr(m, "creux"); tern = math_(m, "ADD", cr, math_(m, "MULTIPLY_ADD", remap(m, t[0], .58, .90), .50, math_(m, "MULTIPLY", t[1], .30)), clamp_=True)
    wire(m, mixc(m, tern, clair, sombre), "Base Color"); wire(m, math_(m, "ADD", remap(m, t[0], .22, .78, *r), math_(m, "MULTIPLY_ADD", t[2], .08, math_(m, "MULTIPLY_ADD", cr, .25, math_(m, "MULTIPLY", t[1], .20))), clamp_=True), "Roughness")
    wire(m, bump(m, math_(m, "MULTIPLY_ADD", t[0], 11.0, math_(m, "MULTIPLY_ADD", t[2], .30, math_(m, "MULTIPLY", t[1], -1.0*ray))), 2.6e-6, 1.0), "Normal"); return m
OR = or_use("or"); ORP = or_use("or_perles", (.95, .69, .33), (.40, .215, .075), (.10, .22), .6)
def acier_bleui():
    m = material("bleui", (.010, .022, .12), .17, 1.0, Coat_Weight=.35, Coat_Roughness=.06); co = objco(m); q = noise(m, co, 160, 4); wire(m, mixc(m, remap(m, q, .3, .75), (.007, .019, .115), (.024, .020, .125)), "Base Color"); wire(m, remap(m, noise(m, co, 900, 3), .3, .7, .12, .24), "Roughness"); return m
BLEU = acier_bleui()
ACIER = material("acier", (.62, .61, .58), .16, 1.0); wire(ACIER, remap(ACIER, noise(ACIER, objco(ACIER), 700, 3), .3, .7, .10, .26), "Roughness")
def email():
    """émail blanc cassé, cuit au four : surface presque lisse, fêlures, encre légèrement en relief, salissures aux bords"""
    m = material("email", (.76, .70, .59), .42, Coat_Weight=1.0, Coat_IOR=1.52); uv = N_(m, "ShaderNodeTexCoord").outputs["UV"]; t = N_(m, "ShaderNodeSeparateColor", {0: image(m, tex("cadran_b.png"), uv)}).outputs; enc, fel, sal = t[0], t[1], t[2]; q = usure(m, uv)
    base = mixc(m, remap(m, q[0], .25, .80), (.770, .720, .620), (.715, .655, .545)); base = mixc(m, math_(m, "MULTIPLY", sal, .66), base, (.30, .20, .105)); base = mixc(m, math_(m, "MULTIPLY", fel, .74), base, (.20, .135, .075)); base = mixc(m, math_(m, "MULTIPLY", enc, .97), base, (.012, .010, .011)); wire(m, base, "Base Color")
    n = bump(m, math_(m, "ADD", math_(m, "MULTIPLY_ADD", enc, .6, math_(m, "MULTIPLY", fel, -1.0)), math_(m, "MULTIPLY_ADD", q[0], 2.2, math_(m, "MULTIPLY", q[1], -.35))), 6.5e-6, 1.0); wire(m, n, "Coat Normal"); wire(m, n, "Normal")
    wire(m, math_(m, "ADD", remap(m, q[2], .2, .8, .03, .09), math_(m, "MULTIPLY_ADD", enc, .12, math_(m, "MULTIPLY_ADD", sal, .25, math_(m, "MULTIPLY", q[1], .3))), clamp_=True), "Coat Roughness"); return m
EMAIL = email()
def flinque():
    """émail bleu translucide sur argent guilloché"""
    m = material("flinque", (.02, .06, .30), .26, 1.0, Coat_Weight=1.0, Coat_Roughness=.035, Coat_IOR=1.55); uv = N_(m, "ShaderNodeTexCoord").outputs["UV"]; h = image(m, tex("flinque.png"), uv); wire(m, mixc(m, h, (.0030, .0095, .050), (.012, .040, .165)), "Base Color"); wire(m, bump(m, h, .000055, 1.0), "Normal"); wire(m, bump(m, usure(m, uv, (.6, .6, 1), (.31, .12, 0))[0], .000009, 1.0), "Coat Normal"); return m
FLINQUE = flinque()
def tambour_mat():
    """laque noire gravée, chiffres remplis d'ivoire, chants de laiton que l'usure découvre"""
    m = material("tambour", (.012, .012, .014), .28, Coat_Weight=.5, Coat_Roughness=.12); uv = N_(m, "ShaderNodeTexCoord").outputs["UV"]; t = N_(m, "ShaderNodeSeparateColor", {0: image(m, tex("tambour.png"), uv)}).outputs; pe, cx, us = t[0], t[1], t[2]; q = usure(m, uv, (3.2/22, 40.84/22, 1))
    laque = mixc(m, math_(m, "MULTIPLY", us, .8), (.0105, .0105, .013), (.34, .22, .10)); ivoire = mixc(m, remap(m, q[0], .30, .80), (.80, .70, .50), (.64, .52, .335)); wire(m, mixc(m, pe, laque, ivoire), "Base Color")
    wire(m, math_(m, "ADD", remap(m, q[2], .2, .8, .18, .36), math_(m, "MULTIPLY", pe, .22), clamp_=True), "Roughness"); wire(m, math_(m, "MULTIPLY", math_(m, "SUBTRACT", 1.0, pe), .55), "Coat Weight"); wire(m, bump(m, math_(m, "MULTIPLY", cx, -1.0), .00007, .9), "Normal"); return m
TAMB = tambour_mat()
def verre_mince(nom, voile=1.0, refl=1.6):
    """verre bombé : transparent + reflet de Fresnel, voile de doigts, poussière et micro-rayures qui prennent la lumière. Aucun rayon dévié, donc aucun bruit."""
    m = bpy.data.materials.new(nom); m.use_nodes = True; t = m.node_tree; out = next(n for n in t.nodes if n.type == "OUTPUT_MATERIAL"); t.nodes.remove(principled(m)); geo = N_(m, "ShaderNodeNewGeometry").outputs; sp = N_(m, "ShaderNodeSeparateColor", {0: image(m, tex("verre.png"), N_(m, "ShaderNodeTexCoord").outputs["UV"])}).outputs
    cs = math_(m, "ABSOLUTE", N_(m, "ShaderNodeVectorMath", {0: geo["Incoming"], 1: geo["Normal"]}, operation="DOT_PRODUCT").outputs["Value"]); fr = math_(m, "MULTIPLY", math_(m, "MULTIPLY_ADD", math_(m, "POWER", math_(m, "SUBTRACT", 1.0, cs), 5.0), .96, .04), refl, clamp_=True)
    gl = N_(m, "ShaderNodeBsdfAnisotropic", {"Color": (1, 1, 1, 1), "Roughness": math_(m, "MULTIPLY_ADD", sp[0], .075, .004)}).outputs[0]; mx = N_(m, "ShaderNodeMixShader", {0: fr, 1: N_(m, "ShaderNodeBsdfTransparent").outputs[0], 2: gl}).outputs[0]
    k = math_(m, "ADD", math_(m, "MULTIPLY", sp[0], .028*voile), math_(m, "ADD", math_(m, "MULTIPLY", sp[1], .55*voile), math_(m, "MULTIPLY", sp[2], .10*voile)), clamp_=True); df = N_(m, "ShaderNodeBsdfDiffuse", {"Color": (.8, .79, .76, 1)}).outputs[0]; t.links.new(N_(m, "ShaderNodeMixShader", {0: k, 1: mx, 2: df}).outputs[0], out.inputs["Surface"]); return m
VERRE = verre_mince("verre_montre")
NOIR = material("noir", (.004, .004, .004), .8)

# ================================================================ la montre
MONTRE = link(bpy.data.objects.new("montre", None)); MONTRE.rotation_mode = "XYZ"; INCL, ROUL = math.radians(70), math.radians(-3.0)
def montre():
    P = MONTRE; g = {}
    # boîtier : carrure cannelée, lunette bombée, réhaut poli, fond
    g["carrure"] = tour("carrure", [(28, -7.3), (30.6, -6.6, .8), (31.25, -5.4, .35), (31.25, -5.0, .1), (31.75, -4.7, .25), (31.75, -1.3, .25), (31.2, -1.0, .1), (31.2, -.55, .12), (30.7, -.35, .1), (30.7, -.05)], OR, parent=P, cannelures=(168, .34, 31.3), creux=[.1, .1, .2, .5, .3, .1, .1, .3, .6, 1, 1])
    g["fond"] = tour("fond", [(.01, -9.4), (12, -9.2, 6), (24, -8.3, 6), (28.5, -7.2)], OR, n=128, parent=P)
    g["lunette"] = tour("lunette", [(30.55, -.35), (30.95, -.1, .12), (31.0, .55, .5), (30.2, 2.6, 1.6), (28.6, 3.9, 1.2), (27.2, 4.05, .35), (26.85, 3.65, .12), (26.75, 3.2, .05), (26.45, 3.15, .12), (25.75, .25, .1), (25.45, -.3)], OR, n=320, parent=P, creux=[1, .8, .1, 0, 0, 0, 0, .2, .8, .3, .05, .1, .9], seg=8)
    # cadran percé, fenêtre et sa bague perlée
    F = lambda r: (lambda t: (r*math.cos(t), FY+r*math.sin(t)))
    def bord(t):                                                       # rayon issu de la fenêtre jusqu'au bord du cadran
        c, s = math.cos(t), math.sin(t); b = FY*s; q = -b+math.sqrt(b*b-(FY*FY-25.9**2)); return q*c, FY+q*s
    g["cadran"] = plaque("cadran", bord, F(7.35), 0.0, EMAIL, P, n=320, m=40, z2=-.75, chanfrein=.12)
    g["bague"] = tour("bague", [(RO, -.06), (RO, .24, .09), (RO-.22, .30, .06), (RO-.24, .14, .04), (RI+.42, .14, .04), (RI+.40, .52, .07), (RI+.17, .60, .08), (RI, .30, .1), (RI-.02, -.62)], ORP, n=256, centre=(0, FY), parent=P, creux=[.6, .1, 0, .3, 1, 1, .3, 0, 0, 0, .3, .8], seg=5)
    nb = 84; u, v = 14, 8; th, ph = np.arange(u)*TAU/u, (np.arange(v+1)/v)*math.pi*.62; sx = np.stack([np.outer(np.sin(ph), np.cos(th)), np.outer(np.sin(ph), np.sin(th)), np.repeat(np.cos(ph)[:, None], u, 1)], -1).reshape(-1, 3); V, N, F_ = [], [], []; rm = (RO-.24+RI+.42)/2
    for i in range(nb): a = TAU*(i+rg.normal(0, .025))/nb; e = .292*rg.normal(1, .022); V.append(sx*np.array([e, e, e*.94])+[rm*math.cos(a), FY+rm*math.sin(a), .20+rg.normal(0, .008)]); N.append(sx); F_.append(grille(v+1, u)[:, ::-1]+i*len(sx))
    g["perles"] = npmesh("perles", np.concatenate(V)*1e-3, np.concatenate(F_), ORP, np.concatenate(N)); g["perles"].parent = P; uv_plan(g["perles"]); attribut(g["perles"], "creux", np.tile(np.clip((np.repeat(ph, u)-.9)/.7, 0, 1), nb))
    ax, ay, ar = FENTE
    def fente(t):                                                      # rectangle à coins ronds, paramétré par l'angle
        c, s = math.cos(t), math.sin(t); lo, hi = 0.0, 9.0
        for _ in range(26):
            r = (lo+hi)/2; x, y = abs(r*c)-(ax-ar), abs(r*s)-(ay-ar); d = math.hypot(max(x, 0), max(y, 0))+min(max(x, y), 0)-ar
            if d < 0: lo = r
            else: hi = r
        return lo*c, lo*s
    # angles resserrés vers les coins de la fente
    pl = plaque("platine", lambda t: ((RI+.1)*math.cos(t), (RI+.1)*math.sin(t)), fente, 0.0, FLINQUE, P, n=360, m=8, L=15.0); pl.location = (0, FY*1e-3, -.55e-3); g["platine"] = pl
    n = 360; a = np.arange(n)*TAU/n; B = np.array([fente(t) for t in a]); T = np.roll(B, -1, 0)-np.roll(B, 1, 0); T /= np.linalg.norm(T, axis=1, keepdims=True); In = np.c_[-T[:, 1], T[:, 0]]; V, N = [], []       # listel doré de la fente
    for (d, z, nx, nz) in [(-.16, -.02, -.5, .86), (-.13, .035, -.3, .95), (-.06, .055, 0, 1), (.0, .035, .5, .86), (.10, -.10, .75, .66), (.16, -.22, .9, .43), (.17, -.55, 1, 0)]: V.append(np.c_[B+In*d, np.full(n, z)]); N.append(np.c_[In*nx, np.full(n, nz)])
    l = npmesh("listel", np.concatenate(V)*1e-3, grille(len(V), n), ORP, np.concatenate(N)); l.parent = P; l.location = pl.location; uv_plan(l, 48, (.3, .6)); g["listel"] = l
    # deux vis bleuies qui tiennent la platine
    for k, (vy, va) in enumerate(((4.62, 23), (-4.62, -41))):
        g["vis_%d" % k] = v = tour("vis_%d" % k, [(.78, -.02), (.78, .10, .05), (.60, .17, .08), (.01, .185)], BLEU, n=48, parent=P); v.location = (0, FY*1e-3+vy*1e-3, -.55e-3); f_ = box("fente_%d" % k, (1.40e-3, .15e-3, .05e-3), (0, FY*1e-3+vy*1e-3, (-.55+.166)*1e-3), NOIR); f_.parent = P; f_.rotation_euler[2] = math.radians(va)
        tour("logement_%d" % k, [(1.02, -.03), (1.02, .035, .03), (.86, .035, .02), (.84, -.04)], ORP, n=48, parent=P).location = v.location
    # quatre tambours
    g["tambours"] = []; m = 200; xs = [(-1.545, RT-.10), (-1.52, RT-.03), (-1.46, RT), (0, RT), (1.46, RT), (1.52, RT-.03), (1.545, RT-.10), (1.545, RT-1.2)]; xs = [(-1.545, RT-1.2)]+xs; ph = np.arange(m+1)*TAU/m
    for i in range(4):
        V = np.concatenate([np.stack([np.full(m+1, x), r*np.sin(ph), r*np.cos(ph)], -1) for x, r in xs]); q = [(-1, 0), (-.9, .45), (-.45, .9), (0, 1), (0, 1), (0, 1), (.45, .9), (.9, .45), (1, 0)]; N = np.concatenate([np.stack([np.full(m+1, a), b*np.sin(ph), b*np.cos(ph)], -1) for a, b in q])
        o = npmesh("tambour_%d" % i, V*1e-3, grille(len(xs), m+1, False)[:, ::-1], TAMB, N); vi = np.empty(len(o.data.loops), np.int32); o.data.loops.foreach_get("vertex_index", vi); U = np.concatenate([np.stack([np.full(m+1, min(.999, max(.001, x/PAS+.5))), ph/TAU+.05], -1) for x, r in xs]); o.data.uv_layers.new(name="UVMap").data.foreach_set("uv", U[vi].astype(np.float32).ravel())
        o.parent = P; o.location = ((i-1.5)*PAS*1e-3, FY*1e-3, (-1.02-RT)*1e-3); g["tambours"].append(o)
    o = box("axe", (13.6e-3, 9e-3, 9e-3), (0, FY*1e-3, (-1.02-RT)*1e-3), NOIR); o.parent = P; o = box("nuit", (16e-3, 17e-3, .3e-3), (0, FY*1e-3, -8.9e-3), NOIR); o.parent = P
    # verre bombé
    R0, h = 26.6, 3.3; R = (R0*R0+h*h)/(2*h); rr = np.linspace(0, R0, 24)[1:]; n = 160; a = np.arange(n)*TAU/n; V = np.concatenate([[[0, 0, 3.2+h]], np.stack([np.outer(rr, np.cos(a)).ravel(), np.outer(rr, np.sin(a)).ravel(), np.repeat(3.2+h-(R-np.sqrt(R*R-rr*rr)), n)], -1)]); N = V-[0, 0, 3.2+h-R]; N /= np.linalg.norm(N, axis=1, keepdims=True)
    fa = [(0, 1+j, 1+(j+1) % n) for j in range(n)]+[tuple(q) for q in grille(len(rr), n)[:, ::-1]+1]; o = mesh("verre", V*1e-3, fa, VERRE, True); o.data.normals_split_custom_set_from_vertices([tuple(x) for x in N]); vi = np.empty(len(o.data.loops), np.int32); o.data.loops.foreach_get("vertex_index", vi); o.data.uv_layers.new(name="UVMap").data.foreach_set("uv", (V[:, :2]/54+.5)[vi].astype(np.float32).ravel()); o.parent = P; g["verre"] = o; o.visible_shadow = False
    # aiguilles : profil demi-largeur w(y), lune évidée (style Breguet)
    def aiguille(nom, w, y0, y1, lune, z, ep=.07, biseau=.13, mat=BLEU, n=260):
        """lune : (y du centre, rayon, rayon du trou, décalage du trou)"""
        yc, R1, R2, dy = lune; Y = np.unique(np.concatenate([np.linspace(y0, y1, n), yc+R1*np.sin(np.linspace(-1.57, 1.57, 60))])); W = np.array([w(y) for y in Y]); C = np.sqrt(np.clip(R1**2-(Y-yc)**2, 0, None)); k = .22; h = np.clip(.5+.5*(W-C)/k, 0, 1); W = C*(1-h)+W*h+k*h*(1-h); W = np.maximum(W, .02)
        c = bpy.data.curves.new(nom, "CURVE"); c.dimensions = "2D"; c.fill_mode = "BOTH"; c.extrude, c.bevel_depth, c.bevel_resolution, c.offset = ep*1e-3, biseau*1e-3, 4, 0
        def contour(Q): s = c.splines.new("POLY"); s.points.add(len(Q)-1); s.points.foreach_set("co", np.c_[Q*1e-3, np.zeros(len(Q)), np.ones(len(Q))].astype(np.float32).ravel()); s.use_cyclic_u = True
        W = np.maximum(W-biseau, .012); contour(np.r_[np.c_[W, Y], np.c_[-W[::-1], Y[::-1]]]); q = np.arange(56)*TAU/56; contour(np.c_[(R2+biseau)*np.cos(-q), yc+dy+(R2+biseau)*np.sin(-q)]); c.materials.append(mat); o = link(bpy.data.objects.new(nom, c)); o.parent = P; o.location = (0, 0, z*1e-3); o.rotation_mode = "XYZ"; return o
    g["heures"] = aiguille("heures", lambda y: np.interp(y, [-.3, 1.5, 8.2, 11.3, 14.6], [1.0, .95, .62, .42, .05]), -1.2, 14.6, (9.9, 1.95, 1.05, .28), 1.05)
    g["minutes"] = aiguille("minutes", lambda y: np.interp(y, [-.3, 1.5, 14.5, 18.5, 22.9], [.92, .82, .44, .33, .04]), -1.1, 22.9, (16.9, 1.62, .86, .24), 1.62)
    g["secondes"] = aiguille("secondes", lambda y: np.interp(y, [-6.6, -5.2, 0, 23.6], [.10, .20, .17, .05]), -6.6, 23.6, (-4.6, .98, .46, .0), 2.15, .03, .055)
    for nom, r, z0, z1 in (("canon_h", 1.72, .3, 1.32), ("canon_m", 1.38, 1.3, 1.92)): g[nom] = tour(nom, [(r, z0), (r, z1, .12), (.01, z1)], BLEU, n=64, parent=P)
    g["canon_s"] = tour("canon_s", [(.82, 1.8), (.82, 2.28, .10), (.55, 2.36, .1), (.52, 2.62, .12), (.01, 2.66)], ACIER, n=64, parent=P)
    # pendant, couronne cannelée, anneau de bélière
    Ry = Matrix.Rotation(math.radians(-90), 4, "X"); A = lambda y: Matrix.Translation((0, y, -2.8)) @ Ry           # axe z du tour → +y de la montre
    g["pendant"] = tour("pendant", [(4.3, -1.5), (3.5, .4, .8), (2.75, 1.6, .6), (2.75, 3.6, .4), (3.5, 4.3, .4), (3.6, 5.0, .3), (2.4, 5.4)], OR, n=96, M=A(31.2), parent=P, creux=[.8, .5, .2, .1, 0, 0, .1, .4, .8])
    g["couronne"] = tour("couronne", [(2.3, .0), (4.2, .25, .4), (4.45, .9, .3), (4.45, 4.2, .5), (3.7, 5.3, .8), (1.6, 6.1, 1.2), (.01, 6.25)], OR, M=A(36.7), parent=P, cannelures=(34, .34, 4.05), creux=[.9, .6, .2, .1, .1, .1, 0, 0, 0])
    B_ = [(3.0, 33.9), (4.6, 33.7), (6.9, 34.5), (8.75, 36.9), (9.25, 40.0), (8.4, 43.1), (6.2, 45.6), (3.2, 47.0)]; B_ = B_+[(0.0, 47.4)]+[(-x, y) for x, y in B_[::-1]]; K_B = [(float(i), Vector((x, y))) for i, (x, y) in enumerate(B_)]; q = math.radians(15)
    path = [spline(K_B, u) for u in np.linspace(0, len(B_)-1, 90)]; path = np.array([(p.x, 33.9+(p.y-33.9)*math.cos(q), -2.8+(p.y-33.9)*math.sin(q)) for p in path]); t = np.linspace(-1, 1, 90); V, F2 = sweep(path, np.stack([1.28-.42*np.abs(t)**2.2]*2, -1), 2.0, 24, up=(0, 0, 1)); o = uv_plan(mesh("anneau", V*1e-3, tri_fix(V, F2), OR, True)); o.parent = P; g["anneau"] = o
    for sx_ in (-1, 1): tour("pivot", [(1.7, 0), (1.7, 1.5, .45), (1.1, 1.9, .3), (.01, 2.0)], OR, n=32, M=Matrix.Translation((sx_*2.6, 33.9, -2.8)) @ Matrix.Rotation(sx_*math.radians(90), 4, "Y"), parent=P)
    return g
G = montre(); MONTRE.rotation_euler = (INCL, 0, 0); bpy.context.view_layer.update(); MONTRE.matrix_world = Matrix.Rotation(INCL, 4, "X") @ Matrix.Rotation(ROUL, 4, "Z"); bpy.context.view_layer.update()
_pts = np.concatenate([verts(G[k]) for k in ("carrure", "fond", "lunette")]); MONTRE.location.z = -float(_pts[:, 2].min()); bpy.context.view_layer.update(); _pts[:, 2] -= _pts[:, 2].min()
W_ = lambda x, y, z=0.0: MONTRE.matrix_world @ Vector((x*1e-3, y*1e-3, z*1e-3))
CADRAN, FEN, NORM = W_(0, 0), W_(0, FY, -1.0), (MONTRE.matrix_world.to_3x3() @ Vector((0, 0, 1))).normalized(); print("INFO montre", [round(x, 4) for x in CADRAN], "fenêtre", [round(x, 4) for x in FEN], "normale", [round(x, 3) for x in NORM])

# ================================================================ le décor : bureau, livre, carnet, chaîne, lunettes, dossiers
DESK = box("bureau", (1.90, 1.18, .032), (.10, .33, -.016), desk_mat(), .0022, 4)
PAPER = paper_edge("tranche", (.40, .31, .20), (.80, .72, .57))
def livre(w, d, ep, loc, rz, toile):
    r = link(bpy.data.objects.new("livre", None)); c = .0028
    for z in (c/2, ep-c/2): b = box("plat", (w, d, c), (0, 0, z), toile, .0009, 3); b.parent = r
    b = box("pages", (w-.010, d-.008, ep-2*c), (0, 0, ep/2), PAPER, .0006, 2); b.parent = r; b = box("dos", (.004, d, ep-.0004), (-w/2+.0004, 0, ep/2), toile, .0018, 4); b.parent = r; r.location = loc; r.rotation_euler[2] = rz; return r
HL = .0245; HCAR = .0212; ZTOP = HL+HCAR
_c = _pts[np.abs(_pts[:, 2]-(ZTOP-.002)) < .0012]; YAPP = float(_c[:, 1].max())+.0002; print("INFO appui de la montre : y %.4f à z %.4f" % (YAPP, ZTOP))
livre(.215, .150, HL, (-.0605, YAPP+.0030+.075, 0), math.radians(1.2), CLOTH)
CARN = link(ph_model("binder_notebook", names=["binder_notebook_closed"])["binder_notebook_closed"]); CARN.rotation_euler[2] = math.radians(-90-1.0); CARN.location = (-.0605+.1003-.092, YAPP+.1599+.0012, HL+.0021)
for m_ in {q.material for q in CARN.material_slots if q.material}:
    pr_ = principled(m_); bc = pr_.inputs["Base Color"]
    if bc.links: sk = bc.links[0].from_socket; hsv = N_(m_, "ShaderNodeHueSaturation", {"Hue": .492, "Saturation": 1.15, "Value": 1.7, "Color": sk}); m_.node_tree.links.new(hsv.outputs[0], bc)

def chaine(P, pas=3.75, L=6.0, l=4.5, fil=.56, mat=OR):
    """chaîne forçat posée : maillons ovales, un sur deux tourné, qui suivent les points P (mètres)"""
    K_ = [(float(i), Vector(p)) for i, p in enumerate(P)]; q = [spline(K_, u) for u in np.linspace(0, len(P)-1, 60*len(P))]; q = np.array([tuple(x) for x in q]); s_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; n = int(s_[-1]/(pas*1e-3)); r = np.random.default_rng(8)
    m, k = 26, 10; a, b = np.arange(m)*TAU/m, np.arange(k)*TAU/k; ex = (np.abs(np.cos(a))**.85)*np.sign(np.cos(a))*(L/2-fil); ey = np.sin(a)*(l/2-fil); T = np.stack([np.roll(ex, -1)-np.roll(ex, 1), np.roll(ey, -1)-np.roll(ey, 1)], -1); T /= np.linalg.norm(T, axis=1, keepdims=True); No = np.stack([T[:, 1], -T[:, 0]], -1)
    base = np.stack([ex[:, None]+No[:, :1]*np.cos(b)*fil, ey[:, None]+No[:, 1:]*np.cos(b)*fil, np.repeat(np.sin(b)[None]*fil, m, 0)], -1).reshape(-1, 3); nb_ = np.stack([No[:, :1]*np.cos(b), No[:, 1:]*np.cos(b), np.repeat(np.sin(b)[None], m, 0)], -1).reshape(-1, 3); i, j = np.meshgrid(np.arange(m), np.arange(k), indexing="ij"); f = np.stack([i*k+j, i*k+(j+1) % k, (i+1) % m*k+(j+1) % k, (i+1) % m*k+j], -1).reshape(-1, 4)[:, ::-1]; V, N, F_ = [], [], []
    for c in range(n):
        s0 = (c+.5)*pas*1e-3; p = np.array([np.interp(s0, s_, q[:, d]) for d in range(3)]); t = np.array([np.interp(s0+.0015, s_, q[:, d])-np.interp(s0-.0015, s_, q[:, d]) for d in range(3)]); t /= np.linalg.norm(t); up = np.array([0, 0, 1.0]) if abs(t[2]) < .8 else np.array([0, 1.0, 0]); y = np.cross(up, t); y /= np.linalg.norm(y); z = np.cross(t, y)
        w = (45 if c % 2 else -45)+r.normal(0, 7); w = math.radians(w); y2 = y*math.cos(w)+z*math.sin(w); z2 = -y*math.sin(w)+z*math.cos(w); M = np.stack([t, y2, z2], -1); V.append(base*1e-3 @ M.T+p); N.append(nb_ @ M.T); F_.append(f+c*len(base))
    o = uv_plan(npmesh("chaine", np.concatenate(V), np.concatenate(F_), mat, np.concatenate(N))); print("INFO chaîne", n, "maillons"); return o
_h = W_(0, 47.2, .9); XF = -.0605+.1075; chaine([_h+Vector((0, .0012, -.001)), _h+Vector((.004, .010, -.013)), (.013, YAPP+.020, ZTOP+.0040), (.026, YAPP+.022, ZTOP+.0022), (.038, YAPP+.013, ZTOP+.0022), (.0450, YAPP+.0035, ZTOP+.0012), (.0485, YAPP-.0040, ZTOP-.0080), (.0500, YAPP-.0050, .022), (.0520, YAPP-.0060, .0062), (.0570, YAPP-.0100, .0021), (.0660, -.0060, .0021), (.0780, -.0100, .0021), (.0900, -.0030, .0021), (.0960, .0110, .0021), (.1080, .0170, .0021), (.1230, .0100, .0021), (.1400, .0020, .0021), (.1650, .0050, .0021), (.2000, .0000, .0021)])
def poser(o_, parts, x, y, rz, z0=0.0):
    """pose un objet sur un plan : tangage pour que l'avant et l'arrière touchent"""
    P = [verts(o, o.matrix_local) for o in parts]; A = np.concatenate(P); av, ar_ = A[A[:, 1] < .02], A[A[:, 1] > .10]; lo, hi = -.4, .4
    for _ in range(40):
        a = (lo+hi)/2; z = lambda Q: (Q[:, 1]*math.sin(a)+Q[:, 2]*math.cos(a)).min()
        if z(av) > z(ar_): hi = a
        else: lo = a
    o_.rotation_mode = "XYZ"; o_.rotation_euler = (a, 0, rz); o_.location = (x, y, z0-z(av))
GL, _parts = glasses(); bpy.context.view_layer.update(); poser(GL, _parts, .150, .170, math.radians(-24))
def chemise(w, d, h, loc, rz, color, nom):
    m = material("carte_"+nom, color, .48); wire(m, bump(m, noise(m, objco(m), 900, 2), .00003, .3), "Normal"); r = link(bpy.data.objects.new(nom, None))
    for b in (box("corps", (w-.003, d-.003, h-.0012), (0, 0, (h-.0012)/2), m, .003, 5), box("plat", (w, d, .0011), (.0004, -.0002, h-.00055), m, .00045, 2), box("elastique", (.0052, d+.0022, h+.002), (w/2-.022, 0, h/2), material("el_"+nom, tuple(c*.42 for c in color), .7), .0011, 3)): b.parent = r
    r.location = loc; r.rotation_euler[2] = rz
chemise(.300, .240, .0190, (.212, .470, 0), math.radians(3), (.075, .400, .455), "chemise_a"); chemise(.298, .238, .0150, (.217, .474, .0190), math.radians(-1.5), (.105, .47, .52), "chemise_b")

# ================================================================ la lumière : une seule horloge (n2_commun.ciel) règle soleil, fenêtre, pièce et fond
def horloge(nom, valeur=1.0):
    """réglage partagé par plusieurs matières : (fonction qui donne la sortie dans un arbre, prise à animer)"""
    g = bpy.data.node_groups.new(nom, "ShaderNodeTree"); g.interface.new_socket("v", in_out="OUTPUT", socket_type="NodeSocketFloat"); o = g.nodes.new("NodeGroupOutput"); v = val(g, nom, valeur); g.links.new(v, o.inputs[0]); return (lambda m: N_(m, "ShaderNodeGroup", node_tree=g).outputs[0]), v
jour_, K_JOUR = horloge("jour_n2"); chaud_, K_CHAUD = horloge("chaud_n2", 0.0)
def teinte(m, j, blanc, soir, nuit):
    """couleur d'une source selon l'heure : nuit bleue, soir orangé, plein jour"""
    q = N_(m, "ShaderNodeMix", {6: (*blanc, 1), 7: (*soir, 1)}, data_type="RGBA"); t = m.node_tree if hasattr(m, "node_tree") else m; t.links.new(math_(m, "MULTIPLY", chaud_(m), .85), q.inputs[0]); r = N_(m, "ShaderNodeMix", {6: (*nuit, 1), 7: q.outputs[2]}, data_type="RGBA"); t.links.new(j, r.inputs[0]); return r.outputs[2]
def emis(nom, color, strength=1.0, tex_=None, nuit=(.022, .046, .125), soir=(1.0, .56, .26)):
    m = bpy.data.materials.new(nom); m.use_nodes = True; t = m.node_tree; t.nodes.remove(principled(m)); out = next(n for n in t.nodes if n.type == "OUTPUT_MATERIAL"); c = (*color, 1); l = max(color)
    c = teinte(m, jour_(m), color, tuple(.75*a*l for a in soir), tuple(a*l*2.0 for a in nuit))
    if tex_: c = mixc(m, 1.0, image(m, tex_files(tex_)["diff"], N_(m, "ShaderNodeMapping", {"Vector": objco(m), "Rotation": (math.radians(90), 0, math.radians(90))}).outputs[0], False), c, "MULTIPLY")
    t.links.new(N_(m, "ShaderNodeEmission", {"Color": c, "Strength": strength}).outputs[0], out.inputs["Surface"]); m.cycles.emission_sampling = "NONE"; return m
def sheet(name, w, h, z0, y, mat):
    o = mesh(name, [(-w/2, y, z0), (w/2, y, z0), (w/2, y, z0+h), (-w/2, y, z0+h)], [(0, 1, 2, 3)], mat); o.data.uv_layers.new(name="UVMap").data.foreach_set("uv", [0, 0, 1, 0, 1, 1, 0, 1]); return o
def fond():
    """la fenêtre à lames de p3, très floue : c'est elle qui dit le jour et la nuit derrière la montre"""
    Y, Z0 = 3.0, -.50; B = [sheet("ciel", 7, 2.4, .1, Y+.4, emis("ciel", (.62, .80, 1.0), 1.55))]; r_ = np.random.default_rng(12); tone = [emis("lame_%d" % k, tuple(c*v for c in (.98, .90, .76)), .60) for k, v in enumerate((.86, .95, 1.03, 1.12))]; x = -2.6
    while x < 3.0: a = math.radians(r_.normal(47, 4)); w = .127; c, s_ = math.cos(a)*w/2, math.sin(a)*w/2; B.append(mesh("lame", [(x-c, Y-s_, .235), (x+c, Y+s_, .235), (x+c, Y+s_, 1.95), (x-c, Y-s_, 1.95)], [(0, 1, 2, 3)], tone[int(r_.integers(4))])); x += .1125+r_.normal(0, .002)
    honey = emis("meuble", (.62, .36, .17), .62, "okoume_veneer"); pier = emis("pilier", (.62, .37, .18), .50, "okoume_veneer"); B += [box("pilier", (.80, .3, 2.4), (-1.02, Y+.02, .7), pier), box("tablette", (6, .30, .035), (.2, Y-.10, .195), honey), box("meuble", (6, .5, .9), (.2, Y-.05, -.36), honey), box("dessus", (6, .56, .035), (.2, Y-.10, .108), emis("dessus", (.20, .085, .040), .5))]
    for o in B: o.location.z += Z0
    return B
BG = fond()
def monde(force):
    w = bpy.data.worlds.new("piece"); S.world = w; w.use_nodes = True; t = w.node_tree; t.nodes.clear(); e = N_(t, "ShaderNodeTexEnvironment", {"Vector": N_(t, "ShaderNodeTexCoord").outputs["Generated"]}); e.image = bpy.data.images.load(TEX+"/p3_piece.hdr"); j = jour_(t); c = N_(t, "ShaderNodeMix", {0: 1.0, 6: e.outputs[0]}, data_type="RGBA", blend_type="MULTIPLY"); t.links.new(teinte(t, j, (1, 1, 1), (.86, .90, 1.0), (.30, .47, 1.0)), c.inputs[7])
    bg = N_(t, "ShaderNodeBackground", {"Color": c.outputs[2], "Strength": math_(t, "MULTIPLY", math_(t, "MULTIPLY_ADD", j, 1-E_("NUIT", .15), E_("NUIT", .15)), force)}); out = N_(t, "ShaderNodeOutputWorld"); t.links.new(bg.outputs[0], out.inputs[0])
monde(E_("AMB", 1.0))
WIN = area((-1.75, -.55, .95), (.0, .05, .04), 1.5, E_("FEN", 42), (1, 1, 1), "fenetre", 180, 1.5); WIN.data.use_nodes = True; _t = WIN.data.node_tree; _e = next(n for n in _t.nodes if n.type == "EMISSION"); _t.links.new(teinte(_t, jour_(_t), (.95, .975, 1.0), (.74, .84, 1.0), (.27, .45, 1.0)), _e.inputs["Color"]); _t.links.new(math_(_t, "MULTIPLY_ADD", jour_(_t), 1-E_("NUITF", .17), E_("NUITF", .17)), _e.inputs["Strength"])
def soleil(D=9.0, rayon=.050, demi=7.5):
    """soleil derrière une fenêtre à petits bois : projecteur lointain dont le motif est calculé dans la lampe, donc sans bruit (même procédé que p3). u : mètres vers la droite, w : vers le haut, dans le plan qui passe par la montre"""
    l = bpy.data.lights.new("soleil", "SPOT"); l.energy, l.color, l.shadow_soft_size, l.spot_size, l.spot_blend = 1.0, (1, 1, 1), rayon, math.radians(2*demi), .15; l.use_nodes = True; o = link(bpy.data.objects.new("soleil", l)); o.rotation_mode = "QUATERNION"
    t = l.node_tree; em = next(n for n in t.nodes if n.type == "EMISSION"); geo = N_(t, "ShaderNodeNewGeometry").outputs; tr = lambda s_, k: N_(t, "ShaderNodeSeparateXYZ", {0: N_(t, "ShaderNodeVectorTransform", {"Vector": s_}, vector_type=k, convert_from="WORLD", convert_to="OBJECT").outputs[0]}).outputs
    q, P0 = tr(geo["Incoming"], "VECTOR"), tr(geo["Position"], "POINT"); z = math_(t, "ABSOLUTE", q[2]); u, w = (math_(t, "MULTIPLY_ADD", math_(t, "DIVIDE", q[i], z), D, P0[i]) for i in (0, 1)); return o, t, em, u, w
SOL, ST_, EM_, _u, _w = soleil(); SOL_D = 9.0
def reflet():
    """la fenêtre telle que la reflètent le verre bombé, l'or et le vernis : invisible à la caméra et sans effet sur l'éclairage"""
    m = bpy.data.materials.new("fenetre_reflet"); m.use_nodes = True; t = m.node_tree; t.nodes.remove(principled(m)); out = next(n for n in t.nodes if n.type == "OUTPUT_MATERIAL"); q = N_(m, "ShaderNodeSeparateXYZ", {0: N_(m, "ShaderNodeTexCoord").outputs["UV"]}).outputs; d = lambda a, c, e: math_(m, "GREATER_THAN", math_(m, "ABSOLUTE", math_(m, "SUBTRACT", a, c)), e)
    v = math_(m, "MULTIPLY", d(q[0], .5, .030), math_(m, "MULTIPLY", d(q[1], .34, .016), d(q[1], .67, .016))); ciel_ = mixc(m, q[1], (.92, .95, 1.0), (.55, .74, 1.0)); toit = remap(m, math_(m, "ADD", q[1], math_(m, "MULTIPLY", noise(m, N_(m, "ShaderNodeTexCoord").outputs["UV"], 7, 3), .22)), .24, .30); c = mixc(m, toit, (.10, .12, .10), ciel_)
    c = mixc(m, 1.0, c, teinte(m, jour_(m), (1, 1, 1), (1.0, .60, .30), (.035, .065, .16)), "MULTIPLY"); t.links.new(N_(m, "ShaderNodeEmission", {"Color": c, "Strength": math_(m, "MULTIPLY", v, E_("REFLET", 7.0))}).outputs[0], out.inputs["Surface"]); m.cycles.emission_sampling = "NONE"
    a, e = math.radians(-30), math.radians(30); dr = Vector((math.sin(a)*math.cos(e), -math.cos(a)*math.cos(e), math.sin(e))); o = mesh("fenetre_reflet", [(-.25, -.70, 0), (.25, -.70, 0), (.25, .70, 0), (-.25, .70, 0)], [(0, 1, 2, 3)], m); o.data.uv_layers.new(name="UVMap").data.foreach_set("uv", [1, 0, 0, 0, 0, 1, 1, 1]); o.matrix_world = Matrix.Translation(CADRAN+dr*2.0) @ dr.to_track_quat("Z", "Y").to_matrix().to_4x4()
    for k in ("camera", "diffuse", "transmission", "volume_scatter", "shadow"): setattr(o, "visible_"+k, False)
reflet()
def drapeau():
    """carton noir du photographe d'orfèvrerie, à droite hors champ : il donne à l'or un côté sombre qui le dessine. Seuls les reflets le voient"""
    m = bpy.data.materials.new("drapeau"); m.use_nodes = True; t = m.node_tree; t.nodes.remove(principled(m)); out = next(n for n in t.nodes if n.type == "OUTPUT_MATERIAL"); t.links.new(N_(m, "ShaderNodeEmission", {"Color": (.012, .010, .009, 1), "Strength": 1.0}).outputs[0], out.inputs["Surface"]); m.cycles.emission_sampling = "NONE"
    for az, el, w, h in ((44, 14, .62, .60), (-4, 62, .50, .34)):
        a, e = math.radians(az), math.radians(el); dr = Vector((math.sin(a)*math.cos(e), -math.cos(a)*math.cos(e), math.sin(e))); o = mesh("drapeau", [(-w/2, -h/2, 0), (w/2, -h/2, 0), (w/2, h/2, 0), (-w/2, h/2, 0)], [(0, 1, 2, 3)], m); o.matrix_world = Matrix.Translation(CADRAN+dr*.85) @ dr.to_track_quat("Z", "Y").to_matrix().to_4x4()
        for k in ("camera", "diffuse", "transmission", "volume_scatter", "shadow"): setattr(o, "visible_"+k, False)
drapeau()
K_CEN, K_FILE, K_FORCE, K_DEMI, K_DOUX, K_MONT = (val(ST_, k) for k in ("centre", "file", "force", "demi", "doux", "montant")); K_COUL = N_(ST_, "ShaderNodeRGB"); ST_.links.new(K_COUL.outputs[0], EM_.inputs["Color"])
def motif(t, u, w):
    """la tache de lumière d'une fenêtre haute (centre, demi-largeur, bords doux), coupée d'un montant et de petits bois, et celle, plus étroite, du vantail voisin ; moyennée sur la durée d'ouverture (file : chemin parcouru pendant la pose) ; feuillage léger au-dehors"""
    pen = math_(t, "MULTIPLY_ADD", w, .10, u); T = None; h2 = math_(t, "MULTIPLY", K_DEMI, .36); f0 = lambda ab, h: math_(t, "SUBTRACT", 1.0, N_(t, "ShaderNodeMapRange", {0: ab, 1: math_(t, "SUBTRACT", h, K_DOUX), 2: math_(t, "ADD", h, K_DOUX), 3: 0.0, 4: 1.0}, interpolation_type="SMOOTHSTEP").outputs[0])
    for k in (-.34, 0.0, .34):
        x = math_(t, "SUBTRACT", pen, math_(t, "MULTIPLY_ADD", K_FILE, k, K_CEN)); ab = math_(t, "ABSOLUTE", x); m_ = N_(t, "ShaderNodeMapRange", {0: ab, 1: K_MONT, 2: math_(t, "ADD", K_MONT, .013), 3: .15, 4: 1.0}, interpolation_type="SMOOTHSTEP").outputs[0]
        p = math_(t, "MAXIMUM", math_(t, "MULTIPLY", f0(ab, K_DEMI), m_), math_(t, "MULTIPLY", f0(math_(t, "ABSOLUTE", math_(t, "SUBTRACT", x, math_(t, "MULTIPLY_ADD", K_DEMI, 1.42, .056))), h2), .85)); T = p if T is None else math_(t, "ADD", T, p)
    bois = remap(t, math_(t, "PINGPONG", math_(t, "ADD", w, .062+.5*.185), .185), .005, .030); leaf = remap(t, noise(t, N_(t, "ShaderNodeCombineXYZ", {0: u, 1: w, 2: K_CEN}).outputs[0], 9.0, 1, .5), .34, .62, .80, 1.0); return math_(t, "MULTIPLY", math_(t, "MULTIPLY", T, 1/3), math_(t, "MULTIPLY", bois, leaf))
ST_.links.new(math_(ST_, "MULTIPLY", motif(ST_, _u, _w), K_FORCE), EM_.inputs["Strength"])

# ================================================================ mouvement
C = camera(lens=100, fstop=4, clip=(.01, 50)); D0, D1 = .575, 2*RO*1e-3/.858/(.36*670/1600)+.00115      # à la fin, la bague fait 0,858 fois la hauteur du cadre : la roue de n3 prend sa place
AVANCE = [(0.0, 0.0), (1.3, .055), (2.0, .33), (2.7, .74), (3.25, .945), (3.77, .988), (sec(LAST), 1.0)]
def _roulis():
    """roulis qui aligne le haut de l'image sur le XII de la montre, caméra à l'aplomb"""
    q = (-NORM).to_track_quat("-Z", "Y"); X, Y = q @ Vector((1, 0, 0)), q @ Vector((0, 1, 0)); h = MONTRE.matrix_world.to_3x3() @ Vector((0, 1, 0)); return math.atan2(-h.dot(X), h.dot(Y))
ROULIS = _roulis()
def tache(t):
    """tache de soleil dans le plan de la montre (mètres, en travers des rayons) : centre, demi-largeur, douceur du bord, demi-largeur du montant (-1 : pas de montant)"""
    c = K.ciel_b(t); q = c["course"]; ca = math.cos(math.radians(c["az"])); uf = (FEN-CADRAN).dot(Vector((ca, math.sin(math.radians(c["az"])), 0)))
    if c["nuit"]: return .10-.20*q, .30, .05, -1.0                         # clair de lune : large, sans bord net sur le cadran, les chiffres restent lisibles
    if t > 3.3: fin = K.lisse5(t, 3.38, 3.84); return uf+(.042*(1-fin)-.0010)*ca, .0118*ca, .0060*ca, -1.0        # la dernière lame de soleil glisse et s'arrête sur 1959
    if t < 2.0: q0 = K.ciel_b(0)["course"]; p = max(0.0, (q-q0)/(1-q0)); return lerp(.002, -.135, p), lerp(.043, .070, smooth(min(1, 2*p))), .010, -1.0
    return .135-.27*q, .070, .012, .004
def key(sock, v, f): sock.default_value = v; sock.keyframe_insert("default_value", frame=f)
def animate(f):
    t = sec(f); h, m, s = K.aiguilles(t); G["heures"].rotation_euler = (0, 0, -h); G["minutes"].rotation_euler = (0, 0, -m); G["secondes"].rotation_euler = (0, 0, -s); G["secondes"].hide_render = abs(K.aiguilles(sec(f+.5))[2]-K.aiguilles(sec(f-.5))[2])*E_("FLOU", .5) > 5.0; G["secondes"].keyframe_insert("hide_render", frame=f)
    y = K.annee(t); u = y % 10; T = math.floor(y/10+1e-9)+max(0.0, u-9); c2 = max(0.0, T % 10-9) if u > 9 else 0.0; Hn = math.floor(y/100+1e-9)+c2; c3 = max(0.0, Hn % 10-9) if c2 > 0 else 0.0; Mi = math.floor(y/1000+1e-9)+c3
    for o, p in zip(G["tambours"], (Mi, Hn, T, y)): o.rotation_euler = (TAU*p/10, 0, 0)
    # caméra : d'une vue basse où la fenêtre luit derrière la montre, jusqu'à l'aplomb de la petite fenêtre
    e = spline(AVANCE, t); D = math.exp(lerp(math.log(D0), math.log(D1), e)); q = smooth(clamp(e/.97)); az, el = math.radians(lerp(11, 0, q)), math.radians(lerp(5.5, 90-math.degrees(INCL), q)); cible = Vector((.0290, .0, .0372)).lerp(FEN, smooth(clamp(e/.90))); d = Vector((math.sin(az)*math.cos(el), -math.cos(az)*math.cos(el), math.sin(el)))
    loc = cible+d*D; net = CADRAN.lerp(FEN, clamp(e*1.4)); dist = (net-loc).dot(-d); k = K.lisse(f, 1, 10); inv = lerp(1/.36, 1/dist, k); aim(C, loc, cible, focus=1/inv, roll=lerp(0, ROULIS, q), shake=.10*(1-q)+.02*(1-K.lisse(t, 4.0, sec(LAST))), f=f)
    C.data.dof.aperture_fstop = lerp(lerp(2.0, 4.0, k), 12.0, smooth(clamp(e/.95))); C.data.dof.keyframe_insert("aperture_fstop", frame=f)
    # ciel : le soleil puis la lune passent de gauche à droite, donc la tache de lumière balaie la table de droite à gauche
    c = K.ciel_b(t); a_, e_ = math.radians(c["az"]), math.radians(c["el"]); ca = math.cos(a_); ds = Vector((math.sin(a_)*math.cos(e_), -ca*math.cos(e_), math.sin(e_))); SOL.location = CADRAN+ds*SOL_D; SOL.rotation_quaternion = ds.to_track_quat("Z", "Y"); key(K_JOUR, c["jour"], f); key(K_CHAUD, c["chaud"], f)
    (x0, h, dx, mt), (x1, _, _, _) = tache(t), tache(t+.5/24); xm = tache(t-.5/24)[0]; key(K_CEN, x0, f); key(K_FILE, (x1-xm)*E_("FLOU", .5) if abs(x1-xm) < .12 else 0.0, f); key(K_DEMI, h, f); key(K_DOUX, dx, f); key(K_MONT, mt, f)
    cc = c["chaud"]**.8; col = (.40, .60, 1.0) if c["nuit"] else tuple(lerp(a, b, cc) for a, b in zip((1.0, .87, .70), (1.0, .50, .20))); key(K_COUL.outputs[0], (*col, 1), f); key(K_FORCE, c["lune"]*E_("LUNE", .055) if c["nuit"] else c["soleil"], f); SOL.data.energy = E_("SOL", 7000)
if VUE:                                                                   # vues de contrôle fixes
    _an = animate
    def animate(f):
        _an(f); l, t_, n = {"large": ((.16, -.62, .16), (.02, .04, .035), 50), "dessus": ((.05, -.12, .55), (.03, .05, 0), 45), "cote": ((.42, -.10, .10), (0, .03, .03), 60), "haut": ((.05, -.16, .13), W_(0, 36), 70)}[VUE]; aim(C, l, t_, lens=n, focus=Vector(t_)); C.data.dof.aperture_fstop = 16; C.data.dof.keyframe_insert("aperture_fstop", frame=f)
run(os.path.splitext(os.path.basename(os.path.abspath(__file__)))[0]+("_"+VUE if VUE else ""), LAST, animate, [C, SOL, G["heures"], G["minutes"], G["secondes"]]+G["tambours"], blur=E_("FLOU", .5), bounces=(5, 2, 3, 2, 8))
