"""Les autres personnages du film (toujours vus de dos, de loin ou d'en haut ; aucun visage), prêts à poser dans un décor.
personne(nom, loc, rz, lampe=watts ou None, res="4k"|"2k", teinte=(r, v, b)) : il regarde vers +Y quand rz = 0, pieds au sol. Renvoie {"vide", "feu", "lampe", …}
copie(nom, …) : pareil ; les maillages sont partagés (instances), on peut en poser des dizaines. leger=True : maillage allégé et lampe simplifiée, pour les plans lointains."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools")); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from b3d import *
import numpy as np
from bl_dame import flamme, verre_lampe
from bl_gens_noms import GENS
SKINS = os.path.join(LIB, "..", "dl/sysassets/skins"); _m, _col, _dat = {}, {}, {}
PEAUX = {"homme_chemise": ("middleage_african_male", (.50, .43, .40)), "jeune": ("young_african_male", (.72, .62, .56)), "ancien": ("old_african_male", (.46, .40, .38)), "maman": ("middleage_african_female", (.60, .50, .45)), "conseillere": ("young_african_female", (.74, .62, .55)), "etudiante": ("young_african_female", (.56, .47, .43)), "marchande": ("middleage_african_female", (.48, .40, .37)), "conseiller": ("middleage_african_male", (.62, .53, .48))}


# ------------------------------------------------------------------ matières
class _N:
    """petits raccourcis de nœuds"""
    def __init__(s, m): s.m = m; s.nt = m.node_tree; s.p = principled(m); s.L = s.nt.links.new
    def n(s, ty, props=None, **e):
        o = s.nt.nodes.new(ty)
        for k, v in (props or {}).items(): setattr(o, k, v)
        for k, v in e.items(): s.met(o.inputs[int(k[1:]) if k[1:].isdigit() else k.replace("_", " ")], v)
        return o
    def met(s, i, v):
        if isinstance(v, bpy.types.NodeSocket): s.L(v, i)
        else: i.default_value = (*v, 1) if i.type == "RGBA" and len(v) == 3 else v
    def f(s, op, a, b=0., c=None, borne=False):
        o = s.nt.nodes.new("ShaderNodeMath"); o.operation = op; o.use_clamp = borne; s.met(o.inputs[0], a); s.met(o.inputs[1], b)
        if c is not None: s.met(o.inputs[2], c)
        return o.outputs[0]
    def att(s, nom, ty="GEOMETRY"): return s.n("ShaderNodeAttribute", dict(attribute_name=nom, attribute_type=ty))
    def ligne(s, x, w): return s.n("ShaderNodeMapRange", dict(interpolation_type="SMOOTHSTEP"), _0=s.f("ABSOLUTE", x), _1=0., _2=w, _3=1., _4=0.).outputs[0]      # 1 sur la ligne x = 0, 0 à w
    def mel(s, f, a, b, mode="MIX"): o = s.n("ShaderNodeMix", dict(data_type="RGBA", blend_type=mode)); s.met(o.inputs[0], f); s.met(o.inputs[6], a); s.met(o.inputs[7], b); return o.outputs[2]
    def uv(s): o = s.nt.nodes.new("ShaderNodeUVMap"); o.uv_map = "uv"; return o.outputs[0]


def _la(x, liste):
    """vrai si l'objet gardé en mémoire existe encore (une remise à zéro de la scène l'efface)"""
    try: return x is not None and x.name in liste
    except ReferenceError: return False


def _memo(n, f):
    if not _la(_m.get(n), bpy.data.materials): _m[n] = f()
    return _m[n]


def etoffe(nom, couleur, rug=.78, motif=None, taille=.48, raies=None, trame=.35, brillant=.25, duvet=.22, teintable=False, coutures=False, pli_dos=False, fil=None, denim=False, damas=None, brode=None, cote=0., tailleur=False):
    """tissu : couleur unie, imprimé (image) ou rayures ; coutures lues dans les attributs du maillage (bord, emmanchure, empiècement)"""
    def f():
        m = material(nom, couleur, rug, 0, Sheen_Weight=duvet, Sheen_Roughness=.4, Specular_IOR_Level=brillant); q = _N(m); uv = q.uv(); c = None
        if motif: t = q.nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(LIB + "/bl/" + motif, check_existing=True); mp = q.n("ShaderNodeMapping", Vector=uv, Scale=(1 / taille,) * 3); q.L(mp.outputs[0], t.inputs[0]); c = t.outputs[0]
        nz = q.nt.nodes.new("ShaderNodeTexNoise"); q.L(uv, nz.inputs["Vector"]); nz.inputs["Scale"].default_value = 60; nz.inputs["Detail"].default_value = 4; h = q.f("MULTIPLY", nz.outputs[0], trame); se = q.nt.nodes.new("ShaderNodeSeparateXYZ"); q.L(uv, se.inputs[0]); u, v = se.outputs[0], se.outputs[1]
        if raies:                                                                    # (pas, largeur, couleur, croisé)
            pas, lg, c2, cr = raies; k = q.ligne(q.f("SUBTRACT", q.f("FRACT", q.f("DIVIDE", u, pas)), .5), lg / pas)
            if cr: k = q.f("MAXIMUM", k, q.f("MULTIPLY", q.ligne(q.f("SUBTRACT", q.f("FRACT", q.f("DIVIDE", v, pas)), .5), lg / pas), .8))
            c = q.mel(k, c or couleur, c2)
        if denim:                                                                    # délavage et chaîne du denim
            g = q.nt.nodes.new("ShaderNodeTexNoise"); q.L(uv, g.inputs["Vector"]); g.inputs["Scale"].default_value = 5; g.inputs["Detail"].default_value = 6; g2 = q.nt.nodes.new("ShaderNodeTexNoise"); mp = q.n("ShaderNodeMapping", Vector=uv, Scale=(900., 60., 1.)); q.L(mp.outputs[0], g2.inputs["Vector"]); g2.inputs["Scale"].default_value = 1; c = q.mel(q.f("MULTIPLY_ADD", g.outputs[0], .8, -.12, True), couleur, tuple(x * 1.7 + .012 for x in couleur)); c = q.mel(q.f("MULTIPLY", g2.outputs[0], .22), c, (.26, .32, .40))
        if damas:                                                                    # bazin : dessin ton sur ton, visible par le brillant
            t = q.nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(LIB + "/bl/" + damas, check_existing=True); t.image.colorspace_settings.name = "Non-Color"; mp = q.n("ShaderNodeMapping", Vector=uv, Scale=(1 / taille,) * 3); q.L(mp.outputs[0], t.inputs[0]); q.L(q.f("MULTIPLY_ADD", t.outputs[0], -.30, rug), q.p.inputs["Roughness"]); c = q.mel(q.f("MULTIPLY", t.outputs[0], .5), c or couleur, tuple(min(1, x * 1.12) for x in couleur))
        if c is None: c = q.mel(q.f("MULTIPLY_ADD", nz.outputs[0], .5, -.05, True), couleur, tuple(x * .86 for x in couleur))
        if brode:                                                                    # broderie autour de l'encolure : filets, chaînette, dents arrondies
            e = q.att("enc").outputs["Fac"]; on = q.f("SINE", q.f("MULTIPLY", u, 340.)); k = q.ligne(q.f("SUBTRACT", e, .015), .0016)
            for z_, w_ in ((.021, .0010), (.047, .0010), (.052, .0016)): k = q.f("MAXIMUM", k, q.ligne(q.f("SUBTRACT", e, z_), w_))
            k = q.f("MAXIMUM", k, q.ligne(q.f("SUBTRACT", e, q.f("MULTIPLY_ADD", on, .0085, .034)), .0022)); k = q.f("MAXIMUM", k, q.ligne(q.f("SUBTRACT", e, q.f("MULTIPLY_ADD", on, -.0085, .034)), .0022)); k = q.f("MULTIPLY", k, q.f("LESS_THAN", e, .06)); c = q.mel(k, c or couleur, brode); h = q.f("MULTIPLY_ADD", k, .8, h)
        if cote: k = q.f("SINE", q.f("MULTIPLY", u, math.tau / cote)); h = q.f("MULTIPLY_ADD", k, .45, h)                                    # bord-côte
        rel = []                                                                     # relief des coutures, en mètres
        if coutures or fil:
            bo, dem, emp = q.att("bo").outputs["Fac"], q.att("dem").outputs["Fac"], q.att("emp").outputs["Fac"]; buste = q.f("LESS_THAN", dem, 0.)
            L = [(q.ligne(q.f("SUBTRACT", bo, .020), .0022), 1.)]
            if tailleur: L += [(q.ligne(dem, .0026), 1.2)] + [(q.f("MULTIPLY", q.ligne(x, .0024), buste), 1.1) for x in (u, q.f("SUBTRACT", q.f("ABSOLUTE", u), .098))]                         # veste : milieu du dos et découpes
            elif coutures: L += [(q.ligne(dem, .0030), 1.4), (q.f("MULTIPLY", q.ligne(emp, .0030), buste), 1.2), (q.f("MULTIPLY", q.ligne(q.f("SUBTRACT", q.f("ABSOLUTE", u), .275), .0028), buste), 1.)]
            if pli_dos: L += [(q.f("MULTIPLY", q.f("MULTIPLY", q.ligne(q.f("SUBTRACT", q.f("ABSOLUTE", u), .019), .0035), buste), q.n("ShaderNodeMapRange", _0=emp, _1=-.34, _2=-.004, _3=.0, _4=1.).outputs[0]), 1.3)]
            for x, w in L: rel.append(q.f("MULTIPLY", x, -w * 1.1))
            som = rel[0]
            for x in rel[1:]: som = q.f("ADD", som, x)
            if fil: c = q.mel(q.f("MULTIPLY", q.f("MULTIPLY", som, -1.), .9, None, True), c, fil)
            else: c = q.mel(q.f("MULTIPLY", som, -.40, None, True), c, (.42, .42, .42), "MULTIPLY")
            h = q.f("ADD", h, som)
        if teintable: a = q.att("teinte", "INSTANCER"); c = q.mel(1., c, q.mel(a.outputs["Alpha"], (1, 1, 1), a.outputs["Color"]), "MULTIPLY")
        q.met(q.p.inputs["Base Color"], c); b = q.nt.nodes.new("ShaderNodeBump"); b.inputs["Strength"].default_value = .55; b.inputs["Distance"].default_value = .0015; q.L(h, b.inputs["Height"]); q.L(b.outputs[0], q.p.inputs["Normal"]); return m
    return _memo(nom, f)


def peau(nom):
    """peau foncée ; visage sans dessin (couleur unie), cuir chevelu assombri"""
    def f():
        type_, t_ = PEAUX.get(nom, PEAUX["conseiller"]); d = type_; d = os.path.join(SKINS, d); im = next(x for x in sorted(os.listdir(d)) if x.endswith("diffuse.png")); m = material("peau_" + nom, (1, 1, 1), .47, 0, Subsurface_Weight=.10, Subsurface_Scale=.004, Specular_IOR_Level=.42); q = _N(m); t = q.nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(d, im), check_existing=True); q.L(q.uv(), t.inputs[0]); q.p.inputs["Subsurface Radius"].default_value = (1, .35, .18)
        moy = {"young_african_female": (.20, .098, .058), "young_african_male": (.19, .092, .055), "middleage_african_male": (.17, .083, .050), "middleage_african_female": (.18, .088, .052), "old_african_male": (.17, .083, .050)}[type_]; c = q.mel(q.att("visage").outputs["Fac"], t.outputs[0], moy); c = q.mel(1., c, t_, "MULTIPLY"); c = q.mel(q.f("MULTIPLY", q.att("cheveux").outputs["Fac"], .85), c, (.012, .010, .009)); q.met(q.p.inputs["Base Color"], c)
        tc = q.nt.nodes.new("ShaderNodeTexCoord"); w = q.nt.nodes.new("ShaderNodeTexVoronoi"); w.inputs["Scale"].default_value = 900; q.L(tc.outputs["Object"], w.inputs["Vector"]); b = q.nt.nodes.new("ShaderNodeBump"); b.inputs["Strength"].default_value = .18; b.inputs["Distance"].default_value = .0006; q.L(w.outputs[0], b.inputs["Height"]); q.L(b.outputs[0], q.p.inputs["Normal"]); return m
    return _memo("peau_" + nom, f)


def cuir(nom, couleur, rug=.42): return _memo(nom, lambda: material(nom, couleur, rug, 0, Coat_Weight=.15, Coat_Roughness=.3))


def toque_brodee():
    """toque du même bazin : galons et losanges brodés sur le bandeau"""
    def f():
        coul, fil = (.66, .62, .53), (.36, .22, .07); m = material("toque", coul, .62, 0, Sheen_Weight=.2, Specular_IOR_Level=.3); q = _N(m); uv = q.uv(); se = q.nt.nodes.new("ShaderNodeSeparateXYZ"); q.L(uv, se.inputs[0]); u, v = se.outputs[0], se.outputs[1]; tri = q.f("MULTIPLY", q.f("ABSOLUTE", q.f("SUBTRACT", q.f("FRACT", q.f("DIVIDE", u, .02890)), .5)), .0289 * 1.25); k = q.ligne(q.f("SUBTRACT", v, .012), .0018)
        for z_ in (.017, .058, .063): k = q.f("MAXIMUM", k, q.ligne(q.f("SUBTRACT", v, z_), .0014))
        k = q.f("MAXIMUM", k, q.f("MULTIPLY", q.ligne(q.f("SUBTRACT", q.f("ABSOLUTE", q.f("SUBTRACT", v, .0375)), tri), .0020), q.f("LESS_THAN", q.f("ABSOLUTE", q.f("SUBTRACT", v, .0375)), .0185))); k = q.f("MAXIMUM", k, q.f("MULTIPLY", q.ligne(q.f("SUBTRACT", q.f("ABSOLUTE", q.f("SUBTRACT", v, .0375)), q.f("SUBTRACT", tri, .0065)), .0016), q.f("LESS_THAN", q.f("ABSOLUTE", q.f("SUBTRACT", v, .0375)), .0185))); q.met(q.p.inputs["Base Color"], q.mel(k, coul, fil)); nz = q.nt.nodes.new("ShaderNodeTexNoise"); q.L(uv, nz.inputs["Vector"]); nz.inputs["Scale"].default_value = 140; b = q.nt.nodes.new("ShaderNodeBump"); b.inputs["Strength"].default_value = .6; b.inputs["Distance"].default_value = .0015; q.L(q.f("MULTIPLY_ADD", k, .8, q.f("MULTIPLY", nz.outputs[0], .4)), b.inputs["Height"]); q.L(b.outputs[0], q.p.inputs["Normal"]); return m
    return _memo("toque", f)


def chevelure(nom, pas=.0009, natte=False):
    """cheveux coiffés : mèches le long de la coiffure (chignon) ou brins croisés (tresses)"""
    def f():
        m = material(nom, (.014, .011, .010), .52, 0, Specular_IOR_Level=.38, Anisotropic=.5); q = _N(m); uv = q.uv(); w = q.nt.nodes.new("ShaderNodeTexNoise"); mp = q.n("ShaderNodeMapping", Vector=uv, Scale=(6., 9., 1.) if natte else (420., 7., 1.)); q.L(mp.outputs[0], w.inputs["Vector"]); w.inputs["Scale"].default_value = 1.; w.inputs["Detail"].default_value = 3; h = w.outputs[0]
        if natte: se = q.nt.nodes.new("ShaderNodeSeparateXYZ"); q.L(uv, se.inputs[0]); a, v = se.outputs[0], q.f("MULTIPLY", se.outputs[1], 1 / .0115); h = q.f("ADD", q.f("MULTIPLY", h, .3), q.f("ABSOLUTE", q.f("SINE", q.f("MULTIPLY", q.f("ADD", v, q.f("ABSOLUTE", q.f("SUBTRACT", q.f("FRACT", q.f("MULTIPLY", a, 2.)), .5))), math.pi))))
        q.met(q.p.inputs["Base Color"], q.mel(h, (.006, .005, .005), (.030, .024, .021))); b = q.nt.nodes.new("ShaderNodeBump"); b.inputs["Strength"].default_value = .8; b.inputs["Distance"].default_value = .0014; q.L(h, b.inputs["Height"]); q.L(b.outputs[0], q.p.inputs["Normal"]); return m
    return _memo(nom, f)


def simple(nom, couleur, rug=.5, metal=0., bruit=0., ech=300., **k):
    def f():
        m = material(nom, couleur, rug, metal, **k); q = _N(m)
        if bruit: tc = q.nt.nodes.new("ShaderNodeTexCoord"); w = q.nt.nodes.new("ShaderNodeTexNoise"); q.L(tc.outputs["Object"], w.inputs["Vector"]); w.inputs["Scale"].default_value = ech; w.inputs["Detail"].default_value = 3; b = q.nt.nodes.new("ShaderNodeBump"); b.inputs["Strength"].default_value = bruit; b.inputs["Distance"].default_value = .001; q.L(w.outputs[0], b.inputs["Height"]); q.L(b.outputs[0], q.p.inputs["Normal"]); q.met(q.p.inputs["Base Color"], q.mel(q.f("MULTIPLY", w.outputs[0], .7), couleur, tuple(x * .55 for x in couleur)))
        return m
    return _memo(nom, f)


def basket():
    """chaussure de toile unie, semelle de caoutchouc clair"""
    def f():
        m = material("basket", (.05, .055, .065), .8, 0, Sheen_Weight=.15); q = _N(m); tc = q.nt.nodes.new("ShaderNodeTexCoord"); se = q.nt.nodes.new("ShaderNodeSeparateXYZ"); q.L(tc.outputs["Object"], se.inputs[0]); k = q.n("ShaderNodeMapRange", _0=se.outputs[2], _1=.0245, _2=.0265, _3=1., _4=0.).outputs[0]; f_ = q.ligne(q.f("SUBTRACT", se.outputs[2], .012), .0016); w = q.nt.nodes.new("ShaderNodeTexNoise"); q.L(tc.outputs["Object"], w.inputs["Vector"]); w.inputs["Scale"].default_value = 700; q.met(q.p.inputs["Base Color"], q.mel(k, (.05, .055, .065), q.mel(f_, (.55, .53, .48), (.20, .19, .17)))); b = q.nt.nodes.new("ShaderNodeBump"); b.inputs["Strength"].default_value = .35; b.inputs["Distance"].default_value = .001; q.L(q.f("MULTIPLY_ADD", k, 2., w.outputs[0]), b.inputs["Height"]); q.L(b.outputs[0], q.p.inputs["Normal"]); return m
    return _memo("basket", f)


def costume(nom, source, sombre=(.0135, .0140, .0160), clair=(.0300, .0310, .0350)):
    """étoffes du costume de lib/human/homme.blend, reteintes en gris anthracite"""
    def f():
        with bpy.data.libraries.load(LIB + "/human/homme.blend") as (s, d): d.materials = [source]
        m = d.materials[0]; m.name = nom
        for x in m.node_tree.nodes:
            if x.type == "UVMAP": x.uv_map = "uv"
            if x.type == "VALTORGB" and max(x.color_ramp.elements[-1].color[:3]) < .2: x.color_ramp.elements[0].color = (*sombre, 1); x.color_ramp.elements[-1].color = (*clair, 1)
        return m
    return _memo(nom, f)


RAIE = (.0125, .0016, (.24, .33, .46), False); CREME, BLANC, MOUTARDE, MARINE = (.66, .62, .53), (.70, .68, .63), (.52, .29, .055), (.020, .030, .058)
MATIERES = {
    "chemise": lambda n: etoffe("chemise", (.62, .66, .70), .76, raies=RAIE, teintable=True, coutures=True, pli_dos=True), "chemise_col": lambda n: etoffe("chemise_col", (.62, .66, .70), .76, raies=RAIE, teintable=True),
    "toile_sombre": lambda n: etoffe("toile_sombre", (.040, .038, .042), .82, fil=(.030, .028, .032)), "toile_noire": lambda n: etoffe("toile_noire", (.012, .012, .014), .9), "chaussette_claire": lambda n: etoffe("chaussette_claire", (.45, .45, .44), .9),
    "jean": lambda n: etoffe("jean", (.045, .085, .170), .80, denim=True, fil=(.42, .25, .08)), "maille": lambda n: etoffe("maille", MOUTARDE, .88, trame=.22, duvet=.35, teintable=True, coutures=True), "maille_col": lambda n: etoffe("maille_col", MOUTARDE, .88, duvet=.35, teintable=True, cote=.0032),
    "bazin": lambda n: etoffe("bazin", CREME, .52, trame=.18, brillant=.42, duvet=.10, damas="bazin.png", brode=(.38, .23, .07), coutures=True, teintable=True), "bazin_bord": lambda n: etoffe("bazin_bord", (.38, .23, .07), .6, trame=.5, cote=.004), "toque": lambda n: toque_brodee(),
    "pagne_vert": lambda n: etoffe("pagne_vert", (1, 1, 1), .74, motif="pagne_vert.png", taille=.42, coutures=True), "pagne_vert_bord": lambda n: etoffe("pagne_vert_bord", (.50, .28, .05), .74), "foulard_ocre": lambda n: etoffe("foulard_ocre", (.52, .25, .035), .60, brillant=.38, duvet=.15, damas="bazin.png", taille=.22),
    "pagne_bleu": lambda n: etoffe("pagne_bleu", (1, 1, 1), .74, motif="pagne_bleu.png", taille=.27, coutures=False), "chemisier": lambda n: etoffe("chemisier", BLANC, .70, trame=.22, coutures=True, teintable=True), "chemisier_col": lambda n: etoffe("chemisier_col", BLANC, .70, trame=.22, teintable=True),
    "pagne_violet": lambda n: etoffe("pagne_violet", (1, 1, 1), .74, motif="pagne_violet.png", taille=.34, coutures=False), "pagne_violet_bord": lambda n: etoffe("pagne_violet_bord", (.80, .70, .52), .74),
    "tailleur": lambda n: etoffe("tailleur", (.034, .040, .062), .80, trame=.16, brillant=.22, duvet=.12), "veste": lambda n: etoffe("veste", (.034, .040, .062), .80, trame=.16, brillant=.22, duvet=.12, coutures=True, tailleur=True), "blouse": lambda n: etoffe("blouse", (.72, .71, .68), .6, trame=.15),
    "tresses": lambda n: chevelure("tresses", natte=True), "cheveux_tires": lambda n: chevelure("cheveux_tires"),
    "sac": lambda n: simple("sac", MARINE, .72, 0., .5, 700., Sheen_Weight=.1), "sangle": lambda n: etoffe("sangle", (.026, .036, .066), .8, cote=.0022), "zip": lambda n: simple("zip", (.012, .012, .014), .45), "basket": lambda n: basket(),
    "vannerie": lambda n: simple("vannerie", (.42, .26, .11), .62, 0., .6, 260.), "orange": lambda n: simple("orange", (.72, .24, .03), .42, 0., .35, 620., Subsurface_Weight=.12), "dossier": lambda n: simple("dossier", (.12, .045, .025), .45, 0., .3, 900.), "or": lambda n: simple("or_gens", (.95, .62, .22), .22, 1.),
    "costume": lambda n: costume("costume", "H_Laine"), "costume_pantalon": lambda n: costume("costume_pantalon", "H_Laine_pantalon"), "costume_col": lambda n: costume("costume_col", "H_Laine_col", (.0150, .0155, .0178), (.0330, .0340, .0385)), "coton": lambda n: costume("coton", "H_Coton"), "doublure": lambda n: _memo("doublure", lambda: material("doublure", (.012, .012, .015), .5)),
    "cuir_noir": lambda n: cuir("cuir_noir", (.016, .013, .012), .36), "cuir_brun": lambda n: cuir("cuir_brun", (.10, .045, .02), .48), "peau": peau,
}


# ------------------------------------------------------------------ cheveux ras : de vraies fibres très courtes
def _cheveux(nom, V, F, dens, n, long, gris=0., graine=3, m=5):
    """fibres crépues de quelques millimètres sur le cuir chevelu (dens : 0 à 1 par sommet)"""
    g = np.random.default_rng(graine); T = np.concatenate([F[:, [0, 1, 2]], F[:, [0, 2, 3]]]); T = T[(T[:, 0] != T[:, 2]) & (T[:, 1] != T[:, 2])]; N = np.zeros_like(V); no = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
    for j in range(3): np.add.at(N, T[:, j], no)
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12); ai = np.linalg.norm(no, axis=1) * dens[T].mean(1); t = g.choice(len(T), n, p=ai / ai.sum()); a, b = g.random((2, n)); k = a + b > 1; a[k], b[k] = 1 - a[k], 1 - b[k]; w = np.stack([1 - a - b, a, b], 1)[..., None]; P = (V[T[t]] * w).sum(1); nn = (N[T[t]] * w).sum(1); nn /= np.linalg.norm(nn, axis=1, keepdims=True); d = (dens[T[t]] * w[..., 0]).sum(1); ok = d > g.uniform(.10, .65, n); P, nn, d = P[ok], nn[ok], d[ok]; n = len(P)
    L = long * (.35 + .65 * np.clip(d, 0, 1)) * g.uniform(.7, 1.25, n); e1 = np.cross(nn, g.normal(size=(n, 3))); e1 /= np.maximum(np.linalg.norm(e1, axis=1, keepdims=True), 1e-9); e2 = np.cross(nn, e1); ph = g.uniform(0, 6.3, n); tour = g.uniform(4, 8, n); rc = g.uniform(.0005, .0011, n); Q = []
    for i in range(m): s = i / (m - 1); Q.append(P - nn * .0003 + nn * (L * s * .85)[:, None] + (e1 * np.cos(ph + tour * s)[:, None] + e2 * np.sin(ph + tour * s)[:, None]) * (rc * min(1, s * 3))[:, None] + e1 * (L * .35 * s * s)[:, None])
    c = bpy.data.hair_curves.new("cheveux_" + nom); c.add_curves([m] * n); c.set_types(type="POLY") if hasattr(c, "set_types") else None; c.attributes["position"].data.foreach_set("vector", np.stack(Q, 1).astype(np.float32).ravel()); ray = np.repeat(.000075 * g.uniform(.8, 1.3, n), m) * np.tile(np.linspace(1, .6, m), n); (c.attributes.get("radius") or c.attributes.new("radius", "FLOAT", "POINT")).data.foreach_set("value", ray.astype(np.float32))
    gr = g.random(n) < gris; te = np.where(gr[:, None], np.array([.42, .41, .40]) * g.uniform(.6, 1.1, (n, 1)), np.array([.020, .016, .014]) * g.uniform(.6, 1.6, (n, 1))); c.attributes.new("teinte_poil", "FLOAT_COLOR", "CURVE").data.foreach_set("color", np.c_[te, np.ones(n)].astype(np.float32).ravel())
    def mt():
        m_ = bpy.data.materials.new("poil"); m_.use_nodes = True; nt = m_.node_tree; nt.nodes.clear(); h = nt.nodes.new("ShaderNodeBsdfHairPrincipled"); at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = "teinte_poil"; o = nt.nodes.new("ShaderNodeOutputMaterial"); h.parametrization = "COLOR"; nt.links.new(at.outputs["Color"], h.inputs["Color"]); h.inputs["Roughness"].default_value, h.inputs["Radial Roughness"].default_value = .45, .6; nt.links.new(h.outputs[0], o.inputs[0]); return m_
    c.materials.append(_memo("poil", mt)); return bpy.data.objects.new("cheveux_" + nom, c)


CHEVEUX = {"homme_chemise": (42000, .0050, .10), "jeune": (46000, .0065, 0.), "ancien": (30000, .0045, .80), "conseiller": (42000, .0045, .22)}


# ------------------------------------------------------------------ pièces → collection partagée
def donnees(nom):
    if nom not in _dat: _dat[nom] = dict(np.load(LIB + "/bl/gens_%s.npz" % nom, allow_pickle=False))
    return _dat[nom]


ACCESSOIRES = {"col_veste", "col_chemise", "boucles", "brides", "sac_zip", "sac_sangles", "oranges", "panier", "dossier", "boutons", "tresses", "lien", "corps"}


def _dessous(D, loin=.045, rentre=.009, anneaux=3, doublure=False):
    """ce qui est caché sous un autre vêtement est retiré, et ce qui passe juste dessous est rentré de quelques millimètres : sans cela le dessous perce le tissu par endroits. → {pièce: (sommets, faces gardées)}"""
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector
    P, R = {}, {}
    for q in D["noms"].tolist():
        V, F = D[q + "/v"].astype(float), D[q + "/f"]; n = np.cross(V[F[:, 2]] - V[F[:, 0]], V[F[:, 3]] - V[F[:, 1]]); c = V[F].mean(1); s = 1. if ((c - c.mean(0)) * n).sum() > 0 else -1.; N = np.zeros_like(V)
        for j in range(4): np.add.at(N, F[:, j], n * s)
        P[q] = (V, F, N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12), s, BVHTree.FromPolygons(V.tolist(), [tuple(dict.fromkeys(f)) for f in F.tolist()]) if q not in ACCESSOIRES else None, V.min(0) - loin, V.max(0) + loin)
    for q, (V, F, N, s, _, _, _) in P.items():
        if q in ACCESSOIRES and q != "corps": continue
        if q == "veste" and q + "/mi" in D:                                              # veste doublée : on ne la déplace pas, la doublure (tournée vers le corps) ressortirait à travers l'étoffe ; de loin, on retire seulement cette doublure
            if not doublure: R[q] = (V, D[q + "/mi"] == 0)
            continue
        cache = np.zeros(len(V), bool)
        for b, (_, _, _, sb, T, m0, m1) in P.items():
            if T is None or b == q or b.startswith("semelle"): continue
            for i in np.nonzero(((V > m0) & (V < m1)).all(1) & ~cache)[0]:
                d = Vector(N[i]); o = Vector(V[i]) + d * .0004; reste = loin
                for _k in range(4):                                                  # sort-on de l'autre vêtement par l'intérieur ?
                    h, nh, _f, l = T.ray_cast(o, d, reste)
                    if h is None: break
                    if nh.dot(d) * sb > .15: cache[i] = True; break
                    reste -= l + .0004; o = h + d * .0004
                    if reste <= 0: break
        w = cache.astype(float); prof = cache.copy()
        for _k in range(anneaux): f = prof[F].all(1); g = np.ones(len(V), bool); g[F[~f].ravel()] = False; prof &= g
        R[q] = (V - N * (rentre * w)[:, None], ~prof[F].all(1))
    return R


def _objet(D, q, mat, sous, ep, leger, dessous=None, moyen=False):
    V, F = D[q + "/v"], D[q + "/f"]; garde = None
    if dessous and q in dessous: V, garde = dessous[q]; V = V.astype(np.float32); D = {x: (D[x][garde] if x in (q + "/f", q + "/uv", q + "/mi") else D[x]) for x in D if x.startswith(q + "/")}; F = D[q + "/f"]
    tri = F[:, 3] == F[:, 2]; me = bpy.data.meshes.new(q); nl = np.where(tri, 3, 4); me.vertices.add(len(V)); me.vertices.foreach_set("co", V.ravel()); k = np.ones((len(F), 4), bool); k[:, 3] = ~tri; me.loops.add(int(nl.sum())); me.loops.foreach_set("vertex_index", F[k].astype(np.int32)); me.polygons.add(len(F)); me.polygons.foreach_set("loop_start", np.r_[0, np.cumsum(nl)[:-1]].astype(np.int32)); me.update(calc_edges=True); me.validate(); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    if q + "/uv" in D and len(me.loops) == int(nl.sum()): me.uv_layers.new(name="uv").data.foreach_set("uv", D[q + "/uv"][k].ravel())
    for a in [x for x in D if x.startswith(q + "/a_")]:
        b = D[a]; at = me.attributes.new(a[len(q) + 3:], "FLOAT_VECTOR" if b.ndim == 2 else "FLOAT", "POINT"); at.data.foreach_set("vector" if b.ndim == 2 else "value", b.ravel())
    for x in mat: me.materials.append(x)
    if q + "/mi" in D and len(me.polygons) == len(D[q + "/mi"]): me.polygons.foreach_set("material_index", D[q + "/mi"])
    o = bpy.data.objects.new(q, me)
    if leger: d = o.modifiers.new("allege", "DECIMATE"); nt = 2 * len(F) - int(tri.sum()); d.ratio = min(1., max(.02, {"corps": 2800, "tresses": 4000, "panier": 4200, "col_veste": 5000, "col_chemise": 5000, "veste": 3600}.get(q, 2200 if len(F) > 1500 else 500) / nt))
    else:
        if sous and not (moyen and len(V) > 2500): s = o.modifiers.new("s", "SUBSURF"); s.levels = s.render_levels = int(sous)
        if ep: s = o.modifiers.new("ep", "SOLIDIFY"); s.thickness = float(ep); s.offset = 1
    return o


def _personnage(nom, leger=False, moyen=False):
    """collection (hors de la scène) du personnage, origine entre les pieds, regard vers -Y, sol à z = 0 ; construite une seule fois"""
    cle = (nom, leger, moyen and not leger)
    if _la(_col.get(cle), bpy.data.collections): return _col[cle]
    D = donnees(nom); c = bpy.data.collections.new("gens_%s%s" % (nom, "_leger" if leger else ""))
    des = _dessous(D) if leger else _dessous(D, rentre=.005, doublure=True) if moyen else None          # la version complète garde toutes ses pièces telles quelles
    for q, mt, so, ep in zip(D["noms"], D["matieres"], D["sous"], D["ep"]):
        if des and str(q) in des and des[str(q)][1].sum() < 12: continue                 # pièce entièrement cachée
        c.objects.link(_objet(D, str(q), [MATIERES[x](nom) for x in str(mt).split("|")], so, ep, leger, des, moyen))
    if nom in CHEVEUX and not leger: n, l, gr = CHEVEUX[nom]; c.objects.link(_cheveux(nom, D["corps/v"].astype(np.float64), D["corps/f"], D["corps/a_cheveux"], n // 2 if moyen else n, l, gr))
    _col[cle] = c; return c


def _lampe(res="4k", leger=False, eclat=45.):
    """collection partagée de la lampe tempête (Poly Haven, CC0) allumée ; leger : 300 facettes et sans texture"""
    cle = ("lampe", res, leger, round(eclat, 1))
    if _la(_col.get(cle), bpy.data.collections): return _col[cle]
    c = bpy.data.collections.new("lampe_%s%s" % (res, "_legere" if leger else "")); s = bpy.context.scene.collection
    if leger:
        lai = _memo("laiton_loin", lambda: material("laiton_loin", (.10, .075, .045), .42, .8)); em = _memo("verre_loin", _verre_loin); n = 12; a = np.arange(n) / n * math.tau; tour = lambda P: ([(r * math.cos(t), r * math.sin(t), z) for r, z in P for t in a], [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(P) - 1) for j in range(n)])
        for nm, P, mt in (("pied", [(.001, .001), (.049, .001), (.049, .012), (.036, .036), (.020, .044), (.026, .062), (.001, .063)], lai), ("verre", [(.027, .063), (.035, .090), (.033, .112), (.027, .129)], em), ("chapeau", [(.001, .129), (.030, .130), (.035, .150), (.034, .186), (.026, .206), (.012, .214), (.001, .216)], lai)): o = mesh(nm, *tour(P), mt, True); s.objects.unlink(o); c.objects.link(o)
        for sg in (1, -1): o = box("montant", (.007, .007, .135), (sg * .056, 0, .105), lai); s.objects.unlink(o); c.objects.link(o)
        t = np.linspace(-.08, math.pi + .08, 13); V = []; Fs = []
        for i, q in enumerate(t):
            for w in range(4): b = w / 4 * math.tau; rr = .0014 * math.cos(b); V.append(((.044 + rr) * math.cos(q) * (1 if .2 < q < 2.9 else 1.2), .0014 * math.sin(b), .249 + (.0445 + rr) * math.sin(q) if .2 < q < 2.9 else .176))
        for i in range(len(t) - 1):
            for w in range(4): Fs.append((i * 4 + w, i * 4 + (w + 1) % 4, (i + 1) * 4 + (w + 1) % 4, (i + 1) * 4 + w))
        o = mesh("anse", V, Fs, lai, True); s.objects.unlink(o); c.objects.link(o)
    else:
        for o in ph_model("Lantern_01", res).values():
            if "glass" in o.name: o.data.materials[0] = verre_lampe()
            c.objects.link(o)
        f = flamme(eclat); s.objects.unlink(f); f.location = (0, 0, .0775); c.objects.link(f)
    _col[cle] = c; return c


def _verre_loin():
    """verre de lampe vu de loin : lueur chaude au milieu, sans calcul de réfraction"""
    m = bpy.data.materials.new("verre_loin"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); e = nt.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = (1, .56, .20, 1); e.inputs[1].default_value = 9.; t = nt.nodes.new("ShaderNodeBsdfTransparent"); x = nt.nodes.new("ShaderNodeMixShader"); lp = nt.nodes.new("ShaderNodeLightPath"); o = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(lp.outputs["Is Camera Ray"], x.inputs[0]); nt.links.new(t.outputs[0], x.inputs[1]); nt.links.new(e.outputs[0], x.inputs[2]); nt.links.new(x.outputs[0], o.inputs[0]); return m


def personne(nom, loc=(0, 0, 0), rz=0., lampe=9., res="4k", teinte=None, leger=False, eclat=45., ech=1.):
    """pose un personnage ; tous ceux du même nom partagent leurs maillages. res="2k" : vêtements sans subdivision et lampe en 2k, deux à trois fois moins lourd, même silhouette. teinte : multiplie la couleur du vêtement principal de cet exemplaire seulement"""
    D = donnees(nom); e = instance(_personnage(nom, leger, res != "4k"), (loc[0], loc[1], loc[2] - float(D["sol"]) * ech), rz + math.pi, ech, "gens_" + nom); e["teinte"] = [float(x) for x in (teinte or (1, 1, 1))]; R = {"vide": e, "D": D, "nom": nom}
    if lampe and "poing" in D:                                                       # lampe=0 ou None : pas de lampe du tout
        g, a = D["poing"], float(D["axe"]); l = instance(_lampe(res, leger, eclat), (float(g[0]), float(g[1]), float(g[2]) - .2905), a, 1., "lampe"); l.parent = e; d = bpy.data.lights.new("feu", "POINT"); d.energy, d.color, d.shadow_soft_size = lampe, (1.0, .60, .26), .006 if not leger else .02; q = link(bpy.data.objects.new("feu", d)); q.location = (0, 0, .090); q.parent = l; R["lampe"], R["feu"] = l, q
    return R


def copie(nom, loc=(0, 0, 0), rz=0., lampe=9., leger=True, **k):
    """comme personne(), réglée pour les foules : maillage allégé et lampe simplifiée par défaut"""
    return personne(nom, loc, rz, lampe, leger=leger, **k)
