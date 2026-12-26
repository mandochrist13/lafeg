# bf_a14 « L'entrée » (61,50 → 69,50 s, 192 images)

Heure bleue. De la salle de veille, on voit entrer le navire derrière le bateau pilote. L'éclat de 63,3 s court sur la coque : les vingt petites lampes s'allument derrière lui et « BGFI HOLDING CORPORATION » reste éclairé. À 66,8 s les volets tournent ; « 45,32 MILLIARDS FCFA LEVÉS » est complet à 67,7 s.

Blender ne calcule que des couches de lumière à quelques instants. Le ciel, la mer, les reflets, les faisceaux, les lampes, les volets, la côte et les horaires sont dans la finition : on les change sans rien recalculer.

À droite, sur l'horizon, une côte basse et boisée : trois plans de forêt, du plus voilé au plus net, et sept maisons encore éclairées, minuscules (A14 seulement). Elle est posée à l'infini, à la même place dans A14 et A16 : elle ne bouge pas d'un pixel pendant l'avancée de la caméra. `K_COTE=0` l'enlève.

| Fichier | Rôle |
|---|---|
| `bf_a14_commun.py` | cadre, avancée de la caméra, routes du navire et du pilote, phare, ciels, cotes de la salle, `TEXTES` du tableau (A14 et A16) |
| `bf_navire.py` | le navire : `navire("loin" / "flanc" / "pont", …)`. Après un changement de texte ou de taille : `venv/bin/python plans/bf_navire.py` |
| `bf_veille.py` | `salle()` : vitre inclinée, pupitre, meuble du tableau, veilleur |
| `bf_veille_col.py` | redresse le col du veilleur (celui du personnage commun faisait une corne à contre-jour) → `lib/bf_a14/col_veilleur.npz` |
| `bf_volets.py` | le tableau : `etat(plan, t)` donne chaque volet ; `poser(im, cam, plan, t)` le dessine dans l'image |
| `bf_a14_salle.py`, `bf_a14_rade.py` | scènes Blender des couches (la salle ; le navire, le pilote, le quai, le panier) |
| `bf_a14_ranger.py`, `bf_a14_recale.py` | rangement des couches dans `lib/bf_a14/<largeur>/` ; recalage entre deux clés |
| `bf_a14_fini.py` | tout l'assemblage ; réglages dans `AMB`. La côte : `COTE` (relief et voile de chaque plan), `LAMPES_COTE`, `rive()`. Le veilleur, calculé immobile, y respire et se balance d'un centimètre (`pose_veilleur`, `vivant` ; `K_VIVANT=0` le fige) |

**Le son est déjà calé sur ces horaires, volet par volet** (`son3/gestes.py` lit `bf_volets._programme` et `bf_a15_commun.ALLUME`). Changer un instant de `TEXTES`, `DUREE` ou `ALLUME` oblige à refaire le mixage. Vérifié : 951 volets et 24 hublots, moins d'un millième de seconde d'écart entre l'image et le son.

## Essai
`venv/bin/python plans/bf_a14_fini.py a14 63.7,65.2,68.2 960x402 out/essai` (environ 9 s par image, sans Blender).
Une couche : `plans/bf_a14_couches.sh salle 5,6,7 960x402 10` (passe par la file, trois images au plus).

## Rendu final
Les 51 couches finales de A14, A15 et A16 sont déjà calculées (`lib/bf_a14/1600/`) : tant qu'on ne touche pas aux scènes, l'étape 1 ne fait rien et l'étape 2 suffit. Petite vidéo des trois plans avec le son : `bgfi/essai_a14_a16_mouvement.mp4`.
1. `plans/bf_a14_final.sh salle navire14 pilote` : seulement les couches qui manquent, par `rendu.sh`.
2. `venv/bin/python plans/bf_a14_film.py a14 1-192 final/bf_a14_v --jobs 2`

`bf_a14_film.py` s'arrête et dit ce qui manque s'il n'a pas toutes les couches ; il refait de lui-même les images plus vieilles que la finition ou que les couches.

Ne pas passer par `tools/suite.py` ni `tools/suivi.py` : il n'y a pas d'images à recaler deux par deux.

Dernière retouche, une petite lueur vive entre la main et la hanche : `venv/bin/python plans/bf_a16_main.py 1-167 bf_a14` (reprend les images de `fini/bf_a14` sur place, une seule fois).
