import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from f03_air import *
from f09_ecran import *
GRAIN = .010; BOUGE = True; V_ = lambda k, v: float(os.environ.get(k, v)); P_ = lire_page(FILM + "membre.png"); ANCRE = ((560 / 1500 - .5) * .0653, -.0042, (.5 - 2500 / 3227) * .1405)      # le champ « Prénom » : c'est là que se fait le point, sur la vitre (4,2 mm devant le milieu du téléphone : mesuré au milieu, le texte restait mou, puis « claquait » net à la seule image 149)
recompose = lambda E, voisines, f, lit=None: liseres(E, voisines, f, lit) if f < 156 else E      # images sautées : bords francs autour du téléphone (f09_ecran.py) ; dès que la mise au point passe aux dates, la méthode d'origine : la reprise y dédoublait la dernière lettre de « Connect »


P_ = encre(gras(P_), V_("CP", 1.3))      # les gris pâles du formulaire (« Ex: Charles ») un peu plus soutenus et d'un souffle plus gras : mêmes lettres, mais lisibles sur un téléphone


def fini(E, cam, f, d):
    w = E["rgb"].shape[1]; im = ecran_net(E, cam, f, d, "tel", P_, V_("FE", .95), w, lambda x: bloom(x, .06, (3, 9, 28, 80), 30), ancre=ANCRE); return etalonne(to_display(vignette(im, .25), "AgX - Medium High Contrast", V_("EXPO", .35)), V_("SAT", 1.04), .03)
