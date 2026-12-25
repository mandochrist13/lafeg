"""n7_familles.py : les familles du plan n7 « Derrière eux » (données seules : lues par la fabrique n7_proches.py, par la scène n7.py et par l'aperçu n7_ombres.py).
Repère d'un groupe : mètres, +X = droite de l'image, +Y = haut de l'image, soleil du côté -Y (bas de l'image). Une personne d'angle 0 fait face au soleil ; sa gauche est alors du côté +X.
Bras : "+" et "-" = bras du côté +X ou -X de l'image, ou "L" / "R" ; valeur = une pose de BRAS (n7_gens.py) ou ("main", (x, y, z)) = point de contact dans le repère du groupe."""
M = lambda x, y, z, **k: ("main", (x, y, z), k)
# morphologies : (genre, âge MakeHuman, muscle, poids, taille, proportions, cibles)
C = {
    "h1": (1, .55, .70, .55, .55, .60, {}), "h2": (1, .62, .74, .78, .50, .55, {"measure-shoulder-dist-incr": .35, "stomach-pregnant-incr": .12}), "h3": (1, .50, .55, .42, .66, .62, {}), "h5": (1, .52, .85, .60, .60, .60, {"measure-shoulder-dist-incr": .5}),
    "f1": (0, .52, .50, .50, .52, .55, {}), "f2": (0, .58, .55, .74, .46, .50, {"measure-hips-circ-incr": .5}), "f3": (0, .48, .55, .42, .60, .60, {}), "enceinte": (0, .48, .45, .55, .55, .55, {"stomach-pregnant-incr": 1.}),
    "gm": (0, .93, .38, .62, .40, .45, {"measure-hips-circ-incr": .4}), "gp": (1, .92, .42, .46, .50, .50, {}),
    "e12f": (0, .235, .5, .45, .5, .5, {}), "e12g": (1, .235, .5, .45, .5, .5, {}), "e8f": (0, .160, .5, .5, .5, .5, {}), "e8g": (1, .160, .5, .5, .5, .5, {}), "e4f": (0, .085, .5, .5, .5, .5, {}), "e4g": (1, .085, .5, .5, .5, .5, {}), "e2": (1, .040, .5, .6, .5, .5, {}), "bebe": (1, .0, .5, .6, .5, .5, {}),
}
DEB = dict(bassin=.012, pd=(.125, -.010, 12), pg=(.125, .010, 13), buste=(1, 0, 0), tete=(0, 6, 0))
def P(nom, c, H, x, y=0., a=0., hab="tshirt", **k): return {**DEB, "nom": nom, "c": c, "H": H, "x": x, "y": y, "a": a, "hab": hab, "bras": {"+": "long", "-": "long2"}, **k}
OUV = dict(casque=1, gilet=1, souliers="shoes03")
def jupe(bas, forme="evasee", ample=.30, plis=.05, robe=True): return dict(bas=bas, forme=forme, ample=ample, plis=plis, robe=robe)

GROUPES = {
    # 1. les deux parents et la petite aux couettes, main dans la main
    "parents": [
        P("parents_pere", "h1", 1.79, -.68, .03, -6, "chemise", **OUV, bras={"-": "long", "+": M(-.345, -.02, .775)}, bassin=-.018, pd=(.125, -.03, 14), pg=(.120, .01, 9), tete=(9, 10, 1)),
        P("parents_fille", "e8f", 1.24, 0., -.04, 3, "court_f", bras={"-": M(-.345, -.02, .775), "+": M(.335, -.02, .760)}, jupe=jupe(.40, ample=.42, plis=.07), coif="couettes", souliers="shoes06", pd=(.075, .0, 8), pg=(.080, -.02, 10), tete=(-8, 4, 2)),
        P("parents_mere", "f1", 1.66, .645, .02, 5, "court_f", bras={"-": M(.335, -.02, .760), "+": "long"}, jupe=jupe(.42, ample=.26), coif="chignon", souliers="shoes04", bassin=.018, pd=(.095, .0, 8), pg=(.105, -.05, 14), tete=(-12, 9, -2))],
    # 2. le bébé au dos
    "bebe": [
        P("bebe_garcon", "e8g", 1.15, -1.00, -.02, 6, "tee_g", court=.50, bras={"+": M(-.690, -.02, .745), "-": "long"}, coif="court", souliers="shoes05", pd=(.085, .01, 10), pg=(.085, -.02, 8), tete=(14, 0, 2)),
        P("bebe_pere", "h3", 1.80, -.36, .02, 8, "veste", **OUV, bras={"-": M(-.690, -.02, .745), "+": M(.385, -.150, 1.375, dans=1)}, bassin=.016, pd=(.130, .02, 16), pg=(.120, -.02, 8), tete=(20, 8, 0)),
        P("bebe_mere", "f2", 1.64, .42, .0, -78, "chemisier", bras={"L": "devant", "R": M(.095, .06, 1.050, dans=1)}, jupe=jupe(.10, "pagne", robe=False), coif="foulard", souliers="shoes04", bassin=.010, pd=(.075, .03, 6), pg=(.080, -.05, 8), buste=(5, 0, 0), tete=(6, 8, 0), bebe=1)],
    # 3. le petit sur les épaules
    "epaules": [
        P("epaules_fille", "e12f", 1.47, -.80, .02, 4, "femme", bras={"+": M(-.430, -.02, .800), "-": "hanche"}, coif="queue", souliers="shoes05", bassin=-.018, pd=(.105, -.03, 14), pg=(.095, .01, 8), tete=(16, -4, 2)),
        P("epaules_pere", "h5", 1.80, .0, .0, 0, "tshirt", **OUV, bras={"+": M(.215, -.190, 1.270, prise=1), "-": M(-.430, -.02, .800)}, bassin=.008, pd=(.150, .0, 14), pg=(.150, -.01, 14), buste=(-1, 0, 0), tete=(0, 6, 0), epaules=1),
        P("epaules_mere", "f3", 1.68, .74, .03, -8, "court_f", bras={"-": M(.360, -.05, 1.090, dans=1), "+": "long"}, jupe=jupe(.14, "droite", ample=.06, plis=.03), coif="tresses", souliers="shoes04", bassin=-.018, pd=(.095, -.03, 12), pg=(.090, .01, 8), tete=(-10, -6, -2))],
    # 4. la grand-mère, sa canne, sa fille ouvrière et le petit
    "canne": [
        P("canne_mamie", "gm", 1.54, -.62, .0, 4, "chemisier", bras={"-": M(-.945, -.16, .815, prise=1), "+": M(-.300, -.09, .985, dans=1)}, jupe=jupe(.09, "evasee", ample=.13, plis=.05, robe=False), coif="foulard_bas", souliers="shoes04", canne=(-.945, -.16), bassin=.006, pd=(.085, .02, 10), pg=(.085, -.03, 10), buste=(13, 0, 0), tete=(4, -6, 0)),
        P("canne_mere", "f1", 1.68, .02, .02, -3, "manches", **OUV, bras={"-": M(-.265, -.13, 1.035, dans=1), "+": M(.330, -.02, .735)}, coif="queue", bassin=-.016, pd=(.110, -.02, 12), pg=(.100, .01, 9), tete=(-14, 9, 0)),
        P("canne_petit", "e4g", 1.08, .625, .0, -4, "tee_g", court=.50, bras={"-": M(.330, -.02, .735), "+": "long2"}, coif="court", souliers="shoes06", pd=(.080, -.02, 10), pg=(.085, .01, 10), tete=(-16, 0, -2))],
    # 5. la future maman
    "attente": [
        P("attente_pere", "h1", 1.77, -.40, .02, 14, "polo", **OUV, bras={"-": "long2", "+": M(.225, -.06, 1.065, dans=1)}, bassin=.018, pd=(.130, .01, 16), pg=(.115, -.03, 6), tete=(26, 14, 2)),
        P("attente_mere", "enceinte", 1.67, .47, .0, -84, "court_f", bras={"L": M(.310, -.09, 1.185, dans=1), "R": "dos"}, jupe=jupe(.36, ample=.16, plis=.04), coif="afro", souliers="shoes04", bassin=.008, pd=(.085, .05, 8), pg=(.085, -.04, 8), buste=(-7, 0, 0), tete=(4, 16, 0))],
    # 6. trois générations : l'ouvrier, le petit, le grand-père au chapeau, la fillette
    "pepe": [
        P("pepe_pere", "h2", 1.75, -1.20, .02, -5, "salopette", **{**OUV, "gilet": 0}, bras={"-": "long", "+": M(-.865, -.02, .745)}, bassin=-.016, pd=(.140, -.03, 14), pg=(.135, .01, 12), tete=(12, 10, 0)),
        P("pepe_petit", "e4f", 1.02, -.575, -.03, 2, "court_f", bras={"-": M(-.865, -.02, .745), "+": M(-.300, -.02, .730)}, jupe=jupe(.36, ample=.46, plis=.07), coif="couettes", souliers="shoes06", pd=(.062, .0, 8), pg=(.064, -.01, 8), tete=(10, -4, 2)),
        P("pepe_pepe", "gp", 1.69, .02, .02, 4, "raye", bras={"-": M(-.300, -.02, .730), "+": M(.350, -.02, .755)}, coif="chapeau", souliers="shoes01", bassin=.010, pd=(.115, .0, 14), pg=(.115, -.02, 14), buste=(7, 0, 0), tete=(-6, 2, 0)),
        P("pepe_fille", "e8f", 1.30, .680, .0, -4, "femme", bras={"-": M(.350, -.02, .755), "+": "long"}, court=.62, coif="tresses", souliers="shoes05", bassin=-.010, pd=(.085, -.02, 12), pg=(.080, .01, 8), tete=(-12, 0, -2))],
    # 7. l'enfant qui fait signe
    "signe": [
        P("signe_mere", "f2", 1.65, -.655, .02, 4, "court_f", bras={"-": "long", "+": M(-.320, -.02, .790)}, jupe=jupe(.27, ample=.20, plis=.05), coif="foulard", souliers="shoes04", bassin=-.016, pd=(.105, -.04, 14), pg=(.095, .0, 8), tete=(10, 8, 1)),
        P("signe_pere", "h5", 1.79, .03, .03, 2, "manches", **OUV, bras={"-": M(-.320, -.02, .790), "+": M(.600, -.03, 1.060, dans=1)}, bassin=.016, pd=(.130, .0, 12), pg=(.130, -.03, 14), tete=(14, 10, 0)),
        P("signe_garcon", "e8g", 1.28, .760, -.02, 0, "tee_g", court=.50, bras={"-": "long", "+": "long2"}, coif="court", souliers="shoes05", bassin=.008, pd=(.095, .0, 12), pg=(.095, -.01, 12), tete=(0, -8, 0), signe=1)],
    # 8. l'ouvrière et ses deux enfants
    "ouvriere": [
        P("ouvriere_petite", "e4f", 1.05, -.610, -.02, 3, "court_f", bras={"-": "long", "+": M(-.310, -.02, .740)}, jupe=jupe(.36, ample=.44, plis=.07), coif="couettes", souliers="shoes06", pd=(.064, .0, 8), pg=(.064, -.02, 8), tete=(14, -4, 2)),
        P("ouvriere_mere", "f3", 1.70, .0, .02, 0, "salopette", **OUV, bras={"-": M(-.310, -.02, .740), "+": M(.330, -.02, .765)}, coif="chignon_bas", bassin=.014, pd=(.110, .01, 9), pg=(.115, -.03, 14), tete=(-12, 11, 0)),
        P("ouvriere_fils", "e8g", 1.33, .660, .02, -5, "manches", bras={"-": M(.330, -.02, .765), "+": "poche"}, coif="court", souliers="shoes05", bassin=-.012, pd=(.095, -.03, 14), pg=(.090, .01, 8), tete=(-14, 0, 0))],
    # 9. le petit dans les bras
    "bras": [
        P("bras_ado", "e12g", 1.52, -.730, .0, 5, "tshirt", bras={"-": "poche", "+": "long"}, coif="court", souliers="shoes05", bassin=-.018, pd=(.110, -.03, 14), pg=(.100, .01, 8), tete=(12, 2, 0)),
        P("bras_pere", "h2", 1.78, .0, .02, 0, "chemise", **OUV, bras={"-": M(-.520, -.05, 1.225, dans=1), "+": M(.255, -.250, 1.115, prise=1, d=(-.15, -1, .05), pole=(.6, .6, -1))}, bassin=-.022, pd=(.135, .0, 14), pg=(.135, -.02, 12), buste=(-1, -2, 0), tete=(18, 8, 0), porte=1),
        P("bras_mere", "f3", 1.67, .905, .0, -14, "femme", bras={"-": M(.385, .01, 1.300, dans=1), "+": "hanche"}, coif="chignon", souliers="shoes04", bassin=.018, pd=(.095, .01, 8), pg=(.105, -.04, 16), tete=(-16, 6, 0))],
    # 10. du plus grand à la plus petite
    "escalier": [
        P("escalier_pere", "h3", 1.82, -.985, .02, 0, "tshirt", **OUV, bras={"-": "long2", "+": M(-.650, -.02, .775)}, bassin=-.018, pd=(.125, -.03, 14), pg=(.120, .01, 9), tete=(14, 10, 0)),
        P("escalier_ado", "e12f", 1.50, -.330, .0, 2, "court_f", bras={"-": M(-.650, -.02, .775), "+": M(-.030, -.02, .720)}, jupe=jupe(.46, ample=.34, plis=.06), coif="queue", souliers="shoes05", bassin=.012, pd=(.085, .0, 8), pg=(.090, -.03, 12), tete=(8, 2, 0)),
        P("escalier_garcon", "e8g", 1.25, .260, -.02, -2, "tee_g", court=.52, bras={"-": M(-.030, -.02, .720), "+": M(.540, -.02, .690)}, coif="court", souliers="shoes06", pd=(.090, .0, 10), pg=(.090, -.02, 10), tete=(-10, 2, 0)),
        P("escalier_petite", "e4f", .98, .800, .0, -3, "court_f", bras={"-": M(.540, -.02, .690), "+": "long"}, jupe=jupe(.40, ample=.48, plis=.07), coif="couettes", souliers="shoes05", pd=(.060, .0, 8), pg=(.062, -.01, 8), tete=(-12, -6, -2))],
    # 11. le couple
    "couple": [
        P("couple_lui", "h1", 1.81, -.335, .02, 3, "polo", **OUV, bras={"-": "long", "+": M(.0, -.02, .805)}, bassin=-.020, pd=(.130, -.03, 14), pg=(.120, .01, 9), tete=(14, 9, 0)),
        P("couple_elle", "f3", 1.71, .330, .0, -4, "court_f", bras={"-": M(.0, -.02, .805), "+": "long2"}, jupe=jupe(.45, ample=.30, plis=.06), coif="afro", souliers="shoes04", bassin=.020, pd=(.092, .0, 8), pg=(.105, -.05, 16), tete=(-12, 2, -2))],
    # 12. deux ouvriers et leur petite
    "ensemble": [
        P("ensemble_elle", "f2", 1.66, -.640, .0, 3, "chemise", **OUV, bras={"-": "hanche", "+": M(-.320, -.02, .750)}, coif="tresses", bassin=-.018, pd=(.110, -.03, 14), pg=(.100, .01, 8), tete=(12, 11, 0)),
        P("ensemble_petite", "e4f", 1.13, .0, -.03, 0, "court_f", bras={"-": M(-.320, -.02, .750), "+": M(.325, -.02, .755)}, jupe=jupe(.40, ample=.44, plis=.07), coif="chignon", souliers="shoes06", pd=(.068, .0, 8), pg=(.068, -.02, 8), tete=(8, -4, 0)),
        P("ensemble_lui", "h5", 1.77, .665, .02, -3, "veste", **OUV, bras={"-": M(.325, -.02, .755), "+": "long"}, bassin=.020, pd=(.125, .01, 9), pg=(.130, -.03, 14), tete=(-12, 10, 0))],
}
def membres(g):
    """personnes d'un groupe ; « +nom » : une seule personne, debout à part"""
    return [{**next(p for q in GROUPES.values() for p in q if p["nom"] == g[1:]), "x": 0., "y": 0.}] if g[0] == "+" else GROUPES[g]
PERSONNES = [p for g in GROUPES.values() for p in g]; RANG = {p["nom"]: i for i, p in enumerate(PERSONNES)}; GROUPE_DE = {p["nom"]: g for g, L in GROUPES.items() for p in L}
