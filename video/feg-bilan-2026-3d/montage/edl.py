"""edl.py : le montage du film. PLANS (nom, durée en s) dans l'ordre ; VOIX (plan, instant dans le plan, début et fin dans la prise, texte). Une image = 1/24 s ; toutes les coupes tombent sur une image."""
IPS = 24
JUIN = (131, 182, 98); JA, JB = JUIN[0] / 24, (JUIN[0] + JUIN[1]) / 24                                                      # le plan de juin : images de f12a3 (les deux fauteuils), f12b4 (le rapport, trois nuits ; version 4 : la vraie couverture), f12c3 (quarante éclats)
PLANS = [("f01_meche", 5.0), ("f02_nuit", 6.5), ("f02b_perce", 4.5), ("f03_salle", 10.0), ("f04_charniere", 3.625), ("f04b_mer", 2.625), ("f04c_texte", 11.5), ("f05_prise", 1.625), ("f05b_table", 3.0), ("f06_cale", 1.625), ("f06b_table", 3.0),
         ("f07_points", 15.625), ("f08_mur", 4.5), ("f09_guide", 5.0), ("f10_cv", 4.75), ("f11_salles", 6.5), ("f12_juin", sum(JUIN) / 24), ("f12g_declaration", 95 / 24), ("f12d_route", 160 / 24), ("f12e_bateau", 95 / 24), ("f12f_feuille", 124 / 24), ("f13_dernier", 7.5), ("f14_lampe", 4.0), ("f15_gabon", 14.5), ("f17_table", 7.5), ("f18_charles", 8.5), ("f19_place", 10.0), ("f21_voeux", 514 / 24), ("f20_president", 540 / 24)]
VOIX = [
    ("f02_nuit", .55, 0.00, 2.13, "Toute l’année 2026, à Libreville,"), ("f02_nuit", 2.82, 2.42, 3.91, "mes voisins se sont posé la question."), ("f02_nuit", 4.95, 4.80, 5.80, "Le jour, les commandes."),
    ("f02b_perce", .15, 6.33, 6.80, "Le soir,"), ("f02b_perce", .95, 7.25, 8.39, "toujours la même planche."), ("f02b_perce", 2.75, 9.09, 10.20, "Un point après l’autre."),
    ("f03_salle", .60, 11.05, 12.75, "La Fédération des Entreprises du Gabon, elle,"), ("f03_salle", 2.55, 13.08, 14.84, "allait d’une table à l’autre."), ("f03_salle", 5.20, 15.48, 16.81, "Un point après l’autre."), ("f03_salle", 7.15, 17.59, 19.69, "Et moi, je me demandais ce qu’elle fabriquait."),
    ("f04_charniere", .45, 20.63, 21.52, "Eh bien, elle parlait de moi."), ("f04_charniere", 2.30, 22.23, 23.10, "De mes charnières,"), ("f04b_mer", .45, 23.67, 24.51, "qui arrivent par la mer."),
    ("f04c_texte", .35, 25.59, 29.83, "Autour du Guichet unique, des gens du métier ont dit comment on importe vraiment."), ("f04c_texte", 4.95, 31.22, 32.45, "L’administration a écouté."), ("f04c_texte", 6.55, 33.32, 34.48, "Le texte a été corrigé."), ("f04c_texte", 9.20, 35.59, 36.29, "Parce qu’ils étaient là."),
    ("f05_prise", .45, 37.29, 37.89, "De mon courant,"), ("f05b_table", .35, 38.49, 39.84, "avec la réforme de l’électricité."), ("f06_cale", .45, 40.74, 41.37, "De mon crédit,"), ("f06b_table", .35, 42.05, 43.96, "avec la banque centrale et la Banque mondiale."),
    ("f07_points", .30, 45.02, 45.73, "De mes papiers,"), ("f07_points", 1.25, 46.25, 47.49, "avec la nouvelle Fiche unique."), ("f07_points", 3.35, 48.46, 49.21, "De mes économies :"), ("f07_points", 4.35, 49.84, 51.13, "apprendre à investir."), ("f07_points", 6.35, 51.99, 53.17, "De mes copeaux, même :"), ("f07_points", 7.80, 53.88, 55.83, "la responsabilité des entreprises."), ("f07_points", 10.30, 56.49, 57.34, "De mes idées,"), ("f07_points", 11.45, 58.30, 59.38, "avec les créateurs d’avenir,"), ("f07_points", 12.75, 59.75, 60.67, "puis Kimba Connect."),
    ("f08_mur", .60, 61.51, 63.07, "Et puis elle fabriquait, elle aussi :"), ("f08_mur", 2.70, 63.78, 64.40, "des outils."),
    ("f09_guide", .35, 65.42, 66.20, "Un Guide numérique :"), ("f09_guide", 2.10, 66.97, 67.76, "une loi à vérifier,"), ("f09_guide", 3.50, 68.47, 69.11, "une banque à trouver."),
    ("f10_cv", .30, 69.81, 70.46, "Une CVthèque,"), ("f10_cv", 1.20, 70.97, 71.71, "réservée aux membres :"), ("f10_cv", 2.55, 72.24, 73.88, "du stagiaire à l’ingénieur."),
    ("f11_salles", .30, 74.69, 75.17, "Des salles,"), ("f11_salles", 1.05, 75.82, 76.66, "à réserver en ligne."), ("f11_salles", 2.75, 77.47, 79.06, "Le tout sans quitter l’établi."), ("f11_salles", 4.75, 79.72, 80.94, "Du temps rendu au métier."),
    # ---- version 3 (30 décembre) : le passage du Haut Conseil et du rapport, redit d'une seule traite, plus posé ; la FEG et le Gouvernement y sont nommés
    ("f12_juin", .30, 0.360, 1.860, "En juin, avec l’État,"), ("f12_juin", 2.10, 2.660, 5.670, "la FEG a coprésidé les travaux du Haut Conseil pour l’Investissement."),
    ("f12_juin", JA + .80, 6.475, 8.451, "Son président a remis le rapport au Gouvernement."), ("f12_juin", JA + 3.25, 9.267, 9.937, "Trois jours après,"), ("f12_juin", JA + 4.55, 10.753, 12.924, "le Conseil des ministres approuvait la feuille de route."),
    ("f12_juin", JB + .30, 13.735, 14.545, "Puis son forum,"), ("f12_juin", JB + 1.34, 15.345, 16.705, "et ses quarante recommandations."),
    # ---- version 4 : la Déclaration de Libreville, sortie du forum
    ("f12g_declaration", .20, 8.389, 10.007, "Il en est sorti un texte :"), ("f12g_declaration", 2.13, 10.418, 11.886, "la Déclaration de Libreville."),
    # ---- version 2 : début et fin dans la prise indiquée par PRISE
    ("f12d_route", 1.05, 2.21, 4.01, "Et la feuille de route a pris la route."), ("f12d_route", 3.50, 4.95, 7.33, "Pour mon bois, une compagnie nationale de transport."),
    ("f12e_bateau", .45, 8.05, 8.76, "Pour mes charnières,"), ("f12e_bateau", 1.50, 9.42, 10.58, "une compagnie de navigation."),
    ("f12f_feuille", .20, 11.48, 12.98, "Pour mon atelier, des contrôles groupés."), ("f12f_feuille", 2.08, 13.832, 16.77, "Pour les salaires : une seule déclaration, au lieu de trois."),
    ("f13_dernier", .55, 94.07, 95.17, "Et le 24 décembre,"), ("f13_dernier", 1.90, 95.39, 98.06, "le Gouvernement et la FEG ont signé un accord-cadre,"), ("f13_dernier", 5.40, 98.45, 99.97, "ouvert à toutes les entreprises."),
    ("f14_lampe", .95, 100.74, 101.86, "Ce soir-là, j’ai éteint la lampe."),
    ("f15_gabon", 1.05, 102.57, 103.37, "Un point, tout seul,"), ("f15_gabon", 2.15, 103.68, 104.20, "ça ne dit rien."), ("f15_gabon", 5.50, 104.98, 105.93, "Tous les points ensemble,"), ("f15_gabon", 7.80, 106.31, 106.87, "c’est un pays."), ("f15_gabon", 10.38, 107.43, 108.22, "Voilà ce que je fabriquais :"), ("f15_gabon", 11.68, 108.83, 109.27, "une chaise."), ("f15_gabon", 13.50, 110.14, 110.59, "Et la FEG ?"),
    ("f17_table", .35, 111.13, 111.70, "Une table."), ("f17_table", 1.55, 111.92, 113.67, "Plus de mille entreprises autour,"), ("f17_table", 4.45, 114.22, 115.93, "et chacune a apporté sa chaise."),
    ("f18_charles", .50, 116.45, 116.99, "Moi, c’est Charles."), ("f18_charles", 1.80, 117.59, 118.14, "Je suis l’exemple,"), ("f18_charles", 2.72, 119.80, 120.74, "dans le formulaire de la FEG."), ("f18_charles", 6.55, 121.49, 122.84, "Les rendez-vous, eux, sont vrais."),
    ("f19_place", .50, 123.42, 124.77, "Alors, suivez l’exemple."), ("f19_place", 2.70, 125.33, 126.21, "En 2027,"), ("f19_place", 3.80, 126.52, 127.46, "on parlera encore de vous."), ("f19_place", 5.25, 128.32, 129.11, "Autant que ce soit avec vous."), ("f19_place", 8.00, 129.63, 130.48, "Apportez votre chaise."),
    # ---- la nuit du réveillon, une seule prise : Charles répond à sa voisine (« Mais qu'est-ce qu'il fabrique encore ? ») ; les mots de la FEG viennent dans sa réponse, sans être annoncés ni écrits
    ("f21_voeux", 2.38, 0.360, 1.480, "De notre table à la vôtre :"), ("f21_voeux", 3.88, 2.240, 2.980, "joyeuses fêtes,"), ("f21_voeux", 4.93, 3.780, 4.260, "et bonne année !"), ("f21_voeux", 8.23, 5.060, 5.900, "Une chaise de plus."),
    ("f21_voeux", 10.18, 6.700, 8.790, "Pour bâtir ensemble une économie forte,"), ("f21_voeux", 12.65, 9.590, 11.650, "pour garantir la souveraineté nationale."), ("f21_voeux", 16.23, 12.455, 13.633, "Rendez-vous en 2027."),
    # ---- le film finit sur le président de la FEG (version 4)
    ("f20_president", .75, 131.48, 132.38, "Alain-Claude Kouakoua,"), ("f20_president", 1.85, 132.75, 133.60, "président de la FEG :"), ("f20_president", 4.15, 135.01, 136.30, "« Vous pouvez avoir des artisans,"), ("f20_president", 5.70, 136.94, 138.33, "des petites et moyennes entreprises."), ("f20_president", 7.65, 139.12, 140.89, "L’adhésion est ouverte à tout le monde. »"), ("f20_president", 10.45, 141.74, 142.48, "« Venez à la FEG."), ("f20_president", 11.85, 143.21, 143.90, "Ne restez pas seuls. »")]
# la voisine : (plan, instant, prise, fin de la réplique dans la prise, texte des sous-titres). La première, derrière le mur, déborde sur le plan 2 ; la seconde, à la fenêtre, la nuit du réveillon
VOISINE = [("f01_meche", 3.55, "voix/essais/voisine-Gacrux.wav", 1.80, "« Mais qu’est-ce qu’il fabrique ? »"), ("f21_voeux", 5.93, "voix/v2/voisine-Gacrux-1.wav", 1.95, "« Mais qu’est-ce qu’il fabrique encore ? »")]
# phrases enregistrées dans une autre prise que film-Algenib-1.wav : texte exact → fichier de voix/ ; leurs début et fin (dans VOIX) sont ceux de cette prise
_R, _J, _F, _D = "v2/route-monte.wav", "v3/juin-2-pose.wav", "v3/fin-2-pose.wav", "v4/decl-2.wav"
PRISE = {x: _R for x in ("Et la feuille de route a pris la route.", "Pour mon bois, une compagnie nationale de transport.", "Pour mes charnières,", "une compagnie de navigation.", "Pour mon atelier, des contrôles groupés.", "Pour les salaires : une seule déclaration, au lieu de trois.")}
PRISE.update({x[4]: _J for x in VOIX if x[0] == "f12_juin"}); PRISE.update({x[4]: _F for x in VOIX if x[0] == "f21_voeux"})      # version 3 : une seule prise pour chacun des deux passages
PRISE.update({x[4]: _D for x in VOIX if x[0] == "f12g_declaration"})      # version 4


def debuts():
    t, D = 0., {}
    for n, d in PLANS: D[n] = (round(t * IPS) / IPS, d); t += d
    return D, t
if __name__ == "__main__":
    D, T = debuts(); print("durée %.2f s" % T); fin = -1
    for p, r, a, b, x in VOIX:
        t = D[p][0] + r; print("%7.2f %7.2f  %-13s %5.2f/%5.2f %s%s" % (t, t + b - a, p, r + b - a, D[p][1], x, "   <<< chevauche" if t < fin + .10 else "")); fin = t + b - a
