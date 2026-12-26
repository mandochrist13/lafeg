# bf_a09 « Le jeton » (42,75 → 45,00 s, 54 images)

Un vestiaire de petits casiers vitrés en okoumé. Dans chacun, un jeton de laiton pendu par un tissu noué, chacun le sien ; au centre le nôtre, au nœud bleu et blanc du fanal, gravé TITRE, plus clair que les autres. Linteau creusé et doré : CONSERVATION. Toutes les portes sont fermées sauf la nôtre : elle se ferme (43,99), son loquet tombe (44,15), et dans la vitre une lueur ronde grandit : la lentille de A10.

| Fichier | Rôle |
|---|---|
| `bf_a09.py` | la scène. `TISSUS` et `FACON` : quel tissu et quel nœud dans chaque casier ; `ENTR` : portes entrouvertes, vide exprès (la nôtre est la seule qui bouge) ; `SOURD` (.55) : clarté des plaques voisines ; `bogolan(…)` : le tissu brun, motif fin et lignes écrues ; `porte(t)`, `loquet(t)` : les deux gestes (43,99 et 44,15 s, à donner au son) ; `lien(panneau, objets)` : un panneau lumineux vu par les seuls objets donnés (cadres, notre jeton, notre vitre). Réglages par variable d'environnement : `LAMPE`, `LUNE`, `ECLAT`, `CADRES`, `TITRE`, `LUEUR`, `REFLET`, `PIECE`… |
| `bf_a09_textures.py` | une fois, déjà fait : 26 tissus dessinés pour le film (`lib/bf/a09_tissus/`) et la lueur ronde (`a09_lueur.png`). `venv/bin/python plans/bf_a09_textures.py` |
| `bf_a09_noeuds.py` | une fois, déjà fait (1 min) : huit façons de nouer, simulées (`lib/bf/a09_noeuds/`). La façon 0 est la nôtre ; la 3 et la 7 ne servent plus |
| `bf_a09_fini.py` | halo, coins, balance (`WB`), exposition (`EXPO`), qui baisse un peu à partir de 44,50 quand la lueur grandit |
| `bf_fanal.py` | le coton bleu et blanc (`coton()`), d'un autre constructeur : si son motif change, le nôtre suit |

## Rendu final
1. `./rendu.sh bf_a09 1-54 1 1600x670 14 3000`
2. `venv/bin/python tools/suivi.py bf_a09 1-54` en même temps.

Toutes les images : la porte tourne et les reflets sautent d'une vitre à l'autre, on ne peut pas les recaler.

## À savoir avant de retoucher
- Lisibilité mesurée sur les images finies 16, 26 et 50 : (avant la correction du 26/12 ; elle ne change ni notre plaque ni le linteau) TITRE a un contraste de 5,7 (dans l'éclat) à 9,2 avec sa plaque, CONSERVATION de 3,6 (dans l'éclat) à 5,1 avec son bois. Il vient de la planche teintée plus sombre (`FRISE`) : ne pas la remettre à la couleur du meuble.
- Les nœuds (`bf_a09_noeuds.py`, façons 1, 2, 4, 5 et 6 refaites) ont leurs pans DERRIÈRE la plaque : avec un pan large devant, on voyait des chemises et des cravates sur un téléphone. La scène laisse de côté leurs boucles (`b0`, `b1`), qui faisaient des paquets cadeaux ; il reste le nœud serré et les pans qui tombent, comme sur le fanal. Pas non plus de rose à pois (tissu 3) ni de vichy vert (2). Pour en changer un : modifier `FACONS`, lancer le fichier (20 s par façon), regarder avec `out/bf_objets_outils/voir_noeuds.py`.
- La lampe se reflète deux fois : `RL` pour les bois et les vitres, `RJ` pour les plaques de laiton seulement, placée là où notre plaque regarde ; sinon les deux voisines de gauche brillent plus que la nôtre.
- Notre jeton a en plus son panneau doux (`reflet_titre`, force `TITRE`) : il reste lisible quand la caméra bouge.
- La lueur de la fin est un cœur blanc et un halo, à 53 % de la largeur et 44 % de la hauteur : la place de la lentille de A10. Des anneaux ont été essayés : sur le motif du nœud, on croyait voir une bulle.
