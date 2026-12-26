# Plan n9c « La feuille de route » : mode d'emploi

77 images, 24 i/s (3,208 s ; film 63,167 → 66,375 s). Une page de titre au bout d'une longue table (258, RECOMMANDATIONS, 2026, puis 218 Haut Conseil pour l'Investissement et 40 Gabon Economic Forum). La caméra relève les yeux et avance : 258 feuilles en rang mènent à la grande porte de p2, ouverte sur le pays, et à lui, de dos, debout sur le seuil. Sur les onze dernières images elle s'élance vers la porte et passe la coupe à pleine vitesse, avec un souffle d'air.

## Décalage du 25/12, 16 h 45 (revue du brouillon)
- La page de titre reste 10 images de plus. **Image du film f = instant interne g + `DEC` (10).** Toutes les fonctions de `n9c_commun.py` parlent en instants internes ; `n9c.py` et `n9c_fini.py` convertissent à l'entrée. Les numéros d'image cités plus bas dans « État », « Rendu », « Points faibles » et « Après le second avis » sont ceux d'avant : ajouter 10.
- `elan(f)` : la caméra ne se pose plus ; à partir de l'image 66 elle accélère jusqu'à 6,1 m/s, vers le point de départ de n10b.
- La chaîne à crochet et les sept lignes d'anneaux de fer sont retirées de la salle (`n9c_salle.py`, `n9c.py`) : dans un fort de la côte africaine, elles évoquaient la traite. Même décision dans p2, p3 et n1.
- `page2.png` remplace `page.png` : l'origine des 258 est écrite (biographie : 218 et 40).
- Les anciennes images 28 à 42 (sans anneau visible) servent de nouvelles 38 à 52.

## État (25/12, 15 h 39) : prêt pour le rendu final, critique traitée
1. **Dehors.** Plus de peinture. `n9c_cote.py` reprend l'image 4 du plan suivant (n10b), avec la position de chaque point en mètres, et la revoit depuis notre porte (430 m au large, 26 m au-dessus de l'eau) : mêmes arbres, mêmes palmiers, même plage, même pirogue ; pied de la forêt sombre, collines bleutées par l'air, sable plus foncé et mouillé au bord. La mer est un vrai spectre de vagues (reflet du ciel et des arbres selon la pente, éclats du soleil discrets, filet d'écume irrégulier sur la rive).
2. **Lui.** Air plus mince devant lui, halo et faisceau réduits : le costume bleu nuit reste bleu. Le lissage des bords ne s'applique plus qu'au ras du ciel : plus de liseré le long des jambes.
3. **Bout de la table.** Caméra finale plus haute (z 2,85, y −16,0, assiette −2,2°) : une bande de dalles sépare la table de ses semelles (11 px en 1600x670), avec le contact et l'ombre des chaussures.
4. **Bois.** Presque plus de reflet rasant, cire plus sombre vers la porte : acajou d'un bout à l'autre ; l'ombre de la tasse est brune.
5. **Traversée.** Avancée et bascule à vitesse constante (images 30 à 48), 2,8 m/s au plus au lieu de 3,8 ; pointe de la bascule 33°/s au lieu de 54. Obturateur porté à 0,45 pendant la traversée seulement : les rangs du fond se fondent au lieu de battre, les feuilles proches restent séparées. Images 34 à 50 calculées toutes à la suite : `epreuves/n9c_mvt/traversee_34_50_24ips.mp4`.
6. **Poussière.** Grains plus doux, plus gros, plafonnés ; aucun sur le ciel ni devant lui.

Compte des feuilles : 6 x 43 = 258, plus la page de titre (deux `assert`, dans `n9c_commun.py` et `n9c.py`).

## Rendu final (64 images calculées sur 77)
Depuis `/tmp/claude-0/s/484716051818/scratchpad/b3d`, dans l'ordre :
1. La page, presque immobile, une image sur deux (14 images) : `./rendu.sh n9c 1-27 2 1600x670 12 4500`
2. Le mouvement, toutes les images (50 images, dont 15 reprises de l'ancien rendu) : `./rendu.sh n9c 28-77 1 1600x670 12 4500`
3. Finition des 77 images : `venv/bin/python tools/suite.py n9c 1-77 final/n9c fini/n9c --mode fixe --jobs 2`
   (images 38 à 65 refaites le 25/12 à 20 h 43 : une dent blanche de 8 x 10 pixels restait collée au bord haut, sur le vantail gauche, de 53 à 63. Cause : dans `tools/reproj.py`, la première ligne de l'image lisait la dernière ; corrigé pour tous les plans)

`lib/n9c/cote.npz` est prêt ; le refaire (1 s) seulement si n10b change de forêt : `venv/bin/python plans/n9c_cote.py <image EXR de n10b>`.

## Temps et mémoire
En 1600x670 à 12 échantillons, mesuré sur les images 12, 38 et 70 : 25 à 28 s par image avec les quatre cœurs pour soi (26,3 s en moyenne) ; 45 à 94 s quand la machine est partagée, plus 6 à 65 s de préparation par image ; 3,05 Go. Rendu final : 25 minutes seul, 60 à 90 minutes en partage. Finition : 6 à 14 s par image, soit 7 à 10 minutes à deux processus.

## Fichiers
- `n9c_commun.py` : mesures, calendrier, feuilles, souffle, caméra (`plateau`), soleil. `n9c.py` : la scène. `n9c_salle.py` : la salle, copiée de p2.
- `n9c_textures.py` → `lib/n9c/page.png`, `lignes.png`, `numeros.png`, `papier.png`. `n9c_cote.py` → `lib/n9c/cote.npz` (source : `lib/n9c/n10b_0004.exr`). `n9c_prep.py` → `lib/n9c/ciel.npy`.
- `n9c_fini.py` : dehors, mer, air, poussière, flou de mouvement, étalonnage. Réglages par variable d'environnement : `EXPO` (.92), `AMB` (1.6), `HALO` (.035), `FAISC` (.38), `AIRLUI` et `LUIK` (l'air et la clarté sur lui), `PSS` (poussière), `TERRE`, `ECLATS`, `PENTE` (vagues), `OBTUR` (.30, porté à .45 pendant la traversée).
- `n9c_v.py`, `n9c_v_fini.py` : la même scène dans un autre dossier, pour les images de preuve.
- `n9c_page.py`, `n9c_feuilles.py`, `n9c_feuilles_t.py`, `n9c_prep.sh` : restes de l'ancienne idée, inutiles.

## Sons (secondes du plan, après décalage)
| seconde | son |
|---|---|
| 0,00 | salle de pierre au matin, papier qui frémit tout près (jusqu'à 1,3) |
| 0,83 | petit coup d'air dans le coin de la page |
| 1,125 | la caméra se relève (`T_REGARD`) : départ d'un souffle grave qui monte |
| 1,67 | pleine vitesse au-dessus de la table (2,8 m/s), tenue jusqu'à 2,38 |
| 1,875 | l'air entre par la porte (`T_SOUFFLE`) : mer lointaine, vent doux |
| 2,21 | il apparaît (image 54) |
| 2,71 | la caméra s'élance (`T_ELAN`) : souffle d'air et de mer, au plus fort à la coupe (3,208) |
| 2,78 | le frisson des feuilles passe sous nous (`T_PASSAGE`) |

## Points faibles connus
- Pendant la traversée, les rangs du fond défilent de plus d'un rang par image à cause de la bascule (aucune vitesse d'avancée ne l'évite) : ils se fondent en bandes, les six colonnes restent nettes ; les feuilles se séparent dès que le cadre se pose.
- Au cadre posé, on voit les seize derniers rangs environ, avec des lignes grises sans texte lisible.
- Le plan suivant (n10b) commence plus près et plus haut : même forêt et même plage, pas la même échelle.
- Deux lumières n'éclairent que lui (liseré et dos) : sans elles il n'était qu'une découpe noire.

## Éléments empruntés
| élément | auteur | licence | adresse |
|---|---|---|---|
| medieval_blocks_03, floor_tiles_02, medieval_wood | Rob Tuytel | CC0 | https://polyhaven.com |
| rust_coarse_01 | Dimitrios Savva, Rico Cilliers | CC0 | https://polyhaven.com/a/rust_coarse_01 |
| okoume_veneer (table) | Jenelle van Heerden | CC0 | https://polyhaven.com/a/okoume_veneer |
| dining_chair_02 | James Ray Cock | CC0 | https://polyhaven.com/a/dining_chair_02 |
| stationery_supplies | Mateusz Sadek | CC0 | https://polyhaven.com/a/stationery_supplies |
| round_spectacles | Sean Buckley | CC0 | https://polyhaven.com/a/round_spectacles |
| kloofendal_48d_partly_cloudy_puresky (ciel) | Greg Zaal, Jarod Guest | CC0 | https://polyhaven.com/a/kloofendal_48d_partly_cloudy_puresky |
| l'homme | MakeHuman, voir `lib/human/LICENCES.md` | CC0 | https://static.makehumancommunity.org/about/license.html |

Côte d'en face : tirée d'une image calculée du plan n10b (ses éléments sont cités dans `n10b.md`). Police et logo de la page de titre : charte du client. Table, feuilles, tasses, dossiers, mer : fabriqués pour ce plan.

## Après le second avis (25/12, 15 h 45 UTC), finition seulement
- `habit()` dans `n9c_fini.py` : lui, de dos, redevient l'homme de n9a (cheveux ras gris foncé, nuque brune, col moins blanc, bas de veste, pantalon et chaussures distincts).
- `bois()` : fil, pores et micro-rayures du bois autour de la page de titre (images 1 à 34), calculés dans le repère de la table.
- Mer : éclats éteints et vagues adoucies de moitié pendant la bascule, retour entre les images 57 et 64 ; ciel moins bleu pour aller vers n10b ; obturateur 0,42 pendant la traversée puis 0,27.
- Côte : vue de 300 m au lieu de 430 (`n9c_cote.py`, variables LARGE, HAUT, LIGNE), sur la nouvelle image 4 de n10b ; forêt et plage plus hautes dans la porte, pour que l'échelle saute moins à la coupe ; plus aucun trou entre la cime et le rivage.

## Son posé dans le film (25/12, 17 h)
`son2/mix.py` importe `n9c_commun.py` et y lit `T_REGARD`, `T_SOUFFLE`, `T_PASSAGE`, `T_ELAN` et la forme de la page (`titre`) ; aucun instant du plan n'y est recopié. Aujourd'hui, en secondes du film : 64,292, 65,042, 65,944 et 65,875.
- Le bruit du coin de page suit sa vitesse calculée : il dure tant que la page est à l'image (63,2 à 64,6 s).
- Le murmure de l'assemblée de n9a continue très bas et s'éteint à 65,6 s.
- Un souffle d'air et de mer part à 66,01 s, culmine à 66,373 s, sur la coupe, et disparaît à 66,65 s, dans n10b.

## Traversée de la table : la pose longue (25/12, 18 h 30)
À pleine vitesse, un rang de feuilles et son intervalle sombre passent sept fois par seconde devant l'œil : cela papillotait. `pose_longue()` (`n9c_fini.py`) allonge la pose, sur les feuilles seulement, jusqu'à 85 % d'un rang : elles se fondent en six rubans (montée des images 35 à 42 du film, descente de 58 à 67). `POSE=0` la retire, `CLP=a,b,c,d` déplace la montée et la descente (en instants internes : image du film moins 10).
Contrôle des flashs : `tools/clignotements.py` suit la méthode des normes (UIT-R BT.1702 : ce qui change en même temps sur un quart de l'image). Résultat : deux flashs par seconde au plus, pour trois permis. La ligne « papillotement » qu'il affiche en plus est une simple indication : des feuilles qui défilent y comptent, même si elles ne clignotent pas ensemble.

## Après relecture indépendante (25/12, 19 h UTC)
- **Arrivée** : l'appareil se relève de 2,8 degrés de plus entre les images 52 et 71 (`RELEVE` dans `n9c_commun.py`) ; l'arc de la porte, qui touchait la bande noire, entre en entier dans le cadre et y reste jusqu'à la coupe. Images 52 à 77 recalculées.
- **Tasse** du bord droit retirée (images 41 à 48 recalculées) : le flou de vitesse la déchirait.
- **Numéros** des deux feuilles voisines de la page de titre recouverts (`numeros()` dans `n9c_fini.py`) : à 8 pixels, ils passaient pour une poussière.

## Après la revue du film entier (26/12)
- **Chaises.** Neuf chaises tirées de travers, vides, avec deux dossiers posés sur leurs assises : un regard neuf y a vu « la chaise vide », image de l'absent. Sans aucune chaise, la table perd sa hauteur et devient un tapis (essayé). Elles sont donc toutes là, rangées contre la table, neuf de chaque côté, à 1,5 m l'une de l'autre (`RANG`, `XCH`, `n9c.py`) ; plus de dossiers dessus. Images 32 à 77 recalculées : les premières chaises entrent dans le cadre à l'image 33 (`out/n9c_visible.py`).
- **Côte plus proche.** `n9c_cote.py` la voit maintenant de 150 m et de 30 m de haut (300 et 25 avant) : plage et forêt tiennent dans la porte à peu près à l'échelle du plan suivant, et la mer n'est plus qu'une bande au pied de l'homme. Valeurs par défaut du fichier : `LARGE=-150 HAUT=30 LIGNE=-.125 COLLINES=.85 AIRL=.52 VERDURE=.99,1.17,1.12`.
