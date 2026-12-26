"""bf_passe.py : l'entrée du port, la nuit (plans A05 et A07). Deux musoirs, un cordon de flotteurs rouges, un mât à trois feux, le grand panneau bleu, la capitainerie qui veille, des bateaux pilotes sans nom.
Repère de la passe, en mètres : l'origine est à la surface de l'eau, là où la caméra de A05 s'arrête ; y vers l'intérieur du port, x vers la droite (la terre), z en haut. En entrant : feu ROUGE à gauche, feu VERT à droite.

Sans Blender (finition) :   from bf_passe import FEU, SIGNAUX, LANTERNES, chaine, flotteurs, houle, P_PANNEAU, P_FACADE
    flotteurs(t, ouverture)          → positions (n, 3), directions (n, 3) des flotteurs à l'instant t (s) ; ouverture 0 = passe fermée, 1 = grande ouverte (deux moitiés rangées le long des jetées)
    LANTERNES(t, ouverture)          → (n, 3) petites lampes rouges posées sur les flotteurs
    feu(k)                           → couleur d'un feu du mât : 0 rouge, .5 éteint, 1 vert (jamais d'orange)
Avec Blender :
    jetees() ; tour_feu("g") ; tour_feu("d")      jetées en enrochement, musoirs de béton, tours des deux feux
    F = Cordon() ; F.place(t, ouverture)          les vrais flotteurs sur leur câble (à appeler dans animate) ; F.objets : à donner à run()
    signaux()                                     mât à trois feux (verres neutres : la couleur vient de la finition et de signaux()["lampes"])
    colore(S, k)                                  couleur des trois feux ; à appeler dans un gestionnaire frame_change_post (run() ne pose pas de clé sur une couleur)
    panneau() ; capitainerie() ; bateaux() ; colline() ; reverberes()
    bloc(...) tronçon de quai ou de jetée en béton coffré le long d'un axe courbe ; tambour(...) fût rond coffré ; bouee(lieu, rz) bouée couronne
Les lampes ont visible_glossy = False : leurs reflets sur l'eau et leurs points se font en finition (bf_reflets.py)."""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import bf_commun as K
import bf_vagues as V
# ---------------------------------------------------------------- couleurs des feux (linéaires) : francs, un peu profonds, pour que la courbe ne les lave pas
ROUGE, VERT = np.array((1.0, .022, .010)), np.array((.010, 1.0, .30)); TIEDE = np.array((1.0, .77, .50))                 # lampes du panneau : un peu moins chaudes, pour que le bleu du logo reste ce bleu
def feu(k, rouge=1.0, vert=1.0):
    """couleur d'un feu du mât : 0 rouge, .5 éteint, 1 vert ; une lampe s'éteint, puis l'autre s'allume, jamais d'orange entre les deux"""
    return ROUGE * rouge * float(np.clip(1 - 2 * k, 0, 1)) + VERT * vert * float(np.clip(2 * k - 1, 0, 1))
# ---------------------------------------------------------------- implantation
MUSOIRS = {"g": np.array((-1.2, 37.0)), "d": np.array((17.0, 37.0))}; R_M, Z_M = 2.5, 2.30        # centre, rayon, altitude du dessus des musoirs
JETEES = {"g": np.array(((-1.2, 37.0), (-7.6, 19.5), (-26.0, 6.0), (-88.0, -4.0))), "d": np.array(((17.0, 37.0), (30.0, 41.0), (60.0, 52.0)))}                 # axe des deux jetées, du musoir vers la racine
Z_FEU = 7.05; FEU = {"g": np.array((-1.2, 37.0, Z_FEU)), "d": np.array((17.0, 37.0, Z_FEU))}
QUAI_Y, QUAI_Z = 58.0, 1.70                                                                       # mur du quai de la capitainerie, au fond du bassin
CAPI = np.array((1.8, 66.0)); LG_C, Z_ETAGE, Z_TOIT = 26.5, 5.05, 9.05                             # coin gauche de la façade, longueur, dessous et dessus de l'étage
VIGIE = (3.4, 11.4, 62.3, 70.0, 9.15, 12.05)                                                        # x0, x1, y0 (la vitre), y1, plancher, plafond
MAT_S = np.array((14.2, 64.6)); Z_S = (12.5, 14.6, 16.7); SIGNAUX = np.array([(MAT_S[0], MAT_S[1] - .30, z) for z in Z_S])
PAN = (-11.35, -1.75, 25.0, 3.35, 7.45)                                                            # panneau bleu : x0, x1, y (la face), z0, z1
def P_PANNEAU(n=5): x0, x1, y, _, z1 = PAN; return np.stack([np.linspace(x0 + .95, x1 - .95, n), np.full(n, y - .98), np.full(n, z1 + .34)], -1)
def P_FACADE(n=11): return np.stack([np.linspace(CAPI[0] + 1.5, CAPI[0] + LG_C - 1.5, n), np.full(n, CAPI[1] - 2.28), np.full(n, Z_TOIT - .42)], -1)
REVERBERES = np.array(((-2.9, 59.6, 6.1, 420.), (30.6, 59.6, 6.1, 420.), (-16.5, 59.6, 6.1, 420.)))              # candélabres du quai : x, y, z, watts
BATEAUX = (((6.1, 51.3), 176.0, (.52, .53, .50), 1.0), ((21.6, 54.9), 92.0, (.055, .115, .085), 1.0), ((-12.5, 52.0), 172.0, (.26, .060, .030), .96))      # position, cap (0 = +y, 90 = +x), couleur de coque, échelle
# ---------------------------------------------------------------- le cordon
ANCRE = {"g": np.array((1.62, 36.2)), "d": np.array((14.18, 36.2))}; FLECHE = 4.3; N_F = 5; PAS_F = 1.64      # points d'attache sur les musoirs, flèche vers nous, flotteurs par moitié
L_F, R_F = 1.30, .38                                                                              # longueur et rayon d'un flotteur
_g = {}
def _ferme():
    """cordon fermé : parabole entre les deux attaches → angle de la tangente en fonction de l'abscisse curviligne (moitié gauche), demi-longueur"""
    if "f" not in _g: d = ANCRE["d"][0] - ANCRE["g"][0]; u = np.linspace(0, .5, 400); x, y = d * u, -4 * FLECHE * u * (1 - u); s = np.r_[0, np.cumsum(np.hypot(np.diff(x), np.diff(y)))]; _g["f"] = (s, np.unwrap(np.arctan2(np.gradient(y), np.gradient(x))), s[-1])
    return _g["f"]
def chaine(ouverture, cote="g", n=161, t=0.0):
    """(s, (n, 2) points, angle) de la moitié gauche ou droite. Elle s'ouvre comme un battant : le bout libre part le premier, le reste suit, sans jamais s'allonger ; elle se range le long de la jetée, côté mer"""
    S, A, L = _ferme(); s = np.linspace(0, L, n); a = np.interp(s, S, A); o = float(ouverture); e = np.clip(o * 1.55 - .55 * (1 - s / L), 0, 1); e = e * e * (3 - 2 * e); b = math.radians(-104) + .10 * np.sin(s * .9 + .7) - .22 * (1 - s / L) ** 2; a = a * (1 - e) + b * e
    x = np.r_[0, np.cumsum(.5 * (np.cos(a[1:]) + np.cos(a[:-1])) * np.diff(s))]; y = np.r_[0, np.cumsum(.5 * (np.sin(a[1:]) + np.sin(a[:-1])) * np.diff(s))]; g = 1 if cote == "g" else -1; P = np.stack([ANCRE[cote][0] + g * x, ANCRE[cote][1] + y], -1); return s, P, (a if g > 0 else math.pi - a)
def houle(x, y, t, vent=.6, force=1.0):
    """hauteur et pentes (dh/dx, dh/dy) des vagues de bf_mer.py aux points (x, y) : les deux nappes qui font monter et descendre un flotteur"""
    x, y = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(y, float)); h, hx, hy = np.zeros(len(x)), np.zeros(len(x)), np.zeros(len(x)); cle = round(float(vent), 3)
    if cle not in _g: _g[cle] = [(lambda k: (A[k], kx[k], ky[k], om[k], w[k]))(np.abs(A) > np.abs(A).max() * 6e-3) for A, kx, ky, om, w in V.spectres(vent)[:2]]
    for i, (A, kx, ky, om, w) in enumerate(_g[cle]):
        q = V.ROT[i]; X, Y = x * math.cos(q) - y * math.sin(q), x * math.sin(q) + y * math.cos(q); z = (w * A * np.exp(-1j * om * t))[None] * np.exp(1j * (np.outer(X, kx) + np.outer(Y, ky))) * math.sqrt(force); a, b = (1j * z * kx).sum(1).real, (1j * z * ky).sum(1).real; h += z.sum(1).real; hx += a * math.cos(q) + b * math.sin(q); hy += -a * math.sin(q) + b * math.cos(q)
    return h, hx, hy
FORCE_F = .9
def flotteurs(t, ouverture=0.0, force=FORCE_F):
    """(2 N, 3) centres et (2 N, 3) axes unitaires des flotteurs ; ils montent, piquent et roulent avec l'eau"""
    P, D = [], []
    for c in "gd":
        s, Q, a = chaine(ouverture, c); L = s[-1]; u = L - .5 * PAS_F - PAS_F * np.arange(N_F)[::-1]; x, y, b = np.interp(u, s, Q[:, 0]), np.interp(u, s, Q[:, 1]), np.interp(u, s, a); h, hx, hy = houle(x, y, t, force=force); d = np.stack([np.cos(b), np.sin(b), hx * np.cos(b) + hy * np.sin(b)], -1); d /= np.linalg.norm(d, axis=1, keepdims=True)
        P.append(np.stack([x, y, .055 + 1.15 * h + .012 * np.sin(2.1 * t + 1.9 * np.arange(N_F))], -1)); D.append(d)
    P, D = np.concatenate(P), np.concatenate(D); return (P, D)
def roulis(t): i = np.arange(2 * N_F); return .085 * np.sin(1.7 * t + 2.4 * i) + .05 * np.sin(2.9 * t + 1.1 * i)
def repere(t, ouverture=0.0, force=FORCE_F):
    """(2 N, 3, 3) axes (long, travers, haut) de chaque flotteur"""
    P, D = flotteurs(t, ouverture, force); H = np.zeros_like(D); H[:, 2] = 1; T = np.cross(H, D); T /= np.linalg.norm(T, axis=1, keepdims=True); U = np.cross(D, T); r = roulis(t); c, s = np.cos(r)[:, None], np.sin(r)[:, None]; return P, np.stack([D, T * c + U * s, U * c - T * s], -1)
Z_LANT = R_F + .275
def LANTERNES(t, ouverture=0.0, force=FORCE_F): P, R = repere(t, ouverture, force); return P + R[:, :, 2] * Z_LANT
# ================================================================ Blender
try: import bpy
except ImportError: bpy = None
if bpy:
    from bf_phare import *
    from bf_phare import _mouille, _beton
    rng0 = lambda g: np.random.default_rng(g)
    def boite(nom, x0, x1, y0, y1, z0, z1, m, bi=.02, rz=0.0): o = box(nom, (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), mt(m) if isinstance(m, str) else m, bi); o.rotation_euler[2] = rz; return o
    _p = {}
    def mt(cle):
        """matières de la passe ; à défaut, celles du phare"""
        F_ = {"rouge_flotteur": _rouge_flotteur, "panneau_bleu": _panneau_bleu, "lettres_blanches": _lettres_blanches, "ardoise": _ardoise, "galva": _galva, "blanc_peint": lambda: _peinture("blanc_peint", (.70, .71, .69)), "rouge_peint": lambda: _peinture("rouge_peint", (.36, .020, .014)), "vert_peint": lambda: _peinture("vert_peint", (.012, .15, .065)), "acier_lettres": _acier_lettres, "bois_int": _bois_int, "cable": lambda: material("cable", (.030, .030, .032), .62, .3), "caoutchouc": lambda: material("caoutchouc", (.016, .016, .017), .72), "jetee": lambda: _jetee(), "beton_mur": lambda: _beton_mur()}
        if cle not in F_: return mat(cle)
        if cle not in _p or _p[cle].name not in bpy.data.materials: _p[cle] = F_[cle]()
        return _p[cle]
    def _objet(t): return noeud(t, "ShaderNodeTexCoord").outputs["Object"]
    def _peinture(nom, c, ec=.5):
        """peinture marine : teinte inégale, coulures de rouille et de sel sous les arêtes, un peu passée"""
        m = material(nom, c, .42, 0, Specular_IOR_Level=.5, Coat_Weight=.12, Coat_Roughness=.25); t = m.node_tree; p = principled(m); o = _objet(t); g = bruit(t, o, .9, 6.0, .62); s = noeud(t, "ShaderNodeSeparateXYZ", {0: o}).outputs; v = noeud(t, "ShaderNodeCombineXYZ", {0: M_(t, "MULTIPLY", s[0], 7.0), 1: M_(t, "MULTIPLY", s[1], 7.0), 2: M_(t, "MULTIPLY", s[2], .55)}).outputs[0]; q = pas_(t, bruit(t, v, 1.0, 5.0, .62), .55, .80)
        k = fois(t, c, M_(t, "MULTIPLY_ADD", g, .55, .70)); k = melange(t, M_(t, "MULTIPLY", q, .45), k, (.17, .105, .060)); t.links.new(k, p.inputs["Base Color"]); t.links.new(M_(t, "MULTIPLY_ADD", g, .40, .24), p.inputs["Roughness"]); return m
    def _rouge_flotteur():
        """flotteur de polyéthylène rouge : passé par le soleil, rayé, une ceinture d'algues et de sel à la flottaison (coordonnées de l'objet : x le long, z en haut)"""
        m = material("rouge_flotteur", (.40, .020, .012), .46, 0, Specular_IOR_Level=.42); t = m.node_tree; p = principled(m); o = _objet(t); s = noeud(t, "ShaderNodeSeparateXYZ", {0: o}).outputs; oi = noeud(t, "ShaderNodeObjectInfo").outputs["Random"]; g = bruit(t, noeud(t, "ShaderNodeVectorMath", {0: o, 1: noeud(t, "ShaderNodeCombineXYZ", {0: M_(t, "MULTIPLY", oi, 9.0)}).outputs[0]}, operation="ADD").outputs[0], 3.1, 6.0, .62); f = bruit(t, o, 26.0, 5.0, .66)
        k = fois(t, (.44, .022, .013), M_(t, "MULTIPLY_ADD", g, .60, .68)); k = fois(t, k, M_(t, "MULTIPLY_ADD", oi, .35, .80)); k = melange(t, M_(t, "MULTIPLY", pas_(t, f, .60, .74), .28), k, (.47, .20, .15))
        z = M_(t, "MULTIPLY_ADD", M_(t, "SUBTRACT", g, .5), .10, s[2]); al = M_(t, "SUBTRACT", 1.0, pas_(t, z, -.09, .035)); se = M_(t, "MULTIPLY", pas_(t, z, -.02, .03), M_(t, "SUBTRACT", 1.0, pas_(t, z, .05, .12))); k = melange(t, M_(t, "MULTIPLY", se, .22), k, (.40, .34, .30)); k = melange(t, M_(t, "MULTIPLY", al, .86), k, (.020, .024, .012)); t.links.new(k, p.inputs["Base Color"]); t.links.new(M_(t, "MULTIPLY_ADD", al, -.22, M_(t, "MULTIPLY_ADD", g, .30, .34)), p.inputs["Roughness"]); t.links.new(noeud(t, "ShaderNodeBump", {"Height": f, "Strength": .30, "Distance": .004}).outputs[0], p.inputs["Normal"]); return m
    def _panneau_bleu():
        """tôle laquée au bleu du logo : lames verticales de 1,6 m, joints fins, traînées de pluie, un peu de poussière de sel en bas (coordonnées de l'objet, centre du panneau)"""
        BL = tuple(np.array(K.BLEU_LOGO) * (.85, .95, 1.32)); m = material("panneau_bleu", BL, .34, 0, Specular_IOR_Level=.5, Coat_Weight=.25, Coat_Roughness=.12); t = m.node_tree; p = principled(m); o = _objet(t); s = noeud(t, "ShaderNodeSeparateXYZ", {0: o}).outputs; u = M_(t, "DIVIDE", M_(t, "ADD", s[0], 4.8), 1.6); fr = M_(t, "FRACT", u); j = pas_(t, M_(t, "MINIMUM", fr, M_(t, "SUBTRACT", 1.0, fr)), .0016, .0052); w = noeud(t, "ShaderNodeTexWhiteNoise", {"W": M_(t, "FLOOR", u)}, noise_dimensions="1D").outputs["Value"]; g = bruit(t, o, .55, 6.0, .60)
        v = noeud(t, "ShaderNodeCombineXYZ", {0: M_(t, "MULTIPLY", s[0], 5.0), 2: M_(t, "MULTIPLY", s[2], .30)}).outputs[0]; co = pas_(t, bruit(t, v, 1.0, 5.0, .62), .50, .78); k = fois(t, BL, M_(t, "MULTIPLY_ADD", g, .34, .84)); k = fois(t, k, M_(t, "MULTIPLY_ADD", w, .12, .94)); k = melange(t, M_(t, "MULTIPLY", co, .16), k, (.16, .22, .25)); ba = M_(t, "SUBTRACT", 1.0, pas_(t, M_(t, "MULTIPLY_ADD", g, .9, s[2]), -1.75, -.70)); k = melange(t, M_(t, "MULTIPLY", ba, .22), k, (.20, .23, .23)); k = fois(t, k, M_(t, "MULTIPLY_ADD", j, .62, .38)); t.links.new(k, p.inputs["Base Color"])
        t.links.new(M_(t, "ADD", M_(t, "MULTIPLY_ADD", g, .30, .20), M_(t, "MULTIPLY", co, .16)), p.inputs["Roughness"]); on = bruit(t, noeud(t, "ShaderNodeMapping", {"Vector": o, "Scale": (.8, 1, .25)}).outputs[0], 1.0, 2.0); t.links.new(noeud(t, "ShaderNodeBump", {"Height": M_(t, "ADD", M_(t, "MULTIPLY", j, .004), M_(t, "MULTIPLY", on, .006)), "Strength": .8, "Distance": 1.0}).outputs[0], p.inputs["Normal"]); return m
    def _lettres_blanches():
        m = material("lettres_blanches", (.80, .81, .80), .42, 0, Specular_IOR_Level=.4); t = m.node_tree; p = principled(m); g = bruit(t, _objet(t), 1.3, 5.0, .6); t.links.new(fois(t, (.82, .83, .82), M_(t, "MULTIPLY_ADD", g, .16, .90)), p.inputs["Base Color"]); return m
    def _ardoise():
        """bardage de la façade : lames de pierre reconstituée gris sombre, 1,10 m x 0,55 m, joints creux, teinte légèrement différente d'une lame à l'autre (coordonnées du monde)"""
        m = material("ardoise", (.12, .125, .13), .60, 0, Specular_IOR_Level=.4); t = m.node_tree; p = principled(m); geo = noeud(t, "ShaderNodeNewGeometry").outputs["Position"]; s = noeud(t, "ShaderNodeSeparateXYZ", {0: geo}).outputs; v = M_(t, "DIVIDE", s[2], .55); lv = M_(t, "FLOOR", v); u = M_(t, "ADD", M_(t, "DIVIDE", M_(t, "ADD", s[0], s[1]), 1.65), M_(t, "MULTIPLY", M_(t, "MODULO", lv, 2.0), .5)); fu, fv = M_(t, "FRACT", u), M_(t, "FRACT", v); du, dv = M_(t, "MULTIPLY", M_(t, "MINIMUM", fu, M_(t, "SUBTRACT", 1.0, fu)), 1.65), M_(t, "MULTIPLY", M_(t, "MINIMUM", fv, M_(t, "SUBTRACT", 1.0, fv)), .55); j = pas_(t, M_(t, "MINIMUM", du, dv), .004, .014); w = noeud(t, "ShaderNodeTexWhiteNoise", {0: noeud(t, "ShaderNodeCombineXYZ", {0: M_(t, "FLOOR", u), 1: lv}).outputs[0]}, noise_dimensions="3D").outputs["Value"]
        g = bruit(t, geo, .7, 6.0, .62); f = bruit(t, geo, 7.0, 6.0, .66); k = fois(t, (.060, .067, .076), M_(t, "MULTIPLY_ADD", w, .36, .82)); k = fois(t, k, M_(t, "MULTIPLY_ADD", g, .50, .75)); k = fois(t, k, M_(t, "MULTIPLY_ADD", f, .40, .80)); k = fois(t, k, M_(t, "MULTIPLY_ADD", j, .60, .40)); t.links.new(k, p.inputs["Base Color"]); t.links.new(noeud(t, "ShaderNodeBump", {"Height": M_(t, "ADD", M_(t, "MULTIPLY", j, .010), M_(t, "MULTIPLY", f, .006)), "Strength": .8, "Distance": 1.0}).outputs[0], p.inputs["Normal"]); t.links.new(M_(t, "MULTIPLY_ADD", w, .16, .50), p.inputs["Roughness"]); return m
    def _acier_lettres():
        """acier satiné clair : rayures de brossage horizontales, prend la lumière rasante sans devenir miroir"""
        m = material("acier_lettres", (.88, .89, .90), .40, .22, Specular_IOR_Level=.5); t = m.node_tree; p = principled(m); o = _objet(t); g = bruit(t, noeud(t, "ShaderNodeMapping", {"Vector": o, "Scale": (.6, 14, 1)}).outputs[0], 2.0, 5.0, .6); t.links.new(M_(t, "MULTIPLY_ADD", g, .26, .26), p.inputs["Roughness"]); t.links.new(fois(t, (.88, .89, .90), M_(t, "MULTIPLY_ADD", g, .14, .92)), p.inputs["Base Color"]); return m
    def _galva(): m = material("galva", (.34, .35, .36), .48, .85); t = m.node_tree; p = principled(m); g = noeud(t, "ShaderNodeTexVoronoi", {"Vector": _objet(t), "Scale": 34.0}).outputs["Color"]; r = noeud(t, "ShaderNodeSeparateColor", {0: g}).outputs[0]; t.links.new(fois(t, (.34, .35, .36), M_(t, "MULTIPLY_ADD", r, .45, .75)), p.inputs["Base Color"]); t.links.new(M_(t, "MULTIPLY_ADD", r, .20, .40), p.inputs["Roughness"]); return m
    def _bois_int(): return pbr("bois_int", "okoume_veneer", 1.6, normal=.4, tint=(1.0, .86, .68), blend=.2)
    def _jetee():
        """béton du dessus de la jetée : gros blocs coulés, usés, noircis, flaques d'embruns"""
        m = pbr("beton_jetee", "concrete_floor_worn_001", 3.2, normal=.9, rough=(.05, .9), tint=(.62, .62, .60), blend=.25, rot=.5); t = m.node_tree; p = principled(m); G_ = noeud(t, "ShaderNodeNewGeometry").outputs; geo = G_["Position"]
        for n in t.nodes:
            if n.type == "MAPPING": t.links.new(geo, n.inputs[0])
        c = p.inputs["Base Color"].links[0].from_socket; g = bruit(t, geo, .45, 6.0, .62); f = bruit(t, geo, 6.0, 5.0, .66); c = fois(t, c, M_(t, "MULTIPLY_ADD", g, .75, .58)); c = fois(t, c, M_(t, "MULTIPLY_ADD", f, .5, .75)); dessus = pas_(t, noeud(t, "ShaderNodeSeparateXYZ", {0: G_["Normal"]}).outputs[2], .93, .99); fl = M_(t, "MULTIPLY", dessus, pas_(t, bruit(t, geo, .62, 4.0, .5), .47, .57)); t.links.new(fois(t, c, M_(t, "MULTIPLY_ADD", fl, -.48, 1.0)), p.inputs["Base Color"])
        r = p.inputs["Roughness"].links[0].from_socket; q = noeud(t, "ShaderNodeMix", data_type="FLOAT"); t.links.new(fl, q.inputs[0]); t.links.new(r, q.inputs[2]); q.inputs[3].default_value = .10; t.links.new(q.outputs[0], p.inputs["Roughness"]); _mouille(t, p, geo, .80); return m
    def _beton_mur():
        """flancs de la jetée (UV en mètres : abscisse, altitude) : panneaux de coffrage et trous de tiges, coulures sombres sous l'arête, ceinture d'algues et eau montante"""
        m = pbr("beton_mur", "concrete_wall_008", 4.4, coords="UV", normal=1.2, rough=(.08, .92), tint=(.57, .605, .735)); t = m.node_tree; p = principled(m); geo = noeud(t, "ShaderNodeNewGeometry").outputs["Position"]; z = noeud(t, "ShaderNodeSeparateXYZ", {0: geo}).outputs[2]; uv = noeud(t, "ShaderNodeSeparateXYZ", {0: noeud(t, "ShaderNodeTexCoord").outputs["UV"]}).outputs; c = p.inputs["Base Color"].links[0].from_socket
        g = bruit(t, geo, .38, 6.0, .62); f = bruit(t, geo, 5.0, 6.0, .66); v = noeud(t, "ShaderNodeCombineXYZ", {0: M_(t, "MULTIPLY", uv[0], 5.5), 1: M_(t, "MULTIPLY", uv[1], .28)}).outputs[0]; co = pas_(t, bruit(t, v, 1.0, 5.0, .62), .46, .70); co = M_(t, "MULTIPLY", co, pas_(t, z, .1, 2.6)); c = fois(t, c, M_(t, "MULTIPLY_ADD", g, .90, .50)); c = fois(t, c, M_(t, "MULTIPLY_ADD", f, .45, .78)); c = melange(t, M_(t, "MULTIPLY", co, .72), c, (.030, .031, .030)); re = M_(t, "FRACT", M_(t, "DIVIDE", M_(t, "ADD", z, .06), .78)); re = pas_(t, M_(t, "MINIMUM", re, M_(t, "SUBTRACT", 1.0, re)), .004, .020); c = fois(t, c, M_(t, "MULTIPLY_ADD", re, .30, .70))                       # reprises de bétonnage
        al = M_(t, "MULTIPLY", M_(t, "SUBTRACT", 1.0, pas_(t, M_(t, "MULTIPLY_ADD", M_(t, "SUBTRACT", f, .5), 1.3, z), .62, 1.12)), .80); c = melange(t, al, c, (.024, .033, .016)); t.links.new(c, p.inputs["Base Color"]); _mouille(t, p, geo, .62); return m
    # ------------------------------------------------------------ jetées et musoirs
    def _axe(A, c=6.0, ds=.25):
        """ligne brisée aux coins arrondis → abscisses, points, directions"""
        A = np.asarray(A, float); Q = [A[0]]
        for i in range(1, len(A) - 1): a, b = A[i - 1] - A[i], A[i + 1] - A[i]; la, lb = np.linalg.norm(a), np.linalg.norm(b); k = min(c, .48 * la, .48 * lb); p0, p2 = A[i] + a / la * k, A[i] + b / lb * k; Q += [(1 - t) ** 2 * p0 + 2 * t * (1 - t) * A[i] + t * t * p2 for t in np.linspace(0, 1, 11)]
        Q = np.array(Q + [A[-1]]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; u = np.arange(0, s[-1], ds); P = np.stack([np.interp(u, s, Q[:, k]) for k in (0, 1)], -1); D = np.gradient(P, axis=0); return u, P, D / np.linalg.norm(D, axis=1, keepdims=True)
    def _maille_uv(nom, V, F, U, I, mats, bi):
        me = bpy.data.meshes.new(nom); me.from_pydata([tuple(v) for v in V], [], F)
        for q in mats: me.materials.append(mt(q))
        me.uv_layers.new(name="uv").data.foreach_set("uv", np.concatenate([np.asarray(u, np.float32) for u in U]).ravel()); me.polygons.foreach_set("material_index", I); me.polygons.foreach_set("use_smooth", [True] * len(F)); import bmesh; b = bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(me); b.free(); me.update(); o = link(bpy.data.objects.new(nom, me))
        if bi: q = o.modifiers.new("biseau", "BEVEL"); q.width, q.segments, q.limit_method, q.angle_limit, q.harden_normals = bi, 3, "ANGLE", math.radians(40), True
        return o
    def bloc(nom, ax, s0, s1, prof, sg, mats=("beton_mur", "jetee"), bi=.04, dz=0.0):
        """tronçon de jetée : contour (écart vers le large, altitude) tendu entre deux abscisses de l'axe ; flancs coffrés, dessus usé"""
        u, P, D = ax; S = np.linspace(s0, s1, max(2, int(math.ceil((s1 - s0) / .9)) + 1)); n = len(prof); V, F, U, I = [], [], [], []; zh = max(z for _, z in prof)
        for q in S: p = np.array([np.interp(q, u, P[:, k]) for k in (0, 1)]); d = np.array([np.interp(q, u, D[:, k]) for k in (0, 1)]); d /= np.linalg.norm(d); no = np.array((-d[1], d[0])) * sg; V += [(*(p + no * o), z + dz) for o, z in prof]
        for k in range(len(S) - 1):
            for j in range(n):
                a, b = prof[j], prof[(j + 1) % n]; F.append((k * n + j, k * n + (j + 1) % n, (k + 1) * n + (j + 1) % n, (k + 1) * n + j)); plat = abs(b[1] - a[1]) < abs(b[0] - a[0]); w = (lambda q: q[0]) if plat else (lambda q: q[1]); U.append([(S[k], w(a)), (S[k], w(b)), (S[k + 1], w(b)), (S[k + 1], w(a))]); I.append(int(plat and a[1] > zh - .2 and b[1] > zh - .2))
        for k in (0, len(S) - 1): F.append(tuple(k * n + j for j in range(n))); U.append([(o + s0, z) for o, z in prof]); I.append(0)
        return _maille_uv(nom, V, F, U, I, mats, bi)
    def tambour(nom, c, R, z0, z1, n=72):
        """fût rond de béton coffré"""
        a = np.arange(n) * math.tau / n; V = [(c[0] + R * math.cos(w), c[1] + R * math.sin(w), z) for z in (z0, z1) for w in a]; F = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]; U = [[(i * R * math.tau / n, z0), ((i + 1) * R * math.tau / n, z0), ((i + 1) * R * math.tau / n, z1), (i * R * math.tau / n, z1)] for i in range(n)]; return _maille_uv(nom, V, F, U, [0] * n, ("beton_mur",), 0)
    def _rocs(nom, pts, tailles, graine=1, zh=.55):
        """les rochers numérisés de A06 (rocs.blend), sans le galet rond ; faces hautes sèches, pied mouillé"""
        O = [o for o in append(os.path.join(K.RACINE, "lib", "bf_a06", "rocs.blend"), None).values() if "boulder_01" not in o.name]; rng = np.random.default_rng(graine); N = len(pts)
        for o in O:
            m = o.data.materials[0]; t = m.node_tree; p = principled(m); c = p.inputs["Base Color"].links[0].from_socket; oi = noeud(t, "ShaderNodeObjectInfo").outputs["Random"]; h = noeud(t, "ShaderNodeHueSaturation", {"Saturation": .42, "Value": .92, "Color": c}).outputs[0]; t.links.new(fois(t, fois(t, h, (.94, 1.0, 1.04)), M_(t, "MULTIPLY_ADD", oi, .70, .45)), p.inputs["Base Color"]); _mouille(t, p, noeud(t, "ShaderNodeNewGeometry").outputs["Position"], zh)
        R = rng.uniform(-.6, .6, (N, 3)); R[:, 2] = rng.uniform(0, 6.28, N); return scatter(nom, O, np.asarray(pts, float), R, np.asarray(tailles)[:, None] * rng.uniform(.82, 1.22, (N, 3)), rng.integers(0, len(O), N))
    def bouee(loc, rz):
        """bouée couronne rouge et blanche"""
        k = np.arange(17) * math.tau / 16; o = revol("couronne_sauvetage", [(.300 + .066 * math.cos(w), .056 * math.sin(w)) for w in k], mt("rouge_peint"), 64, 60); o.data.materials.append(mt("lettres_blanches")); o.data.polygons.foreach_set("material_index", [int((i + 3) % 16 < 5) for _ in range(16) for i in range(64)]); o.location = loc; o.rotation_euler = (math.radians(90), 0, rz); return o
    def jetees(rochers=True, dense=1.0, muret=True, garde=True):
        """les deux jetées et leurs musoirs ronds. Rend la liste des points d'enrochement (utile pour ne rien poser dedans)"""
        g = rng0(5); PT, TA = [], []
        for c, A in JETEES.items():
            l = 5.4 if c == "g" else 4.6; sg = -1 if c == "g" else 1; ax = _axe(A); u, P_, D_ = ax; S0 = np.arange(1.2, u[-1] - 3.7, 3.6)                       # sg : côté du large
            for i, s0 in enumerate(S0):
                dz = g.normal(0, .010); bloc("jetee_%s%d" % (c, i), ax, s0 + .012, s0 + 3.588, [(-l / 2, -1.6), (l / 2, -1.6), (l / 2, Z_M - .06), (-l / 2, Z_M - .06)], sg, dz=dz)
                if muret and (c == "d" or i > 0): w = l / 2 - .62; e = dz + g.normal(0, .008); bloc("muret_%s%d" % (c, i), ax, s0 + .015, s0 + 3.585, [(w, Z_M - .20), (w + .58, Z_M - .20), (w + .54, Z_M + .90), (w + .46, Z_M + .97), (w + .08, Z_M + .95), (w + .03, Z_M + .88)], sg, dz=e, bi=.03)
            m = MUSOIRS[c]; tambour("fut_musoir_" + c, m, R_M, -2.5, Z_M - .40); q = revol("musoir_" + c, [(R_M - .05, Z_M - .43), (R_M + .12, Z_M - .42), (R_M + .16, Z_M - .38), (R_M + .16, Z_M - .05), (R_M + .11, Z_M), (.01, Z_M)], mt("jetee"), 72, 30); q.location = (m[0], m[1], 0)
            # garde-corps, boucles d'amarrage, échelle, défenses de caoutchouc
            if garde:
                b0 = {"g": math.radians(20), "d": math.radians(-70)}[c]; S = []; R = R_M - .10; W = np.linspace(b0, b0 + math.radians(230), 17); Q = [np.array((m[0] + R * math.cos(w), m[1] + R * math.sin(w), Z_M)) for w in W]; S += [(p, p + (0, 0, 1.06), .021) for p in Q] + [(a_ + (0, 0, h), b_ + (0, 0, h), r_) for h, r_ in ((1.06, .024), (.55, .015)) for a_, b_ in zip(Q, Q[1:])]; tubes("garde_" + c, S, mt("blanc_peint"), 8); w = math.radians(27 if c == "g" else 236); bouee((m[0] + (R + .06) * math.cos(w), m[1] + (R + .06) * math.sin(w) - .05, Z_M + .66), .12)
            n = ANCRE[c] - m; n = n / np.linalg.norm(n); a = math.atan2(n[1], n[0])
            for k, da in enumerate((-.62, .55)): w = a + da; r = revol("defense_%s%d" % (c, k), [(.13, -.7), (.15, -.62), (.15, 1.62), (.13, 1.70)], mt("caoutchouc"), 16, 40, True); r.location = (m[0] + (R_M + .12) * math.cos(w), m[1] + (R_M + .12) * math.sin(w), 0)
            e = ANCRE[c]; tubes("attache_" + c, [((m[0] + n[0] * R_M * .98, m[1] + n[1] * R_M * .98, .62), (e[0], e[1], .30), .035), ((m[0] + n[0] * R_M * .98, m[1] + n[1] * R_M * .98, .30), (m[0] + n[0] * R_M * .98, m[1] + n[1] * R_M * .98, 1.0), .06)], mt("galva"), 10)
            for k in (0, 1): w = a + 1.5 + k * .9; bo = revol("bollard_%s%d" % (c, k), [(.17, 0), (.17, .05), (.105, .10), (.10, .30), (.19, .36), (.20, .42), (.15, .47), (.01, .49)], mt("sombre"), 24, 40); bo.location = (m[0] + (R_M - .5) * math.cos(w), m[1] + (R_M - .5) * math.sin(w), Z_M)
            # enrochement : deux talus et le pied du musoir
            for petits, N in ((0, int((14.0 if c == "g" else 9.2) * u[-1] * dense)), (1, int((16.0 if c == "g" else 6.0) * min(u[-1], 45) * dense))):
                for _ in range(N):
                    s_ = g.uniform(2.2, u[-1] if not petits else min(u[-1], 45)); i = min(int(s_ / .25), len(P_) - 1); n = np.array((-D_[i, 1], D_[i, 0])) * sg; co = g.choice((-1, 1)); h = abs(g.normal(0, 1.05)) if not petits else g.uniform(.1, 2.6); p = P_[i] + n * co * (l / 2 + .20 + h); PT.append((p[0], p[1], 1.30 - h * .70 + g.normal(0, .12) - .25 * petits)); TA.append(float(np.clip(g.lognormal(-.66, .34), .28, .88)) if not petits else g.uniform(.14, .27))
            for _ in range(int(46 * dense)):
                w = g.uniform(0, math.tau); h = abs(g.normal(0, .42)); q = np.array((math.cos(w), math.sin(w)))
                if q @ (n_ := (ANCRE[c] - m) / np.linalg.norm(ANCRE[c] - m)) > .30: continue                    # la passe reste libre
                PT.append((m[0] + q[0] * (R_M + .35 + h), m[1] + q[1] * (R_M + .35 + h), .22 - h * .75 + g.normal(0, .10))); TA.append(float(np.clip(g.lognormal(-.85, .35), .24, .80)))
        PT, TA = np.array(PT), np.array(TA); o = np.argsort(-TA); G = []
        for i in o:
            if not G or (np.linalg.norm((PT[G] - PT[i]) * (1, 1, .8), axis=1) > .70 * (TA[i] + TA[G])).all(): G.append(i)
        PT, TA = PT[G], TA[G]; print("INFO rochers", len(PT))
        if rochers: _rocs("rocs_passe", PT, TA, 4, .60)
        return PT
    def tour_feu(c, allume=True):
        """petite tour ronde du feu d'entrée : rouge à gauche, vert à droite ; base blanche, balcon, lanterne. Rend la lampe (point) qui éclaire autour"""
        m = MUSOIRS[c]; co = ROUGE if c == "g" else VERT; z = Z_M; tete = Z_FEU; O = []
        for nom, pr, ma, n in (("socle", [(.98, 0), (.98, .22), (.92, .28), (.01, .28)], "jetee", 48), ("fut", [(.72, .28), (.70, .34), (.62, 2.62)], "blanc_peint", 48), ("haut", [(.622, 2.62), (.56, tete - z - .62)], "rouge_peint" if c == "g" else "vert_peint", 48), ("balcon", [(.56, tete - z - .62), (.92, tete - z - .54), (.92, tete - z - .46), (.01, tete - z - .46)], "blanc_peint", 48), ("coupole", [(.27, tete - z + .26), (.30, tete - z + .27), (.30, tete - z + .33), (.20, tete - z + .46), (.05, tete - z + .54), (.03, tete - z + .74), (.001, tete - z + .75)], "rouge_peint" if c == "g" else "vert_peint", 32), ("embase", [(.30, tete - z - .46), (.30, tete - z - .28), (.20, tete - z - .25)], "sombre", 32)): q = revol("tour_%s_%s" % (c, nom), pr, mt(ma), n, 32); q.location = (m[0], m[1], z); O.append(q)
        v = revol("tour_%s_verre" % c, [(.175, -.24), (.20, -.20), (.20, .20), (.175, .25)], emis("verre_" + c, tuple(co), .22 if allume else 0.0), 24, 40); v.location = (m[0], m[1], tete); v.visible_glossy = v.visible_diffuse = v.visible_shadow = False
        S = []; R = .86
        for k in range(10): w = k * math.tau / 10; p = np.array((m[0] + R * math.cos(w), m[1] + R * math.sin(w), tete - .46)); w2 = (k + 1) * math.tau / 10; p2 = np.array((m[0] + R * math.cos(w2), m[1] + R * math.sin(w2), tete - .46)); S += [(p, p + (0, 0, .82), .013), (p + (0, 0, .82), p2 + (0, 0, .82), .015), (p + (0, 0, .42), p2 + (0, 0, .42), .010)]
        for k in range(4): w = k * math.tau / 4 + .6; S.append(((m[0] + .24 * math.cos(w), m[1] + .24 * math.sin(w), tete - .27), (m[0] + .24 * math.cos(w), m[1] + .24 * math.sin(w), tete + .28), .012))
        for k in range(14): zz = z + .5 + k * .30; S.append(((m[0] - .16, m[1] - .80 + .010 * k, zz), (m[0] + .16, m[1] - .80 + .010 * k, zz), .012))
        S += [((m[0] + sx, m[1] - .80, z + .35), (m[0] + sx, m[1] - .66, tete - .5), .016) for sx in (-.16, .16)]; tubes("tour_%s_fers" % c, S, mt("blanc_peint"), 8)
        l = lampe("POINT", (m[0], m[1] - .0, tete), 26.0 if allume else 0.0, co, "feu_" + c, .18); return l
    # ------------------------------------------------------------ le cordon de flotteurs
    class Cordon:
        def __init__(s, lanternes=True, force=FORCE_F, fin=True):
            s.force = force; n = 2 * N_F; R, L = R_F, L_F; m = mt("rouge_flotteur"); e = .055; k = 48 if fin else 20
            # corps roulé (axe z puis couché sur x) : bouts bombés, deux joncs, gorge au milieu
            pr = [(.075, -L / 2 - .035), (.11, -L / 2 - .030), (R * .62, -L / 2), (R * .86, -L / 2 + .045), (R * .985, -L / 2 + .115), (R, -L / 2 + .16)] + [(R, -.33 * L), (R + .022, -.33 * L + .025), (R + .022, -.33 * L + .075), (R, -.33 * L + .10), (R, .33 * L - .10), (R + .022, .33 * L - .075), (R + .022, .33 * L - .025), (R, .33 * L), (R, L / 2 - .16), (R * .985, L / 2 - .115), (R * .86, L / 2 - .045), (R * .62, L / 2), (.11, L / 2 + .030), (.075, L / 2 + .035)]
            base = revol("flotteur_0", pr, m, k, 40, True); base.data.transform(Matrix.Rotation(math.radians(90), 4, "Y")); axe = revol("axe_0", [(.030, -L / 2 - .15), (.030, L / 2 + .15)], mt("galva"), 12, 40, True); axe.data.transform(Matrix.Rotation(math.radians(90), 4, "Y"))
            bande = revol("bande_0", [(R + .004, -.062), (R + .005, -.060), (R + .005, .060), (R + .004, .062)], mt("lettres_blanches"), k, 40); bande.data.transform(Matrix.Rotation(math.radians(90), 4, "Y"))
            pied = revol("pied_0", [(.055, R - .01), (.055, R + .03), (.020, R + .05), (.020, R + .19), (.052, R + .20), (.052, R + .225), (.01, R + .225)], mt("sombre"), 14, 40); s.verre = emis("verre_lanterne", tuple(ROUGE), .25); feu = revol("lant_0", [(.040, R + .225), (.044, R + .24), (.044, R + .305), (.030, R + .33), (.001, R + .335)], s.verre, 14, 40)
            M_f = [base, axe, bande] + ([pied, feu] if lanternes else []); s.vides = []
            for i in range(n):
                v = link(bpy.data.objects.new("flotteur_v%d" % i, None)); v.rotation_mode = "QUATERNION"; s.vides.append(v)
                for q in M_f: o = q if i == 0 else link(bpy.data.objects.new(q.name[:-2] + "_%d" % i, q.data)); o.parent = v; o.visible_glossy = not o.name.startswith("lant")
            s.lampes = []
            if lanternes:
                for i in range(n): l = lampe("POINT", (0, 0, Z_LANT + .10), 2.2, ROUGE, "lanterne_%d" % i, .05); l.parent = s.vides[i]; s.lampes.append(l)
            # câble : un tronçon entre deux flotteurs, ou entre le dernier et l'attache
            s.cables = []
            for i in range(n + 2): q = tubes("cable_%d" % i, [((0, 0, 0), (1, 0, 0), .026)], mt("cable"), 8); q.rotation_mode = "QUATERNION"; s.cables.append(q)
            s.objets = s.vides + s.cables
        def place(s, t, ouverture=0.0):
            P, R = repere(t, ouverture, s.force); e = L_F / 2 + .14
            for v, p, r in zip(s.vides, P, R): v.location = tuple(p); v.rotation_quaternion = Matrix(r.tolist()).to_quaternion()
            seg = []
            for k, c in enumerate("gd"):
                I = list(range(k * N_F, (k + 1) * N_F)); a = np.array((*ANCRE[c], .30)); sg = R[I, :, 0]
                for i in I: seg.append((a, P[i] - R[i, :, 0] * e)); a = P[i] + R[i, :, 0] * e
                seg.append((a, None))
            b0, b1 = seg[N_F][0], seg[-1][0]; mi = (b0 + b1) / 2; w = float(np.clip(ouverture * 30, 0, 1))                    # bout libre : les deux moitiés se tiennent par le milieu, puis chaque bout pend
            seg[N_F] = (b0, mi * (1 - w) + (b0 + R[N_F - 1, :, 0] * .30 - np.array((0, 0, .10))) * w); seg[-1] = (b1, mi * (1 - w) + (b1 + R[-1, :, 0] * .30 - np.array((0, 0, .10))) * w)
            for q, (a, b) in zip(s.cables, seg): d = Vector(b - a); L = max(d.length, 1e-3); q.location = tuple(a); q.rotation_quaternion = d.to_track_quat("X", "Z"); q.scale = (L, 1, 1)
    # ------------------------------------------------------------ le mât à trois feux
    def signaux(z0=Z_TOIT):
        """mât tubulaire blanc sur le toit, haubané ; trois lanternes rondes devant leur écran noir. Rend {"lampes": [3 points], "verres": [3 matières]} : la couleur se règle avec colore(S, k), k de 0 (rouge) à 1 (vert), par lanterne ou global"""
        x, y = MAT_S; S = [((x, y, z0), (x, y, 18.6), .105), ((x, y, 18.6), (x, y, 20.4), .028)]; H = tubes("mat_tube", S, mt("blanc_peint"), 16)
        F_ = [((x + a, y + b, z0 + .05), (x, y, 17.6), .011) for a, b in ((-2.6, 1.0), (2.6, 1.0), (0, 3.4))] + [((x - 1.1, y, 17.75), (x + 1.1, y, 17.75), .028), ((x + .95, y, 17.75), (x + .95, y, 18.7), .012), ((x - .95, y, 17.75), (x - .95, y, 18.35), .012)] + [((x + sx * .16, y + .20, z0), (x + sx * .16, y + .20, 17.4), .014) for sx in (-1, 1)] + [((x - .16, y + .20, z0 + .3 + k * .33), (x + .16, y + .20, z0 + .3 + k * .33), .010) for k in range(24)]; tubes("mat_fers", F_, mt("galva"), 8)
        for a in range(3): w = a * math.tau / 3; tubes("anemo%d" % a, [((x + .95, y, 18.72), (x + .95 + .14 * math.cos(w), y + .14 * math.sin(w), 18.72), .006)], mt("sombre"), 6)
        L_, Vv = [], []
        for i, p in enumerate(SIGNAUX):
            e = revol("ecran_%d" % i, [(.01, 0), (.52, 0), (.54, .012), (.54, .035), (.01, .035)], mt("sombre"), 48, 40); e.data.transform(Matrix.Rotation(math.radians(90), 4, "X")); e.location = (p[0], p[1] + .16, p[2])
            c = revol("corps_%d" % i, [(.20, -.16), (.235, -.14), (.235, .10), (.21, .12)], mt("sombre"), 32, 40); c.data.transform(Matrix.Rotation(math.radians(90), 4, "X")); c.location = tuple(p); v = revol("vis_%d" % i, [(.25, .02), (.255, .28), (.245, .28), (.24, .02)], mt("sombre"), 32, 60); v.data.transform(Matrix.Rotation(math.radians(90), 4, "X")); v.location = tuple(p)
            m = emis("verre_signal_%d" % i, tuple(ROUGE), .25); g = revol("lentille_%d" % i, [(.205, .10), (.17, .155), (.10, .185), (.001, .195)], m, 32, 60); g.data.transform(Matrix.Rotation(math.radians(90), 4, "X")); g.location = tuple(p); g.visible_glossy = g.visible_diffuse = g.visible_shadow = False; Vv.append(m)
            l = lampe("POINT", (p[0], p[1] - .34, p[2]), 34.0, ROUGE, "signal_%d" % i, .15); L_.append(l); tubes("bras_%d" % i, [((p[0], p[1] + .12, p[2]), (x, y, p[2]), .05)], mt("sombre"), 8)
        return dict(lampes=L_, verres=Vv)
    def colore(S, k):
        for i, (l, m) in enumerate(zip(S["lampes"], S["verres"])): q = float(np.broadcast_to(k, 3)[i]); c = feu(q); l.data.color = tuple(c); m.node_tree.nodes["Emission"].inputs[0].default_value = (*c, 1)
    # ------------------------------------------------------------ le panneau bleu
    def panneau(W=0.0, n=5):
        """« INTERMÉDIAIRE / AGRÉÉ », lettres blanches en relief sur tôle bleue, face au large ; portique d'acier sur la jetée ; n lampes à col de cygne. Rend les lampes"""
        x0, x1, y, z0, z1 = PAN; c = np.array(((x0 + x1) / 2, y, (z0 + z1) / 2)); L, H = x1 - x0, z1 - z0; o = box("panneau_bleu", (L, .07, H), (c[0], y + .035, c[2]), mt("panneau_bleu"), .008)
        S = .055; g = mt("galva")
        for nom, a, b, d, e in (("h", x0 - S, x1 + S, z1, z1 + S * 1.6), ("b", x0 - S, x1 + S, z0 - S * 1.6, z0), ("g", x0 - S, x0, z0, z1), ("d", x1, x1 + S, z0, z1)): boite("cadre_" + nom, a, b, y - .035, y + .11, d, e, g, .006)
        for k, xp in enumerate((x0 + 1.15, (x0 + x1) / 2 + .1, x1 - 1.45)):                                 # trois poteaux en H, leurs platines, les jambes de force derrière
            zp = Z_M - .05 if k else -.8; boite("poteau_a%d" % k, xp - .13, xp + .13, y + .12, y + .138, zp, z1 - .1, g, 0); boite("poteau_b%d" % k, xp - .13, xp + .13, y + .36, y + .378, zp, z1 - .1, g, 0); boite("poteau_c%d" % k, xp - .008, xp + .008, y + .13, y + .37, zp, z1 - .1, g, 0); boite("platine%d" % k, xp - .26, xp + .26, y - .02, y + .52, zp, zp + .035, g, .006); boite("massif%d" % k, xp - .45, xp + .45, y - .22, y + .72, zp - .5, zp + .012, "jetee", .03)
        tubes("lisses", [((x0 + .2, y + .11, z), (x1 - .2, y + .11, z), .04) for z in (z0 + .5, (z0 + z1) / 2, z1 - .5)], g, 8)
        lt = mt("lettres_blanches"); em = 1.115; t1 = texte("INTERMÉDIAIRE", K.LATO_G, em, x0 + .52, y - .035, z0 + 2.42, lt, .045, .006, "mot_1", 1.0, 14, 8.62); t2 = texte("AGRÉÉ", K.LATO_G, em, x0 + .52, y - .035, z0 + .82, lt, .045, .006, "mot_2", 1.0, 14, 8.62 * 3.21 / 7.71); LP = []; em_ = emis("ampoule_panneau", tuple(TIEDE), 0.0)
        for i, p in enumerate(P_PANNEAU(n)):
            q = np.array(p); tubes("col_%d" % i, [((q[0], y + .05, z1 + .02), (q[0], y + .02, z1 + .42), .018), ((q[0], y + .02, z1 + .42), (q[0], y - .25, z1 + .66), .018), ((q[0], y - .25, z1 + .66), (q[0], y - .72, z1 + .66), .018), ((q[0], y - .72, z1 + .66), (q[0], y - .92, z1 + .52), .018)], mt("sombre"), 8); d = Vector((q[0], y, z0 + 1.35)) - Vector(q); r = revol("reflecteur_%d" % i, [(.040, .17), (.055, .16), (.065, .10), (.16, -.02), (.165, -.035), (.155, -.030), (.055, .09)], mt("sombre"), 24, 40); r.location = tuple(q); r.rotation_mode = "QUATERNION"; r.rotation_quaternion = (-d).to_track_quat("Z", "Y")
            b = revol("ampoule_%d" % i, [(.001, -.04), (.045, -.02), (.055, .02), (.03, .07)], em_, 14, 50); b.location = tuple(q); b.visible_glossy = b.visible_diffuse = b.visible_shadow = False; LP.append(lampe("SPOT", tuple(q - np.array((0, 0, .02))), W, TIEDE, "panneau_%d" % i, .055, (q[0], y, z0 + 1.35), 128, 1.0))
        return dict(lampes=LP, ampoule=em_, textes=(t1, t2))
    # ------------------------------------------------------------ la capitainerie
    def capitainerie(W=0.0, n=11, W_int=1.0, veilleur=True, texte_=True):
        """bâtiment d'aujourd'hui : rez-de-chaussée vitré en retrait, étage de pierre sombre qui porte « COSUMAF, le régulateur » en lettres d'acier, vigie vitrée posée dessus, où quelqu'un veille. Rend {"facade": lampes, "ampoule": matière, "interieur": lampes}"""
        X, Y = CAPI; Q = QUAI_Z; zE, zT = Z_ETAGE, Z_TOIT; g = rng0(8); be = "beton"
        # quai
        boite("quai_fond", -46, 92, QUAI_Y, QUAI_Y + 60, -2.5, Q - .06, "quai", .04)
        for i in range(30): boite("couronne_%d" % i, -38 + i * 4.0 + .02, -34 + i * 4.0 - .02, QUAI_Y - .10, QUAI_Y + .55, Q - .32 + g.normal(0, .005), Q + g.normal(0, .005), "quai", .035)
        for x in (3.2, 9.6, 16.0, 22.4, 28.8): b = revol("bollard_q%d" % int(x), [(.17, 0), (.17, .05), (.105, .10), (.10, .30), (.19, .36), (.20, .42), (.15, .47), (.01, .49)], mt("sombre"), 20, 40); b.location = (x, QUAI_Y + .42, Q)
        for x in np.arange(-6, 34, 3.2):
            d = revol("pneu_%d" % int(x * 10), [(.20, -.09), (.31, -.11), (.38, -.06), (.38, .06), (.31, .11), (.20, .09), (.20, -.09)], mt("caoutchouc"), 20, 50); d.data.transform(Matrix.Rotation(math.radians(90), 4, "X")); d.location = (x + g.normal(0, .1), QUAI_Y - .20, .78 + g.normal(0, .05)); d.rotation_euler = (0, 0, g.normal(0, .08))
        # structure : dalles, étage, murs du rez-de-chaussée
        A, B = X, X + LG_C; av = 1.55
        boite("dalle_rdc", A - .5, B + .5, Y - 2.6, Y + 12, Q - .02, Q + .16, be, .02); boite("etage", A, B, Y - av, Y + 11, zE, zT - .30, "ardoise", .01); boite("dalle_e", A - .06, B + .06, Y - av - .06, Y + 11, zE - .24, zE, be, .015); boite("toit", A - .28, B + .28, Y - av - .95, Y + 11.2, zT - .30, zT, be, .02); boite("couvertine", A - .32, B + .32, Y - av - 1.0, Y + 11.3, zT, zT + .05, "sombre", .008)
        boite("mur_g", A, A + .35, Y, Y + 11, Q, zE - .24, be, .01); boite("mur_d", B - .35, B, Y, Y + 11, Q, zE - .24, be, .01); boite("mur_ar", A, B, Y + 10.6, Y + 11, Q, zT - .3, be, 0); boite("plafond_rdc", A + .3, B - .3, Y + .1, Y + 10.6, zE - .30, zE - .24, material("plafond", (.62, .60, .56), .9), 0); boite("cloison_ar", A + .3, B - .3, Y + 5.6, Y + 5.7, Q, zE - .24, material("mur_int_c", (.50, .45, .37), .9), 0); boite("lambris", A + 7.2, A + 15.4, Y + 5.52, Y + 5.6, Q + .16, zE - .3, "bois_int", 0)
        for i, x in enumerate(np.linspace(A + 1.4, B - 1.4, 6)): p = revol("poteau_c%d" % i, [(.20, Q + .16), (.20, zE - .24)], mt(be), 28, 40); p.location = (x, Y - av + .55, 0)
        # vitrage du rez-de-chaussée : montants tous les 1,9 m, imposte, porte
        S = []; n_ = 14
        for i in range(n_ + 1): x = A + .35 + (LG_C - .7) * i / n_; S.append(((x, Y + .05, Q + .16), (x, Y + .05, zE - .24), .030))
        S += [((A + .35, Y + .05, z), (B - .35, Y + .05, z), .026) for z in (Q + .19, Q + 2.45, zE - .27)]; tubes("montants_rdc", S, mt("sombre"), 4); mesh("vitre_rdc", [(A + .35, Y + .05, Q + .16), (B - .35, Y + .05, Q + .16), (B - .35, Y + .05, zE - .24), (A + .35, Y + .05, zE - .24)], [(0, 1, 2, 3)], mat("vitre"))
        for i, (x, l, h) in enumerate(((A + 1.0, 2.6, 2.1), (A + 4.4, 1.5, 2.1), (A + 17.0, 3.4, 2.0), (A + 21.4, 2.8, 2.1))):
            boite("rayon_%d" % i, x, x + l, Y + 5.1, Y + 5.55, Q + .16, Q + .16 + h, "bois_int", .01)
            for k in range(3):
                x_ = x + .1
                while x_ < x + l - .25: w = g.uniform(.05, .11); h_ = g.uniform(.24, .34); boite("dossier_%d_%d_%d" % (i, k, int(x_ * 100)), x_, x_ + w, Y + 4.92, Y + 5.12, Q + .34 + k * .58, Q + .34 + k * .58 + h_, _dos(int(g.integers(0, 6))), 0); x_ += w + .008 + (g.random() < .10) * g.uniform(.1, .5)
        for i, x in enumerate((A + 2.3, A + 5.2, A + 18.4, A + 21.2, A + 23.9)): boite("bureau_%d" % i, x - .8, x + .8, Y + 2.2, Y + 3.0, Q + .86, Q + .90, "bois_int", .008); tubes("pieds_b%d" % i, [((x + a, Y + b, Q + .16), (x + a, Y + b, Q + .88), .022) for a in (-.74, .74) for b in (2.27, 2.93)], mt("sombre"), 6); boite("ecran_%d" % i, x - .30, x + .30, Y + 2.72, Y + 2.76, Q + 1.02, Q + 1.40, "sombre", .008); boite("chaise_%d" % i, x + .1, x + .55, Y + 3.25, Y + 3.32, Q + .62, Q + 1.16, "sombre", .03)
        boite("comptoir", A + 8.6, A + 14.0, Y + 3.0, Y + 3.7, Q + .16, Q + 1.25, "bois_int", .02); boite("comptoir_h", A + 8.5, A + 14.1, Y + 2.9, Y + 3.8, Q + 1.25, Q + 1.31, be, .01)
        INT = []; ab = material("abat_c", (.70, .62, .48), .8, 0, Emission_Color=(*K.CHAUD, 1), Emission_Strength=1.6)
        for i, (x, w) in enumerate(((A + 3.4, 60.), (A + 9.9, 80.), (A + 12.8, 80.), (A + 19.6, 34.), (A + 23.2, 26.))):
            s = revol("susp_%d" % i, [(.05, .20), (.24, -.06), (.23, -.07)], ab, 24, 40); s.location = (x, Y + 2.7, zE - 1.05); tubes("fil_%d" % i, [((x, Y + 2.7, zE - .9), (x, Y + 2.7, zE - .3), .006)], mt("sombre"), 4); INT.append(lampe("POINT", (x, Y + 2.7, zE - 1.22), w * W_int, K.CHAUD, "int_%d" % i, .14))
        # vigie : dalle, vitres penchées vers le dehors, toit débordant, pupitre, quelqu'un debout
        a0, a1, b0, b1, zp, zh = VIGIE; e = .52; boite("vigie_dalle", a0 - .35, a1 + .35, b0 - .35, b1, zp - .32, zp, be, .02); boite("vigie_toit", a0 - e - .45, a1 + e + .45, b0 - e - .55, b1 + .5, zh, zh + .26, be, .03); boite("vigie_couv", a0 - e - .5, a1 + e + .5, b0 - e - .6, b1 + .55, zh + .26, zh + .31, "sombre", .01); boite("vigie_fond", a0, a1, b1 - .15, b1, zp, zh, "bois_int", 0); boite("vigie_sol", a0, a1, b0, b1, zp, zp + .02, material("sol_vigie", (.11, .10, .09), .5), 0); boite("vigie_plafond", a0 - e, a1 + e, b0 - e, b1, zh - .03, zh, material("plafond_v", (.40, .38, .34), .9), 0)
        bas = [(a0, b1), (a0, b0), (a1, b0), (a1, b1)]; hau = [(a0 - e, b1), (a0 - e, b0 - e), (a1 + e, b0 - e), (a1 + e, b1)]; S = []
        for j, m in enumerate((5, 7, 5)):
            for i in range(m + 1): u = i / m; q = lambda P, z: np.array((P[j][0] + (P[j + 1][0] - P[j][0]) * u, P[j][1] + (P[j + 1][1] - P[j][1]) * u, z)); S.append((q(bas, zp), q(hau, zh), .030 if 0 < i < m else .05))
            S += [((*bas[j], zp + .03), (*bas[j + 1], zp + .03), .04), ((*hau[j], zh - .04), (*hau[j + 1], zh - .04), .035)]; mesh("vigie_vitre%d" % j, [(*bas[j], zp), (*bas[j + 1], zp), (*hau[j + 1], zh), (*hau[j], zh)], [(0, 1, 2, 3)], mat("vitre"))
        tubes("vigie_montants", S, mt("sombre"), 6); boite("vigie_pupitre", a0 + 3.6, a1 - .7, b0 + 1.0, b0 + 1.75, zp, zp + .82, "sombre", .03)
        for i in range(3): r = boite("vigie_ecran%d" % i, a0 + 4.0 + i * 1.05, a0 + 4.7 + i * 1.05, b0 + 1.55, b0 + 1.60, zp + .92, zp + 1.36, "sombre", .01)
        INT.append(lampe("POINT", (a0 + 5.4, b1 - 2.2, zh - .42), 90.0 * W_int, K.CHAUD, "vigie_l", .16)); INT.append(lampe("POINT", (a0 + 2.0, b1 - 1.5, zh - .42), 70.0 * W_int, K.CHAUD, "vigie_l2", .16)); s = revol("vigie_susp2", [(.05, .16), (.20, -.04), (.19, -.05)], ab, 24, 40); s.location = (a0 + 2.0, b1 - 1.5, zh - .30); s = revol("vigie_susp", [(.05, .16), (.20, -.04), (.19, -.05)], ab, 24, 40); s.location = (a0 + 5.4, b1 - 2.2, zh - .30)
        if veilleur: silhouette((a0 + 2.75, b0 + .85, zp + .02), math.radians(180 - 14))
        # lettres et lampes de la façade
        if texte_: tx = texte("COSUMAF, le régulateur", K.LATO_G, 2.05, A + 1.62, Y - av - .11, zE + 1.12, mt("acier_lettres"), .085, .010, "cosumaf", 1.0, 12, 23.0)
        F_, em_ = [], emis("ampoule_facade", tuple(K.CHAUD), 0.0)
        for i, p in enumerate(P_FACADE(n)):
            c = revol("douille_f%02d" % i, [(.050, .13), (.060, .12), (.066, -.02), (.056, -.02)], mt("sombre"), 14, 40); c.location = tuple(p); b = revol("amp_f%02d" % i, [(.001, -.05), (.040, -.03), (.045, .0)], em_, 12, 50); b.location = tuple(p); b.visible_glossy = b.visible_diffuse = b.visible_shadow = False; F_.append(lampe("SPOT", tuple(p - np.array((0, 0, .06))), W, K.CHAUD, "facade_%02d" % i, .06, (p[0], Y - av, zE + 1.3), 124, 1.0))
        return dict(facade=F_, ampoule=em_, interieur=INT)
    _d = {}
    def _dos(i):
        if i not in _d or _d[i].name not in bpy.data.materials: _d[i] = material("dos_c%d" % i, ((.30, .30, .28), (.08, .13, .18), (.20, .09, .06), (.11, .16, .12), (.36, .30, .20), (.05, .06, .08))[i], .7)
        return _d[i]
    def silhouette(loc, rz):
        """quelqu'un, debout, les mains dans le dos : volumes simples, uniforme sombre, aucun visage"""
        r = link(bpy.data.objects.new("veilleur", None)); r.location = loc; r.rotation_euler[2] = rz; te, pe, ch = material("tenue_v", (.020, .024, .034), .9), material("peau_v", (.045, .028, .020), .7), material("chemise_v", (.10, .115, .14), .85)
        def el(nom, c, d, m, rot=(0, 0, 0)): bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=14, radius=1, location=c); q = bpy.context.object; q.name = "veil_" + nom; q.scale = d; q.rotation_euler = rot; q.data.materials.append(m); q.data.polygons.foreach_set("use_smooth", [True] * len(q.data.polygons)); q.parent = r; return q
        el("bassin", (0, 0, .98), (.165, .115, .15), te); el("buste", (0, .005, 1.24), (.185, .120, .27), ch); el("epaules", (0, 0, 1.43), (.225, .095, .085), ch); el("cou", (0, .01, 1.535), (.052, .055, .08), pe); el("tete", (0, .02, 1.655), (.076, .096, .118), pe); el("cheveux", (0, .005, 1.690), (.081, .098, .095), material("cheveux_v", (.008, .007, .007), .9)); q = tubes("veil_membres", [((sx * .085, 0, .96), (sx * .100, .01, .50), .078) for sx in (-1, 1)] + [((sx * .100, .01, .50), (sx * .105, 0, .07), .058) for sx in (-1, 1)] + [((sx * .215, 0, 1.40), (sx * .265, -.07, 1.13), .052) for sx in (-1, 1)] + [((sx * .265, -.07, 1.13), (sx * .055, -.155, 1.00), .043) for sx in (-1, 1)], te, 14); q.parent = r
        for sx in (-1, 1): el("pied%d" % sx, (sx * .110, .07, .045), (.048, .135, .045), material("souliers_v", (.010, .010, .011), .4))
        return r
    def reverberes(W=1.0):
        """trois petits candélabres sur le quai : une flaque de lumière chaude au pied de chacun. Rend les lampes"""
        O = []
        for i, (x, y, z, w) in enumerate(REVERBERES): x, y = x, y; tubes("candelabre_%d" % i, [((x, y + .55, QUAI_Z), (x, y + .55, z + .22), .045), ((x, y + .55, z + .22), (x, y + .02, z + .22), .028)], mt("sombre"), 10); r = revol("cloche_%d" % i, [(.05, .20), (.10, .17), (.22, .03), (.225, .0), (.21, .01)], mt("sombre"), 24, 40); r.location = (x, y, z); b = revol("globe_%d" % i, [(.001, -.05), (.07, -.02), (.085, .03), (.06, .09)], emis("globe", tuple(K.CHAUD), 9.0), 16, 50); b.location = (x, y, z); b.visible_glossy = b.visible_diffuse = b.visible_shadow = False; O.append(lampe("SPOT", (x, y, z - .06), w * W, K.CHAUD, "candelabre_l%d" % i, .08, (x, y - .3, 0), 142, .8))
        return O
    # ------------------------------------------------------------ les autres bateaux pilotes, au repos, sans nom
    def bateaux(liste=BATEAUX, cabine=(0, 1)):
        """copies du bateau pilote, coques d'autres couleurs, feux éteints ; cabine : rang de ceux où une petite lampe veille. Rend (racines, lampes)"""
        from bf_pilote import pilote
        P = pilote(texte_coque=False, lumiere=False); R, L_ = [], []; et = material("feu_eteint", (.10, .10, .11), .25)
        for o in P["objets"]:
            for k, m in enumerate(o.data.materials if hasattr(o.data, "materials") else []):
                if m and (m.name.startswith("feu_") or m.name.startswith("fanal_verre")): o.data.materials[k] = et
        tete = ("pil_buste", "pil_epaules", "pil_cou", "pil_tete", "pil_casquette", "pil_visiere", "pil_bras", "pil_potence"); jete = [o for o in P["objets"] if o in P["provisoire"] or o.name.startswith(tete)]; obj = [o for o in P["objets"] if o not in jete]      # ni lampe, ni personne à la barre
        for o in jete: bpy.data.objects.remove(o)
        for o in obj:                                                                       # bateaux plus petits que le nôtre : mât raccourci d'un tiers, il ne passe jamais devant les lettres de la façade
            if o.name.startswith("pil_mat"):
                for v in o.data.vertices: v.co.z = 2.9 + (v.co.z - 2.9) * .68 if v.co.z > 2.9 else v.co.z
            elif o.name.startswith(("pil_feu_blanc", "pil_feu_rouge", "pil_chapeau_")) and o.location.z > 2.9: o.location.z = 2.9 + (o.location.z - 2.9) * .68
            elif o.name.startswith("pil_chapeau_"):
                for v in o.data.vertices: v.co.z = 2.9 + (v.co.z - 2.9) * .68
        bleu = next(m for m in bpy.data.materials if m.name.startswith("coque_bleue"))
        for i, ((x, y), cap, c, e) in enumerate(liste):
            if i == 0: r, O = P["racine"], obj
            else:
                r = link(bpy.data.objects.new("bateau_%d" % i, None)); O = []
                for o in obj: q = link(o.copy()); q.parent = r; O.append(q)                              # copie liée : même maillage, mêmes biseaux
            m = bleu.copy(); m.name = "coque_%d" % i
            for n_ in m.node_tree.nodes:
                if n_.type == "MIX" and n_.data_type == "RGBA" and n_.blend_type == "MULTIPLY" and not n_.inputs[6].is_linked: n_.inputs[6].default_value = (*c, 1)
            for o in O:
                if o.name.startswith("coque"): o.material_slots[0].link = "OBJECT"; o.material_slots[0].material = m
            r.location = (x, y, 0); r.rotation_euler = (0, 0, math.radians(90 - cap)); r.scale = (e,) * 3; r["phase"] = float(i * 1.9); R.append(r)
            if i in cabine: l = area((-.35, .25, 2.80), (-.35, .45, 0), 1.5, 26.0, (1.0, .66, .36), "cabine_%d" % i, 180, .8); l.visible_glossy = False; l.parent = r; L_.append(l)
        return R, L_
    def balance(R, t, force=1.0):
        """les bateaux au repos bougent un peu avec l'eau"""
        for r in R: p = r["phase"]; r.location.z = force * .035 * math.sin(1.35 * t + p); r.rotation_euler[0] = force * math.radians(1.1) * math.sin(1.05 * t + p * 1.7); r.rotation_euler[1] = force * math.radians(.45) * math.sin(1.6 * t + p * .6)
    # ------------------------------------------------------------ le fond : colline sombre, arbres, palmiers
    def colline(arbres=True):
        g = rng0(12); X = np.linspace(-190, 260, 90); Y = np.array((76., 84, 96, 112, 132, 160, 200)); h = lambda x, y: 1.6 + (np.clip((y - 78) / 60, 0, 1) ** 1.3) * (9.5 + 5.5 * np.sin(x * .021 + 1.2) + 2.6 * np.sin(x * .063 + .4) + 1.2 * np.sin(x * .17)) * np.clip((x + 175) / 120, .12, 1); V_ = [(x, y, float(h(x, y))) for y in Y for x in X]; n = len(X); mesh("colline", V_, [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(len(Y) - 1) for i in range(n - 1)], mt("terre"), True)
        if not arbres: return
        import n10b_arbres as A_
        AR = [A_.arbre("arb%d" % i, 20 + i, r_, h_, p_, fin=.45, **k_) for i, (r_, h_, p_, k_) in enumerate(((4.2, 9.5, "sombre", dict(nl=22, plat=.8)), (3.6, 8.4, "okoume", dict(nl=20, plat=.75)), (4.6, 9.0, "clair", dict(nl=20, ouvert=.6, plat=.6))))]; q = []
        for _ in range(170): x = g.uniform(-170, 190); y = g.uniform(82, 150) if abs(x - 14) < 24 else g.uniform(74, 150); q.append((x, y, float(h(x, y)) - .5))
        q = np.array(q); scatter("arbres_fond", AR, q, g.uniform(0, 6.28, len(q)), g.uniform(.65, 1.25, len(q)))
        PA = [A_.palmier("coco%d" % i, 60 + i, h_, n_, lg, pe) for i, (h_, n_, lg, pe) in enumerate([(12.4, 27, (4.3, 5.2), (-1.0, -1.3)), (9.2, 25, (4.0, 4.9), (1.2, -.6)), (13.2, 28, (4.4, 5.3), (-1.8, -.4))])]
        for i, (k, x, y, r) in enumerate(((2, 33.5, 69.0, .3), (0, 37.2, 72.5, 1.9), (1, 31.2, 74.0, 4.0), (0, -3.6, 72.0, 2.6), (1, -7.4, 74.5, .8), (2, -11.0, 78.0, 5.0), (0, 44.0, 70.0, 3.3))): o = PA[k] if PA[k].name not in bpy.context.scene.objects else bpy.data.objects.new("coco_bis%d" % i, PA[k].data); link(o); o.location = (x, y, QUAI_Z - .1); o.rotation_euler[2] = r
