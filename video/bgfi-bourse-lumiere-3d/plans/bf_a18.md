# bf_a18 « Une seule étoile reste » (82,25 → 86,00 s, 90 images)

Vue du ciel, nord en haut : on quitte un quai à l'aube, il ne reste que la côte, et la côte est le logo (mer bleue, forêt sauge, étoile du phare entre les deux).

Les trois pirogues tirées au sec ont été retirées le 26 décembre (règle du film : aucune pirogue) ; `PIROGUES=1` les remet.

| Fichier | Rôle |
|---|---|
| `bf_a18_commun.py` | tout ce qui se règle (les deux promeneurs sont à y = -53 : à l'image de 82,95 s à la fin, juste sous l'étoile) : caméra (`_U`, `H0`, `H1`, `RECUL`), soleil, forme de la côte, quai, route, lampadaires et instants où ils s'éteignent (`LAMPES`), étoile (`T_FREIN`, `T_ARRET`), les deux silhouettes (`GENS`), modèles d'arbres |
| `bf_a18_prep.py` | une fois : `venv/bin/python plans/bf_a18_prep.py` (plage, forêt, terre, quai, chaussée → `lib/bf_a18/`, 40 s ; déjà fait) |
| `bf_a18.py` | scène Blender. Deux couches : `couches/%04d.exr` = soleil seul, `%04d.exr` = ciel seul. Phare et maison : `bf_phare.py` (res="moyen"). `CARTE=1` refait la carte du soleil (`lib/bf_a18/soleil.exr`) si la forêt change |
| `bf_a18_mer.py` | la mer : ressac de la simulation n10b, longue houle (`HOULE`), vagues qui cassent (`brisants`, `L_BR`, `T_BR`), rides |
| `bf_a18_fini.py` | jour qui se lève (`jour` : ciel, soleil, hauteur atteinte par le soleil, exposition), lampes, brume (`nappes`), faisceaux, étoile, couleurs du logo (`MOY`, mesurées par `venv/bin/python plans/bf_a18_fini.py 60`), voile blanc final (`bf_a19.voile`) |
| `bf_a18_film.py` | la suite : images sautées recalées dans l'espace, et les photos dont `bf_a19` a besoin |

Tout ce qui est lumière et couleur se règle en finition, sans recalculer dans Blender.
La file de lampes sur la route est retirée (`AVEC_FILE = False` dans `bf_a18_commun.py`).

## Rendu final (dans l'ordre, depuis `$B`)
1. `./rendu.sh bf_a18 1-37 2 1600x670 12`, puis `./rendu.sh bf_a18 37-113 4 1600x670 12` : 38 images calculées. Une sur deux au départ (on avance vite, les coins du bas se découvrent), une sur quatre ensuite ; les images 91 à 113 servent au début de A19.
2. `venv/bin/python plans/bf_a18_film.py film 1-90 final/bf_a18 final/bf_a18_v --jobs 2`
3. `venv/bin/python plans/bf_a18_film.py photos 85-114 final/bf_a18 --jobs 2`, puis le plan bf_a19.

Ne pas passer par `tools/suite.py` : il ne connaît pas la couche du soleil.

## Coût mesuré (1600x670, 12 échantillons)
- Blender : 14 à 18 s par couche sur 4 cœurs libres, deux couches, donc **environ 33 s par image**, 1,8 Go de mémoire. Les 38 images : 21 min machine libre (75 à 85 s par couche quand la machine est chargée : compter alors 1 h 40).
- Finition, recalage compris : 10 s de calcul par image (14 à 29 s mesurées machine chargée). Film et photos, 120 images en tout, avec `--jobs 2` : environ 10 min machine libre, 25 à 30 min machine chargée.
- La carte du soleil se refait toute seule au premier lancement si la forêt a changé (15 à 25 s de plus).

## Contrôles
- `plans/a18_vues/` : `fini1.py 16,40` (finition rapide d'une épreuve), `serie.sh` (petite série dans un dossier à part), `apercu.sh` (A18 + A19 + vidéo 960x540), `rythme.py` (à-coups de clarté ou de netteté), `controle19.py` (fond et logo au niveau près), `trous.py` (zones jamais vues entre deux images calculées), `gens_soleil.py` (les deux promeneurs sont-ils au soleil ?).
- Mesuré sur la suite d'essai (une image sur 4 en 640x268) : la clarté monte sans à-coup (au plus 2,5 niveaux sur 255 d'écart avec les deux images voisines, pendant que la brume blanchit), étoile droite et immobile à partir de l'image 57 (84,6 s), bords propres.
- **À regarder avant le rendu final** : `epreuves/bf_a18/fini_0042.png` et `fini_0060.png` (épreuve en file depuis 05 h 53). Les deux promeneurs ont été déplacés à y = -53 après la dernière image calculée ; leur place, leur soleil et leur lisibilité ne sont vérifiés que par le calcul et par une maquette (`epreuves/bf_a18_travail/gens_60.png`). La suite d'essai et `bgfi/essai_a18.jpg` montrent encore l'ancienne place.

## Pour A17 : la première image de A18
- Coupe à 82,25 s. Appareil à la verticale exacte (regard vers -Z), **nord en haut** (+Y en haut de l'image, la terre +X à droite), sans aucune inclinaison.
- Place : x = 5,05 m, y = -108,0 m, z = **75,0 m** au-dessus de l'eau. Focale **24 mm** sur un capteur de 36 mm.
- Vue au sol : 112,5 m de large x 47,1 m de haut (x de -51 à +61, y de -131,5 à -84,4).
- Vitesse à la coupe : **monte à 11,2 m/s, glisse vers le nord à 11,3 m/s**, 0,9 m/s vers l'ouest. Pour un raccord dans le mouvement, A17 doit finir à cette vitesse (ou un peu plus vite), dans le même axe.
- Quai : bord nord (côté eau) à y = -107,5, dalle à z = 2,9, de x = -132 à x = 16, vers le sud jusqu'à y = -156. Dans l'image, le bord du quai est donc une ligne horizontale, tout près du milieu : l'eau au-dessus, le béton au-dessous.
- Un navire à quai dans A17 serait le long de y = -107,5, côté nord (coque de y = -106 à -80 environ, avant tourné vers l'ouest). **A18 n'a pas de navire** : il doit être parti ou hors du cadre à la dernière image de A17 (x < -55).
- Route : part du quai à x = 3, axe y = -116, largeur 7,2 m, vers l'est.
- Lampadaires allumés à la coupe : quai x = -58, -36, -14 (y = -110,9, têtes à z = 10,9) ; route x = 11, 33, 55 (y = -111 à -112). Ils s'éteignent un à un de 82,72 à 84,10 s.
- Conteneurs : rangées à partir de (-64, -136,2) et (-24, -144,5) ; grumes en (-14,5, -122,8) et (-79, -123). Textures prêtes : `lib/bf_a18/quai_c.png`, `chaussee_c.png`.
- Lumière à la coupe : aube claire, ciel doux et bleuté, le soleil touche déjà les plus hautes cimes (soleil à 16° de haut, azimut 101°, il vient de la droite de l'image).
- Le faisceau du phare passe sur la forêt, à droite (angle -58°, 30° par seconde dans le sens inverse des aiguilles d'une montre).

**La brume du raccord avec A17** couvre les huit premières images : elle se pose après la finition, `venv/bin/python plans/bf_a17_brume.py raccord final/bf_a18_v final/bf_a18_brume && ./ranger.sh final/bf_a18_brume bf_a18 1-8`. Sans elle, le voile blanc de la fin de A17 s'éteint d'un coup à la coupe.
