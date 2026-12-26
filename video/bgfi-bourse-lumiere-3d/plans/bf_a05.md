# A05 « La passe est fermée » (26,00 → 31,50 s, 132 images)
Fichiers : `bf_passe.py` (le décor, partagé avec A07), `bf_a05_commun.py` (caméra, horaires, étoile, lampes), `bf_a05.py` (scène), `bf_a05_fini.py` (ciel, brume, reflets, faisceaux, sortie du blanc).

## Rendu final
1. `./rendu.sh bf_a05 1-132 2 1600x670 10 3000` : une image sur deux (67 images). Vérifié sur 14 images réparties dans le plan (sortie du blanc, éclat, lampes, fin), l'image 65 en 960x402 et les autres en 480x201, aucune en taille finale : l'écart avec la vraie image reste inférieur à celui de deux images voisines ; pas de lettre dédoublée, seulement un contour un peu plus dur sur les rochers du premier plan.
2. En même temps : `venv/bin/python tools/suivi.py bf_a05 1-132 --pas 2 --part 0/2` et `--part 1/2`.
Pas de saut de quatre : le faisceau traverse le panneau en huit images et ses lampes s'allument en trois.

## À savoir
- Épreuve : `./ep.sh bf_a05 5,48,68,106 960x402 9`. Sans une partie du décor : `SANS=mer,rocs,arbres,bateaux`.
- Étoile hors champ, derrière nous à droite : éclat fort sur le panneau à 28,8, sur la façade à 29,55 ; faibles 27,3 et 30,3. Deux projecteurs (`etoile_fort`, `etoile_faible`), posés par `pose_etoile(t)` : chaque faisceau garde sa hauteur, rien ne saute. À la dernière image le faisceau fort arrive au-dessus de nous : A06 enchaîne sur lui.
- Panneau allumé à 27,84 (« intermédiaire » 28,09) ; façade de gauche à droite à 29,36 (« régulateur »). Arrêt devant les flotteurs à 30,45. Sortie du blanc : six images, puis un reste de voile qui s'efface jusqu'à la neuvième (`blanc(t)`).
- Réglages de lumière par variable : `LUNE` 2.0, `CLAIR` .62, `REPOS` .34 (clarté de la brume entre deux éclats), `EXPO` .3.
- `bf_passe.py` : `Cordon().place(t, ouverture)` (0 fermé → 1 ouvert), `signaux()` + `colore(S, k)` (0 rouge, .5 éteint, 1 vert). Finition : `feux(t, ouv, vert)` donne toutes les petites lampes, `decor(E, cam, t, ouv, vert)` l'image linéaire du port vue d'une autre caméra.
- Mesures en 1600x670, 10 échantillons : environ 55 s de processeur par image (80 à 90 s d'attente machine chargée), 1,5 Go au plus. Finition 5 à 8 s.
