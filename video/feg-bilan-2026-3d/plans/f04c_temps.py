"""f04c_temps.py : les instants de f04c_texte (images, 24 i/s), partagés par le plan et par la fabrique de la page.
Voix (secondes dans le plan, montage/edl.py du 28 décembre) : « Autour du Guichet unique, des gens du métier ont dit comment on importe vraiment » 0,35 à 4,6 ; « L'administration a écouté » 4,95 à 6,2 ; « Le texte a été corrigé » 6,55 à 7,7 ; « Parce qu'ils étaient là » 9,2 à 9,9 ; fin du plan 11,5."""
TE = 143                    # la pointe du crayon entre par le haut, à droite
TB0, TB1 = 167, 187         # elle barre quelques mots
TC0, TC1 = 193, 200         # signe d'insertion sous la ligne
TM0, TM1 = 206, 214         # le même signe, dans la marge
TS = 215                    # la main le lâche : il tombe, et reste couché en travers du bord de la feuille
TP_ = 220                   # il touche la table
R0, R1 = 201, 262           # la caméra recule et monte, d'un seul geste (on ne le sent qu'à partir de 206) ; les gens entrent de 229 à 239, sur « Parce qu'ils étaient là » ; presque immobile dès 254
GL1, GL2 = (20, 44), (66, 92)   # deux autres feuilles glissent sur la table, venues de la gauche, puis de la droite
LIGNE, BARRE = 4.4, (-24., 30.)   # ligne barrée (mm depuis le centre de la feuille), abscisses souhaitées
