# A05 « La passe est fermée » (26,00 → 31,50 s, 132 images)
Fichiers : `bf_passe.py` (le décor, partagé avec A07), `bf_a05_commun.py` (caméra, horaires, étoile, lampes), `bf_a05.py` (scène), `bf_a05_fini.py` (ciel, brume, reflets, faisceaux, sortie du blanc).

## Rendu final
1. `./rendu.sh bf_a05 1-132 2 1600x670 10 3000` : une image sur deux (67 images). Vérifié en taille finale sur l'image 72, au moment où l'appareil va le plus vite (71 et 73 calculées, 72 refaite et comparée à la vraie) : écart moyen 0,7 %, trois à quatre fois moins qu'entre deux images voisines ; seulement des marches d'un pixel sur les fins garde-corps des tourelles, invisibles sans agrandir. En petite taille (640x268) ces marches se voient : ne pas juger le pas de 2 sur une petite épreuve.
2. En même temps : `venv/bin/python tools/suivi.py bf_a05 1-132 --pas 2 --part 0/2` et `--part 1/2`.
Pas de saut de quatre : le faisceau traverse le panneau en huit images et ses lampes s'allument en trois.

## À savoir
- Épreuve : `./ep.sh bf_a05 5,48,68,106 960x402 9`. Sans une partie du décor : `SANS=mer,rocs,arbres,bateaux`.
- Ordre de lecture (`C.ordre(t)`, dans la scène et dans la brume) : le panneau d'abord, le régulateur ensuite. Éclat faible sur le panneau à 27,3, éteint avant la façade ; éclat fort sur le panneau à 28,8 puis sur la façade à 29,55 ; plus de faisceau avant 28,2 sauf celui de 27,3.
- Étoile hors champ, derrière nous à droite. Deux projecteurs (`etoile_fort`, `etoile_faible`), posés par `pose_etoile(t)` : chaque faisceau garde sa hauteur, rien ne saute. Raccord avec A06 : après la façade, le faisceau traverse un banc de brume et repart en haut à droite (images 110 à 128, `depart(t)`, en finition ; sans effet avant l'image 108 ni sur A07), du côté où l'étoile apparaît dans A06.
- Panneau allumé à 27,84 (« intermédiaire » 28,09) ; façade de gauche à droite à 29,36 (« régulateur »). Arrêt devant les flotteurs à 30,45. Sortie du blanc : six images, puis un reste de voile qui s'efface jusqu'à la neuvième (`blanc(t)`).
- Faisceaux de la brume : `rayons()` étroits (ouverture 0,30 degré) et nets, cachés par `ecran()` (médiane 5 x 5 de la distance : pas de marches d'escalier au bord des objets, pas de fourmis sur les vitres) ; `proche()` ne sert plus qu'à la brume.
- Reflets : 4e sortie de `feux()` = part reflétée ; .10 pour le cordon (sinon ses traînées pèsent plus que ses lanternes), 0 pour la lanterne que le musoir cache.
- Ni bouée ni objet de sauvetage : garde-corps nus. Écrans des trois feux noirs (la lampe de couleur les ignore), rayon 0,36 m, cœur vif et centré.
- Réglages de lumière par variable : `LUNE` 2.0, `CLAIR` .62, `REPOS` .34 (clarté de la brume entre deux éclats), `EXPO` .3.
- `bf_passe.py` : `Cordon().place(t, ouverture)` (0 fermé → 1 ouvert), `signaux()` + `colore(S, k)` (0 rouge, .5 éteint, 1 vert). Finition : `feux(t, ouv, vert)` donne toutes les petites lampes, `decor(E, cam, t, ouv, vert)` l'image linéaire du port vue d'une autre caméra.
- Mesures en 1600x670, 10 échantillons : 58 s de processeur par image (trois images de suite, 76 s d'attente chacune, machine chargée à 12), 65 s pour une image seule avec la construction du décor, 1,5 Go au plus. Finition 4 s de processeur, 6 à 10 s d'attente.
