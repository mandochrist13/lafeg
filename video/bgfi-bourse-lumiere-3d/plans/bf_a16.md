# bf_a16 « La même fenêtre, à l'aube » (72,25 → 79,25 s, 168 images)

Même salle, même caméra, même avancée que A14 : on reconnaît la fenêtre. L'aube est là, les étoiles s'effacent une à une, le navire est à quai sous le portique. À 72,92 s les volets passent à « PHASE 2 : 2026 / AUGMENTATION DE CAPITAL » ; à 75,90 s, à « 100,836 MILLIARDS FCFA MOBILISÉS / TAUX DE SOUSCRIPTION : 125,17 % » (complet à 76,79 s). La grappe de cent une lampes descend et entre dans la cale : c'est le raccord avec A17.

Entre l'étrave et le veilleur on voit le quai : poutre de rive, défenses, bollards, deux aussières, une rangée de conteneurs et trois petites lampes encore allumées (`quai()` dans `bf_a14_rade.py`, `FEUX_QUAI` dans `bf_a14_commun.py`). Au bord gauche, les hublots de A15, vus de loin, sont des fenêtres chaudes : il ne reste qu'une nuance de leur tissu (`TEINTES_HUB`, `W_HUB` ; plus vifs, ils passaient pour des voyants rouges et verts).

Réglages propres à l'aube, dans `bf_a14_fini.py` :
- la charge : chaque lampe est un cœur doré, une petite lueur ambrée et un halo (`COEUR`, `LUEUR`, `K_HALO`, et `K_GRAPPE` pour l'ensemble). Plus fort, elles deviennent des ronds blancs. La lumière qu'elle jette sur les conteneurs est à part (`W_GRAPPE`) ;
- le ciel au ras de l'horizon, entre les conteneurs et la grue : `_filtre()` y remplace le rouge-rose par l'orange, sans toucher à l'or (`K_ORANGE`) ;
- le veilleur : appuyé un peu à droite au début, il se redresse de 73 à 77 s, pour que l'étrave ne lui touche pas la tête (`appui`, 8,5 cm à la tête ; `APPUI=0` l'enlève) ;
- la côte : la même que dans A14, sans ses lampes.

La pile qui borde la travée ouverte est pleine : dix conteneurs `cont_be`, ajoutés dans `bf_navire.py` quand `voisine` est donnée, avec leur propre tirage pour ne pas changer la couleur des autres.

Tout est dans les fichiers de A14 (voir `bf_a14.md`) : couche « aube » de `bf_a14_salle.py`, jeux `navire16` (navire, quai, portique) et `panier16` de `bf_a14_rade.py`, `C.panier(t)` pour la descente, `AMB["a16"]` et `CIELS["a16"]` pour l'ambiance.

## Pour A17
Travée ouverte : `bf_a14_ranger.TRAVEE = 2` (0 = la plus en avant), centre x = 27,0 m dans le repère du navire. Conteneur de la travée voisine : `voisine=(3, 0)`. Donc `navire("pont", ouverte=2, voisine=(3, 0))`. Les cent une lampes : `lib/bf_a14/panier_lampes.npy`.

## Essai
`plans/bf_a14_couches.sh navire16 1,2,3 960x402 10`, `plans/bf_a14_couches.sh panier16 4,5,6 960x402 10`, puis `venv/bin/python plans/bf_a14_fini.py a16 72.8,75,78.6 960x402 out/essai`.

## Rendu final
1. `plans/bf_a14_final.sh salle navire16 panier16`
2. `venv/bin/python plans/bf_a14_film.py a16 1-168 final/bf_a16_v --jobs 2`
3. `./ranger.sh final/bf_a16_v bf_a16 1-168`, puis `venv/bin/python plans/bf_a16_texte.py 1-168` : pose sur les images finies le texte peint au-dessus des hublots, « Souscripteurs de 24 pays » (ajouté après coup ; un calcul complet de A16 le fait désormais aussi, par `_pays` de `bf_a14_fini.py` : ne pas lancer cette étape une seconde fois dans ce cas)
4. `venv/bin/python plans/bf_a16_main.py 1-150` : couvre un éclat gris du rebord de la fenêtre, entre la main et la hanche du veilleur (sans effet si on le relance)
