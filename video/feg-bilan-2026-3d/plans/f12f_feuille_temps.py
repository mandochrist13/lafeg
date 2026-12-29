"""f12f_feuille_temps.py : les instants et les cotes de f12f_feuille (lus par la scène ET par la finition). Image = secondes x 24."""
DEPART_A = 22             # la feuille de gauche part (0,9 s)
TOC1 = 35                 # première rencontre : gauche contre milieu (1,45 s)
DEPART_C = 31             # la feuille de droite part
TOC2 = 47                 # deuxième rencontre : droite contre milieu (1,95 s)
COUP0, COUP1 = 65, 74     # le petit coup net : les trois feuilles n'en font plus qu'une (2,7 à 3,1 s)
DERNIERE = 132            # 124 images (5,167 s) + 8 de marge ; les gestes ne bougent pas, l'image tient ensuite, calme
LF, HF = 112., 158.6      # une feuille (mm)
