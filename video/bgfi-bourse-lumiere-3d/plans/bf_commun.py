"""BGFIBourse « Le port, la nuit » : ce que partagent TOUS les plans (Blender, finition, son). numpy seulement.
Temps du film en secondes, 24 images/s. L'image f d'un plan (la première est 1) est à l'instant temps(plan, f)."""
import math, os
import numpy as np
RACINE = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); LIB = os.path.join(RACINE, "lib"); FPS = 24
# ---------------------------------------------------------------- plans : début (s), durée (s)
PLANS = {"a01": (0.00, 5.75), "a02": (5.75, 4.00), "a03": (9.75, 9.75), "a04": (19.50, 6.50), "a05": (26.00, 5.50), "a06": (31.50, 5.50), "a07": (37.00, 2.50), "a08": (39.50, 3.25), "a09": (42.75, 2.25), "a10": (45.00, 4.50),
         "a11": (49.50, 2.50), "a12": (52.00, 6.25), "a13": (58.25, 3.25), "a14": (61.50, 8.00), "a15": (69.50, 2.75), "a16": (72.25, 7.00), "a17": (79.25, 3.00), "a18": (82.25, 3.75), "a19": (86.00, 10.00)}
def images(plan): return int(round(PLANS[plan][1] * FPS))
def temps(plan, f): return PLANS[plan][0] + (f - 1) / FPS
def image(plan, t): return 1 + (t - PLANS[plan][0]) * FPS
# ---------------------------------------------------------------- voix : début de chaque phrase, et instants (absolus) des mots qui commandent l'image
VOIX = {"L01": 2.00, "L02": 6.05, "L03": 12.28, "L04": 20.05, "L05": 26.38, "L06": 32.03, "L07": 39.71, "L08": 49.91, "L09": 61.69, "L09b": 72.66, "L10": 82.57}
_M = {"L01": dict(nuit=.30, leve=1.08, etoiles=1.79, chemin=2.80), "L02": dict(chaque=1.41, epargne=1.77, lumiere=2.84, seule=4.00, peu=4.86), "L03": dict(reunies=.12, financent=1.53, entreprises=2.86, etats=4.00, usines=5.21, routes=5.53, logements=6.32),
      "L04": dict(rencontrent=.31, bourse_commune=1.04, six=1.94, cemac=2.62, bvmac=3.49, douala=4.10), "L05": dict(acceder=.45, intermediaire=1.71, agree=2.34, regulateur=2.98, cosumaf=4.03), "L06": dict(cet_intermediaire=.30, bgfi=1.32, bourse=2.04, societe=2.39, groupe=3.45, bank=4.34, elle=5.14, agreee=5.52, an2006=6.28),
      "L07": dict(transmet=.29, execute=.81, ordres=1.49, achat=1.84, vente=2.53, conserve=3.34, titres=3.81, securite=4.28, rassemble=5.66, epargne2=6.02, opc=7.27, geres=8.04, professionnels=8.58), "L08": dict(conseille=.49, objectifs=1.41, accompagne=2.41, entreprises2=3.04, etats2=3.83, levent=4.31, fonds=4.78, plus_de=5.71, mille600=6.15, milliards=6.82, vingt=8.95, operations=9.10, reference=9.85, cemac2=10.45),
      "L09": dict(conduit=.46, entree=.81, holding=1.67, corporation=2.36, maison_mere=3.67, quarante5=5.20, milliards45=6.27, leves=7.35, souscripteurs=8.69, vingt4=9.38, pays=9.72), "L09b": dict(an2026=.36, deuxieme=1.59, augmentation=1.86, mobilise=3.59, plus_de_cent=4.04, milliards100=4.57, public=6.16, detient=6.59, dix=7.76, capital=8.43), "L10": dict(bgfi10=.12, bourse10=.78, votre=1.61, partenaire=1.78, avenir=2.45)}
MOTS = {m: VOIX[l] + t for l, d in _M.items() for m, t in d.items()}
# ---------------------------------------------------------------- l'horloge de l'étoile : un tour en 12 s, huit faisceaux (quatre forts, quatre faibles)
T_FORT, PAS = 1.80, 3.00                       # éclat FORT à 1,8 + 3k secondes ; éclat faible au milieu, à 3,3 + 3k. C'est aussi la mesure de la musique (80 battements/minute, premier temps sur l'éclat fort)
def angle(t): return 2 * math.pi / 12 * (t - T_FORT)                        # radians ; 0 (modulo 90°) = un faisceau fort est face à nous
def eclat(t, largeur=.16, traine=.42):
    """(fort, faible) de 0 à 1 : ce que l'œil reçoit quand un faisceau passe sur nous ; montée brève, traîne douce"""
    def g(u): u = (u + PAS / 2) % PAS - PAS / 2; return math.exp(-(u / largeur) ** 2) if u < 0 else math.exp(-(u / (largeur * 1.2)) ** 2) * .72 + math.exp(-u / traine) * .28
    return g(t - T_FORT), g(t - T_FORT - PAS / 2)
# ---------------------------------------------------------------- couleurs (linéaires, Rec.709)
BLANC = np.array((.80, .90, 1.00)); CHAUD = np.array((1.00, .60, .26))       # l'étoile ; les petites lampes. RIEN d'autre n'éclaire la nuit (sauf feux rouges et verts du port, petits)
NUIT = np.array((.16, .28, .56)); NUIT_FORCE = .035                          # voûte de nuit (monde Blender)
def lin(r, v, b): return tuple(((c / 255 + .055) / 1.055) ** 2.4 if c / 255 > .04045 else c / 255 / 12.92 for c in (r, v, b))
BLEU_LOGO, SAUGE_LOGO = lin(22, 98, 131), lin(203, 211, 167)                  # pavé bleu et pavé sauge du logo officiel, relevés sur le fichier (le bleu va de 29,109,143 en haut à 0,69,96 en bas ; la sauge de 210,218,173 à 176,186,146)
# ---------------------------------------------------------------- polices (converties pour Blender)
P_ = LIB + "/bl/polices/"; TENOR, LATO, LATO_G, LATO_N = P_ + "TenorSans-400.ttf", P_ + "Lato-400.ttf", P_ + "Lato-700.ttf", P_ + "Lato-900.ttf"
# ---------------------------------------------------------------- géographie du film : la mer est toujours à GAUCHE, la terre à DROITE (comme sur le logo) ; on avance de gauche à droite
# repère du port, en mètres : x vers la terre (est), y vers le nord, z au-dessus de l'eau. Le phare est au nord, l'entrée du port au sud.
PHARE = (0.0, 0.0); H_FEU = 34.0                                             # pied du phare, hauteur du feu
# ---------------------------------------------------------------- l'étoile du logo (rayon 1, grandes branches en croix, petites en diagonale)
A_, C_, D_ = .0964, .2045, .467
ETOILE = np.array([(0, 1), (A_, C_), (D_, D_), (C_, A_), (1, 0), (C_, -A_), (D_, -D_), (A_, -C_), (0, -1), (-A_, -C_), (-D_, -D_), (-C_, -A_), (-1, 0), (-C_, A_), (-D_, D_), (-A_, C_)], float)
