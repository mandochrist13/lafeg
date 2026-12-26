"""bf_gardiens_fab.py <gardien|gardienne> : les deux professionnels du plan A10, bras tendus vers l'optique → lib/bl/gens_<nom>.npz
Réutilise sans la modifier la fabrique commune (bl_gens_fab.py, bl_gens_tenues.py) : nouvelles poses de bras et tenues sobres."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bl_gens_fab as F, bl_gens_tenues as T, bl_gens_coiffes as co
H, FE = 1., 0.
PR = {2: (30, 40, 22), 3: (32, 44, 24), 4: (34, 44, 24), 5: (36, 44, 24)}                      # prise souple autour d'une poignée de trois centimètres
F.BRAS["manivelle"] = ((.105, -.395, 1.115), (.55, .35, -1), (-.25, .1, -1), (.05, -1, -.02), F.POING, F.POUCE_P)
F.BRAS["cadre"] = ((.150, -.420, 1.345), (.75, .15, -1), (-.75, -.65, 0), (-.05, -.45, .90), PR, F.POUCE)
F.BRAS["bord"] = ((.215, -.300, 1.010), (.8, .5, -.4), (-.2, 0, -1), (-.10, -1, -.12), F.REL, F.POUCE)
GENS = {
    "gardien": dict(corps=dict(genre=H, age=.57, muscle=.60, poids=.50, H=1.79), souliers="shoes03", lampe=None, pose=dict(dx=.010, pd=(.120, -.120, 10), pg=(.125, .085, 16), buste=(7, 0, 7), tete=(-3, -9, 0), bg="long2", bd="manivelle", ouvre=6)),
    "gardienne": dict(corps=dict(genre=FE, age=.55, muscle=.52, poids=.50, H=1.70, prop=.60), souliers=None, lampe=None, pose=dict(dx=-.012, pd=(.092, .030, 9), pg=(.090, -.060, 8), buste=(3, 0, -7), tete=(4, -10, 0), bg="cadre", bd="long", ouvre=4)),
}


def tenue_gardien(p, nom, c):
    """veste de travail droite à col, pantalon de toile, souliers"""
    pt = F.pantalon(p, dict(ceinture=1.035, tour=.43, genou=.47, bas=.022, ampleur=1.03)); p.pant = (pt["v"], pt["f"]); F.piece(p, "pantalon", pt["v"], pt["f"], F.uv_pantalon(p, pt), "toile_sombre", 1, .0016, bo=pt["bo"])
    A = F.haut(p, dict(nom="veste", manche=1.93, souche=.42, bout=.064, aise=.016, aise_bras=.013, bas=.800, tour=1.14, ouvert=.5, encolure=(.078, .070, -.004), raide=5., tension=32, cis=14, masse=.40, aise_corps=.020, plis=(.006, 7), NF=72, doux=3)); F.piece(p, "veste", A["v"], A["f"], F.uv_haut(p, A), "veste", 1, .0026, **T.attributs(p, A)); p.haut = A
    v, f, u, bo = co.col_chemise(A["v"], A["f"], None, T.cou_axe(p)); F.piece(p, "col", v, f, u, "veste", 1, .0022, bo=bo); T.souliers(F, p, "cuir_noir", "toile_noire")
    F.corps_visible(p, T.tete_cou(p) | T.bras_nus(p, p.L1 + .80 * p.L2)); F.ecrire(p, nom)


def tenue_gardienne(p, nom, c):
    """la tenue de la conseillère (tailleur sobre, chignon), sans le dossier"""
    e = F.ecrire
    def sans(p_, nom_, **k): p_.pieces = [q for q in p_.pieces if q["nom"] != "dossier"]; e(p_, nom_, **k)
    F.ecrire = sans; T.tenue_conseillere(F, p, nom, c); F.ecrire = e


if __name__ == "__main__":
    for nom in sys.argv[sys.argv.index("--") + 1:]:
        c = GENS[nom]; p = F.creer(c); p.pieces = []; p.pant = p.sac = None; F.poser(p); F.tete_lisse(p); globals()["tenue_" + nom](p, nom, c)
