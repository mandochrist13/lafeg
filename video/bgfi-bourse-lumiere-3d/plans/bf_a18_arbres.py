"""(Copie de n10b_arbres.py, pour le plan bf_a18.) Arbres du plan n10b, faits pour être vus d'en haut : chaque feuille ou foliole est un quadrilatère, regroupé en touffes, elles-mêmes posées sur les lobes d'un houppier.
Espèces : couronne serrée, couronne à rosettes, feuillage fin étagé, émergent ouvert, parasolier, drapé de lianes, palmier à huile, cocotier, arbre mort, buisson, liseron de plage.
Chaque fonction renvoie un objet Blender non lié à la scène, pied à l'origine, axe Z vers le haut."""
from b3d import *
import numpy as np
f4 = np.float32
def unit(v): return v/np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
def maille(name, V, C=None, M=None, mats=()):
    """V (N, 4, 3) ; C : albédo linéaire par face ; M : numéro de matière par face"""
    V = np.asarray(V, f4); n = len(V); me = bpy.data.meshes.new(name); me.vertices.add(4*n); me.vertices.foreach_set("co", V.ravel()); me.loops.add(4*n); me.loops.foreach_set("vertex_index", np.arange(4*n, dtype=np.int32)); me.polygons.add(n); me.polygons.foreach_set("loop_start", np.arange(0, 4*n, 4, dtype=np.int32))
    if C is not None: me.attributes.new("teinte", "FLOAT_COLOR", "FACE").data.foreach_set("color", np.c_[np.asarray(C, f4), np.ones(n, f4)].astype(f4).ravel())
    for m in mats: me.materials.append(m)
    if M is not None: me.polygons.foreach_set("material_index", np.asarray(M, np.int32))
    me.update(calc_edges=True); return bpy.data.objects.new(name, me)
def matieres():
    """feuille mince et translucide, teinte portée par la face et décalée d'un arbre à l'autre ; bois"""
    m = material("bf_a18_feuille", (.05, .1, .02), .44, Specular_IOR_Level=.34); N, L = m.node_tree.nodes, m.node_tree.links; p = principled(m); p.inputs["Thin Wall"].default_value = True; p.inputs["Subsurface Weight"].default_value = .42
    a = N.new("ShaderNodeAttribute"); a.attribute_name = "teinte"; oi = N.new("ShaderNodeObjectInfo"); r = N.new("ShaderNodeValToRGB"); e = r.color_ramp.elements; r.color_ramp.interpolation = "LINEAR"
    for i, (q, c) in enumerate(((0, (.56, .66, .66)), (.28, (.84, .91, .84)), (.55, (1.02, .97, .84)), (.80, (1.32, 1.13, .84)), (1.0, (.76, .87, 1.00)))):
        k = e[i] if i < 2 else e.new(q); k.position = q; k.color = (*c, 1)
    L.new(oi.outputs["Random"], r.inputs[0]); x = N.new("ShaderNodeMix"); x.data_type, x.blend_type = "RGBA", "MULTIPLY"; x.inputs[0].default_value = 1; x.clamp_result = False; L.new(a.outputs["Color"], x.inputs[6]); L.new(r.outputs[0], x.inputs[7]); L.new(x.outputs[2], p.inputs["Base Color"])
    b = material("bf_a18_bois", (.2, .2, .2), .92, Specular_IOR_Level=.2); N, L = b.node_tree.nodes, b.node_tree.links; a = N.new("ShaderNodeAttribute"); a.attribute_name = "teinte"; L.new(a.outputs["Color"], principled(b).inputs["Base Color"]); return m, b
FEUILLE = BOIS = None
def _mats():
    global FEUILLE, BOIS
    if FEUILLE is None: FEUILLE, BOIS = matieres()
    return FEUILLE, BOIS
ECORCE, ECORCE_CLAIRE, GRIS = (.095, .080, .064), (.25, .22, .185), (.36, .33, .29)
# albédo linéaire : feuille âgée ou à l'ombre → feuille jeune au soleil
TEINTES = {"okoume": ((.019, .050, .013), (.060, .112, .026)), "sombre": ((.010, .031, .012), (.028, .066, .021)), "clair": ((.036, .074, .015), (.102, .152, .032)), "gris": ((.042, .070, .038), (.092, .128, .070)), "bleu": ((.013, .043, .022), (.034, .088, .040)),
           "liane": ((.026, .072, .015), (.064, .136, .026)), "roux": ((.036, .050, .015), (.098, .100, .032)), "palme": ((.020, .054, .013), (.058, .112, .024)), "coco": ((.032, .068, .013), (.104, .152, .028))}
ROUSSE, JAUNIE = np.array((.215, .088, .042)), np.array((.30, .235, .060))
def barre(a, b, r, r2=None, n=5):
    a, b = np.array(a, float), np.array(b, float); d = unit(b-a); u = unit(np.cross(d, [.31, .9, .22] if abs(d[2]) > .5 else [0, 0, 1.0])); v = np.cross(d, u); t = np.arange(n)*math.tau/n+.4; o = np.cos(t)[:, None]*u+np.sin(t)[:, None]*v; r2 = r if r2 is None else r2; j = np.roll(np.arange(n), -1); return np.stack([a+o*r, a+o[j]*r, b+o[j]*r2, b+o*r2], 1)
def fini(name, F, C, B, ecorce=ECORCE, rng=None):
    """réunit feuillage et bois"""
    mf, mb = _mats(); B = np.concatenate(B) if B else np.zeros((0, 4, 3)); cb = np.array(ecorce)*(np.random.default_rng(len(B)).uniform(.75, 1.2, (len(B), 1))); return maille(name, np.concatenate([F, B]), np.concatenate([C, cb]), np.r_[np.zeros(len(F)), np.ones(len(B))], (mf, mb))
def limbe(P, t, n, s, asp, pli=.18):
    """feuilles : P base-milieu, t direction de la nervure, n normale, s demi-longueur, asp demi-largeur relative ; bout qui retombe, limbe un peu plié"""
    b = np.cross(n, t); s = np.asarray(s)[:, None]; return np.stack([P-t*s, P+b*s*asp-n*s*pli*.5-t*s*.10, P+t*s-n*s*pli*1.4, P-b*s*asp-n*s*pli*.5-t*s*.10], 1)
def couronne(rng, R, H, pal, plat=.75, nl=18, tr=.45, nf=70, s=.13, asp=.42, mode="dome", vide=.04, nt=24, ouvert=0.0, rousses=0.0, jaunies=.012, jupe=.55):
    """R rayon, H hauteur du sommet ; nl lobes, nt touffes par lobe de rayon tr, nf feuilles par touffe de demi-longueur s ; ouvert : lobes séparés (étages). → quadrilatères, albédo, centres des lobes"""
    k = np.arange(nl); g = k*2.39996+rng.random()*6+rng.normal(0, .22, nl); q0 = np.sqrt((k+.45)/nl); r0 = R*.80*q0*rng.uniform(.90, 1.08, nl); rl = R*(1.02/np.sqrt(nl))*rng.uniform(.82, 1.32, nl)*(1.12-.22*q0)*(1-.22*ouvert)
    z = H-R*plat*(1-np.sqrt(np.maximum(1-(r0/R*.93)**2, 0)))-rl*.6-rng.uniform(0, .30+.5*ouvert, nl)*R*plat*.55; c = np.c_[r0*np.cos(g), r0*np.sin(g), z]
    nj = int(round(nl*jupe*(1-.6*ouvert)))                                  # lobes des flancs : de côté, la couronne est un dôme et non une ombrelle
    if nj: gj = rng.random()*6+np.arange(nj)*math.tau/nj+rng.normal(0, .25, nj); rj, lj = R*rng.uniform(.62, .90, nj), R*(1.02/np.sqrt(nl))*rng.uniform(.85, 1.28, nj); c = np.r_[c, np.c_[rj*np.cos(gj), rj*np.sin(gj), H-R*(.35+.65*plat)*rng.uniform(.85, 1.80, nj)-lj*.4]]; rl = np.r_[rl, lj]; nl += nj; k = np.arange(nl)
    i = np.repeat(k, nt); j = np.tile(np.arange(nt), nl); ct = 1-1.28*(j+.5)/nt; a = j*2.39996+rng.random(nl)[i]*6; st = np.sqrt(np.maximum(1-ct*ct, 0)); d = np.c_[st*np.cos(a), st*np.sin(a), ct]; d = unit(d+rng.normal(0, .16, d.shape)); eq = np.array([1, 1, .62 if mode != "plume" else .40]); q = c[i]+d*rl[i][:, None]*eq*rng.uniform(.86, 1.12, len(i))[:, None]
    # une touffe enfouie dans un autre lobe ne se voit pas
    D = np.linalg.norm((q[:, None]-c[None])/eq/rl[None, :, None], axis=-1); D[np.arange(len(i)), i] = 9; ok = (D.min(1) > .72) & (rng.random(len(i)) > vide); q, d, i = q[ok], d[ok], i[ok]; tt = tr*rng.uniform(.72, 1.38, len(q))
    m = len(q); n = m*nf; e = np.repeat(np.arange(m), nf); u = rng.random(n); az = rng.random(n)*math.tau; ha = np.c_[np.cos(az), np.sin(az), np.zeros(n)]; up = unit(d[e]*.75+np.array([0, 0, .85])); x = unit(np.cross(up, [.3, .8, .1])); y = np.cross(up, x)
    if mode == "rosette":                                                   # bouquets de longues feuilles en étoile au bout des rameaux
        el = rng.uniform(-.55, .62, n); t = unit((x*np.cos(az)[:, None]+y*np.sin(az)[:, None])*np.cos(el)[:, None]+up*np.sin(el)[:, None]); L = s*rng.uniform(.75, 1.25, n); P = q[e]+t*L[:, None]*1.10+up*(tt[e]*.12)[:, None]+rng.normal(0, .10, (n, 3))*tt[e][:, None]; nn = unit(up+t*(-.35)*np.sin(el)[:, None]+rng.normal(0, .20, (n, 3))); nn = unit(nn-t*(nn*t).sum(-1, keepdims=True)); F = limbe(P, t, nn, L, asp, .25)
    elif mode == "plume":                                                   # feuillage fin en plateaux : chaque touffe a son inclinaison, son contour en palmette et sa teinte, sinon la couronne vue de haut est lisse comme du feutre
        up = unit(unit(d*.75+np.array([0, 0, .85]))+rng.normal(0, .30, (m, 3)))[e]; x = unit(np.cross(up, [.3, .8, .1])); y = np.cross(up, x); tt = tt*.84; q = q+np.c_[np.zeros((m, 2)), rng.normal(0, .34, m)*tt]; rr = np.sqrt(u)*tt[e]*1.25*(.62+.38*np.abs(np.cos(2.5*az+rng.random(m)[e]*6.28))); P = q[e]+x*(rr*np.cos(az))[:, None]+y*(rr*np.sin(az))[:, None]+up*(rng.normal(0, .13, n)*tt[e]-.22*rr*rr/tt[e])[:, None]; nn = unit(up*1.0+rng.normal(0, .60, (n, 3))); t = unit(np.cross(nn, rng.normal(size=(n, 3)))); F = limbe(P, t, nn, s*rng.uniform(.7, 1.3, n), asp)
    else:                                                                    # petit dôme de feuilles
        w = unit(rng.normal(size=(n, 3))+1.05*up[e]); P = q[e]+w*(tt[e]*(.50+.55*u**.5))[:, None]*np.array([1, 1, .80]); nn = unit(.75*w+.55*up[e]+rng.normal(0, .42, (n, 3))); t = unit(np.cross(nn, rng.normal(size=(n, 3)))); F = limbe(P, t, nn, s*rng.uniform(.65, 1.35, n), asp)
    # teinte : claire et jaune en haut des touffes et de la couronne, plus sombre dessous
    ha_ = np.clip((P[:, 2]-q[e][:, 2])/(tt[e]*1.0)*.5+.5, 0, 1); hc = np.clip((q[:, 2]-(H-R*plat*1.25))/(R*plat*1.25), 0, 1)[e]; k = np.clip(.10+.48*ha_+.30*hc+rng.normal(0, .13, m)[e]+rng.normal(0, .12, n), 0, 1.1)[:, None]; lo, hi = (np.array(v) for v in TEINTES[pal]); C = lo*(1-k)+hi*k
    if mode == "plume": C = C*np.exp(rng.normal(0, .23, (m, 1))+rng.normal(0, .06, (m, 3)))[e]
    if rousses: rt = (rng.random(m) < rousses)[e] & (ha_ > .35); C[rt] = C[rt]*.35+ROUSSE*rng.uniform(.6, 1.05, (rt.sum(), 1))*.65
    jj = rng.random(n) < jaunies; C[jj] = JAUNIE*rng.uniform(.6, 1.1, (jj.sum(), 1)); return F, C, c
def charpente(rng, c, R, H, base=.045, bas=.42):
    B = [barre((0, 0, -3), (.1, .1, H*.55), R*base, R*base*.7, 7)]
    for v in c: h0 = np.array([.1, .1, min(H*rng.uniform(bas, bas+.26), v[2]-.1*R)]); mi = h0*.5+v*.5+np.array([0, 0, -.06*R])+rng.normal(0, .05*R, 3); B += [barre(h0, mi, R*.021, R*.013), barre(mi, v, R*.013, R*.004)]
    return B
def arbre(name, g, R, H, pal, ecorce=ECORCE, fin=1.0, **k):
    """fin < 1 : moins de feuilles, plus grandes (loin de la caméra)"""
    rng = np.random.default_rng(g)
    if fin < 1: k = {**k, "nf": max(4, int(k.get("nf", 70)*fin)), "s": k.get("s", .13)*fin**-.46, "nt": k.get("nt", 24)}
    F, C, c = couronne(rng, R, H, pal, **k); return fini(name, F, C, charpente(rng, c, R, H), ecorce)
def parasolier(name, g, R, H, fin=1.0):
    """Musanga : candélabre de branches claires, bouquets de grandes feuilles rondes à folioles rayonnantes"""
    rng = np.random.default_rng(g); n = int(46*(R/4.2)**2); k = np.arange(n); r = R*np.sqrt((k+.5)/n)*rng.uniform(.88, 1.1, n); a = k*2.39996+rng.normal(0, .3, n); z = H-(r/R)**2*R*.42-rng.uniform(0, .9, n); T = np.c_[r*np.cos(a), r*np.sin(a), z]; F, C, B = [], [], [barre((0, 0, -3), (0, 0, H*.62), .22, .17, 7)]; lo, hi = (np.array(v) for v in TEINTES["gris"]); nf = 13 if fin >= 1 else 7
    for v in T:
        m = np.array([v[0]*.42, v[1]*.42, H*.62+(v[2]-H*.62)*.35]); B.append(barre(m, v, .05, .028, 4)) if rng.random() < .8 else None
        if rng.random() < .22: B.append(barre((0, 0, H*.55), m, .12, .07, 5))
        for q in range(rng.integers(4, 7)):
            b = rng.random()*math.tau; el = rng.uniform(-.1, .75); d = np.array([math.cos(b)*math.cos(el), math.sin(b)*math.cos(el), math.sin(el)]); o = v+d*rng.uniform(.35, .62); up = unit(np.array([0, 0, 1.0])+d*.45+rng.normal(0, .12, 3)); x = unit(np.cross(up, [.2, .9, .1])); y = np.cross(up, x); w = np.arange(nf)*math.tau/nf+rng.random(); t = np.cos(w)[:, None]*x+np.sin(w)[:, None]*y-up*.28; t = unit(t); L = rng.uniform(.19, .27); nn = unit(up-t*(t@up)[:, None]); F.append(limbe(o+t*L*1.05, t, nn, np.full(nf, L)*rng.uniform(.85, 1.1, nf), .30 if fin >= 1 else .5, .3)); h = np.clip(rng.normal(.55, .22), 0, 1.1); C.append(np.repeat((lo*(1-h)+hi*h)[None], nf, 0)*rng.uniform(.88, 1.12, (nf, 1)))
    return fini(name, np.concatenate(F), np.concatenate(C), B, ECORCE_CLAIRE)
def palme(rng, base, a, el, Lg, chute, nl, lf, larg, vrille=0.0):
    """une palme : rachis courbé, folioles en deux rangs qui retombent"""
    h = np.array([math.cos(a), math.sin(a), 0]); t = np.linspace(0, 1, nl+1); c = a+vrille*t*t; hh = np.c_[np.cos(c), np.sin(c), np.zeros(nl+1)]; P = base+np.cumsum(np.r_[[np.zeros(3)], (hh[1:]*np.cos(el-chute*t[1:]**1.25)[:, None]+np.array([0, 0, 1.0])*np.sin(el-chute*t[1:]**1.25)[:, None])*Lg/nl], 0); T = unit(np.gradient(P, axis=0)); S = unit(np.cross(T, [0, 0, 1.0])); U = np.cross(S, T); F = []
    w = lf*np.sin(math.pi*np.clip(.10+.86*t, 0, 1))**.62*np.where(t < .14, t/.14, 1)
    for sg in (-1, 1):
        i = np.arange(1, nl+1); L = w[i]*rng.uniform(.86, 1.12, nl); d = unit(S[i]*sg*.80+T[i]*(.42+.55*t[i])[:, None]-U[i]*rng.uniform(.10, .50, nl)[:, None]+rng.normal(0, .06, (nl, 3))); n = unit(U[i]+S[i]*sg*.35); n = unit(n-d*(n*d).sum(-1, keepdims=True)); F.append(limbe(P[i]+d*L[:, None]*.5, d, n, L*.5, larg/lf*1.05, .55))
    r = np.linspace(.035, .010, nl); step = max(1, nl//7); R_ = [barre(P[q], P[min(q+step, nl)], r[q], r[min(q+step, nl-1)], 3) for q in range(0, nl, step)]; return np.concatenate(F), np.concatenate(R_)
def palmier(name, g, H, n=26, Lg=(4.2, 5.2), penche=(0, 0), pal="coco", nl=34, lf=.78, larg=.062, noix=True, seches=3):
    """cocotier ou palmier à huile ; penche : décalage de la tête par rapport au pied (m)"""
    rng = np.random.default_rng(g); top = np.array([penche[0], penche[1], H]); q = np.linspace(0, 1, 6); K = [np.array([penche[0]*u**1.7, penche[1]*u**1.7, H*u-(2 if u == 0 else 0)]) for u in q]; rr = np.interp(q, [0, .12, 1], [.26, .17, .12]); B = [barre(a, b, r1, r2, 7) for a, b, r1, r2 in zip(K, K[1:], rr, rr[1:])]; F, C, RA = [], [], []; lo, hi = (np.array(v) for v in TEINTES[pal])
    for k in range(n):
        u = (k+.5)/n; el = 1.25-1.72*u+rng.normal(0, .10); a = k*2.39996+rng.normal(0, .16); L = rng.uniform(*Lg)*(.72+.42*min(1, u*2.2)); f, r = palme(rng, top+np.array([math.cos(a), math.sin(a), 0])*.12, a, el, L, 1.05+.55*u+rng.normal(0, .12), nl, lf, larg, rng.normal(0, .22)); F.append(f); RA.append(r); h = np.clip(1.02-.75*u+rng.normal(0, .10), .05, 1.1); c = lo*(1-h)+hi*h
        if k >= n-seches: c = np.array((.30, .19, .085))*rng.uniform(.7, 1.1)                # palmes sèches, les plus basses
        elif rng.random() < .10: c = c*.6+JAUNIE*.4
        C.append(np.repeat(c[None], len(f), 0)*rng.uniform(.86, 1.14, (len(f), 1)))
    F, C = np.concatenate(F), np.concatenate(C); RA = np.concatenate(RA); mf, mb = _mats(); B = np.concatenate(B)
    if noix:
        N_ = []
        for k in range(11): a = rng.random()*math.tau; o = top+np.array([math.cos(a)*.30, math.sin(a)*.30, -.25-rng.random()*.3]); N_ += [barre(o+np.array([0, 0, -.13]), o+np.array([0, 0, .02]), .07, .13, 6), barre(o+np.array([0, 0, .02]), o+np.array([0, 0, .14]), .13, .03, 6)]
        N_ = np.concatenate(N_)
    else: N_ = np.zeros((0, 4, 3))
    cb = np.r_[np.repeat([[.23, .20, .165]], len(B), 0), np.repeat([[.13, .15, .035]], len(RA), 0), np.repeat([[.16, .15, .04]], len(N_), 0)]; return maille(name, np.concatenate([F, B, RA, N_]), np.concatenate([C, cb]), np.r_[np.zeros(len(F)), np.ones(len(cb))], (mf, mb))
def mort(name, g, H, R):
    """arbre mort : charpente nue, grise"""
    rng = np.random.default_rng(g); B = []
    def pousse(p, d, L, r, n):
        q = p+d*L; m = p+d*L*.5+rng.normal(0, .06*L, 3); B.extend([barre(p, m, r, r*.85, 6 if n > 2 else 4), barre(m, q, r*.85, r*.66, 6 if n > 2 else 4)])
        if n == 0: return
        for _ in range(rng.integers(2, 4)): pousse(q, unit(d+rng.normal(0, .55, 3)*np.array([1, 1, .55])+np.array([0, 0, .10])), L*rng.uniform(.58, .82), r*.60, n-1)
    pousse(np.array([0, 0, -2.0]), np.array([.03, .02, 1.0]), H*.55, .30, 0)
    for k in range(6): a = k*1.1+rng.random(); pousse(np.array([0, 0, H*(.42+.09*k*.6)]), unit(np.array([math.cos(a), math.sin(a), rng.uniform(.35, 1.0)])), R*.50, .13, 4)
    _, mb = _mats(); B = np.concatenate(B); c = np.array(GRIS)*np.random.default_rng(g).uniform(.8, 1.15, (len(B), 1)); return maille(name, B, c, np.zeros(len(B)), (mb,))
def liseron(name, g, R=1.6, n=900):
    """liseron de plage (Ipomoea) : tiges qui rampent sur le sable, petites feuilles rondes et luisantes"""
    rng = np.random.default_rng(g); k = 26; a = rng.random(k)*math.tau; L = R*rng.uniform(.45, 1.15, k); i = rng.integers(0, k, n); u = rng.random(n)**.8; b = a[i]+.35*np.sin(u*4+i); P = np.c_[np.cos(b)*L[i]*u, np.sin(b)*L[i]*u, rng.uniform(.02, .16, n)*(1.2-u)]+rng.normal(0, .05, (n, 3))*np.array([1, 1, .25]); P[:, 2] = np.abs(P[:, 2])+.02; nn = unit(np.array([0, 0, 1.0])+rng.normal(0, .30, (n, 3))); t = unit(np.cross(nn, rng.normal(size=(n, 3)))); F = limbe(P, t, nn, rng.uniform(.045, .085, n), .85, .1); lo, hi = np.array(TEINTES["liane"][0]), np.array(TEINTES["liane"][1]); h = rng.random((n, 1)); return maille(name, F, lo*(1-h)+hi*h, np.zeros(n), (_mats()[0],))
def plaque(name, g, cote=74.0, pas=8.8):
    """carré de forêt lointaine : une soixantaine de couronnes simplifiées"""
    rng = np.random.default_rng(g); n = int(cote/pas); F, C = [], []; noms = ("okoume", "sombre", "clair", "bleu", "gris", "liane", "roux")
    for i in range(n):
        for j in range(n):
            x, y = (i+.5+rng.normal(0, .26))*cote/n-cote/2, (j+.5+rng.normal(0, .26))*cote/n-cote/2; e = rng.uniform(.78, 1.30)*(1.45 if rng.random() < .04 else 1); q, c, _ = couronne(rng, 5.6*e, 21*(.6+.4*e), noms[rng.choice(7, p=[.30, .22, .15, .14, .07, .08, .04])], .85, 6, 1.5, 3, 1.05, .8, "dome", 0, 7); F.append(q+np.array([x, y, 0])); C.append(c*rng.uniform(.80, 1.22))
    return maille(name, np.concatenate(F), np.concatenate(C), None, (_mats()[0],))
