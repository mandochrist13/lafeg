# bf_a12 « La levée » (52,00 → 58,25 s, 150 images)

Un portique lève 1 612 lampes (une par milliard, comptées) devant un grand mur bleu nuit. On part de notre fanal au nœud bleu, on recule à hauteur d'homme ; la charge quitte le quai sur « lèvent » (54,22) et monte jusqu'à la coupe. Sa lumière monte avec elle et fait lire le mur de bas en haut : LEVÉE DE FONDS (53,95 à 54,25), puis « + de 1 600 milliards FCFA levés » d'un seul geste (55,5 à 55,8). Rien ne se lit ni ne se devine avant que la lumière ne touche les lettres. Personne sous la charge ; les deux ouvriers sont tournés vers elle et lèvent la tête en la suivant.

| Fichier | Rôle |
|---|---|
| `bf_a12_commun.py` | tout ce qui se règle : textes (`TXT`), montée de la charge (`z_charge`), bord de lumière sur le mur (`front`, `penombre`), appareil (`camera`, `recul`), balancement (`balance`, `tourne`), les deux ouvriers (`OUVRIERS`, `souffle`, `tetes`) |
| `bf_a12.py` | la scène. Un seul calcul par image, cinq lumières séparées : `lampes` (ce qu'on voit briller), `chaud` (ce que la grappe éclaire), `mur` (ce qu'elle éclaire sur le mur), `froid` (la nuit), `etoile` (l'éclat du phare). `GRUE` : place de la jambe et du rail de droite |
| `bf_a12_fini.py` | nettoie et mélange les cinq lumières, fait monter le bord de lumière, efface les lettres tant qu'elles ne sont pas éclairées (`sans_lettres` : le mur voisin les recouvre, joints compris), ciel étoilé posé selon la transparence du calcul, air humide autour de la grappe, voile froid sur les éclats, flou de bougé. Réglages : `CHAUD`, `FROID_`, `ECLAT`, `LAMPE`, `LETTRES`, `AIR`, `BLOOM`, `EXPO`. La lumière des lampes est fixe (`VACILLE` vaut 0 : pas de bougie) |
| `bf_a12_film.py` | la suite : range les images calculées, refait les images sautées. Une image refaite part de ses deux voisines calculées : chaque point est reporté à sa place (la charge qui monte et se balance comprise), puis les bords sont lissés dans leur sens (`net`, `lisse` ; jamais sur les deux ouvriers, un casque s'y allongeait en pointe) |
| `bf_portique.py`, `bf_quai.py`, `bf_debruit.py` | modules partagés (portique, grappe ; quai, mur, lettres ; lumières séparées et nettoyées) |

Lumière, couleur, vitesse du bord de lumière : tout se règle en finition, sans recalculer dans Blender.

## Raccords
- A11 → A12 : la flamme du fanal est là où s'arrête le rond de lumière chaude de A11 (.56, .66 de l'image utile), la poutre du panier est en haut à droite, là où était la règle. Si le fanal bouge, corriger le lacet de départ dans `camera` (18,05°).
- A12 → A13 : la grappe monte encore, sa lumière glisse sur les pierres du quai (A13 commence dans la nuit bleue, la lumière arrive du fond).

## Rendu final (depuis `$B`, dans deux arrière-plans en même temps)
1. `./rendu.sh bf_a12 1-75 2 1600x670 12 && ./rendu.sh bf_a12 78-150 3 1600x670 12` : 63 images calculées, puis six de plus : `./rendu.sh bf_a12 14-16 2 1600x670 12 && ./rendu.sh bf_a12 26-26 1 1600x670 12 && ./rendu.sh bf_a12 76-79 3 1600x670 12 && ./rendu.sh bf_a12 82-82 1 1600x670 12` (l'entrée des casques dans le cadre et le coin du panier laissaient des restes quand on les reconstruisait). Une sur deux tant que l'appareil recule vite, une sur trois ensuite (la charge monte jusqu'à la coupe).
2. `venv/bin/python plans/bf_a12_film.py range 1-150` : nettoie chaque image dès qu'elle arrive, la range dans `final/bf_a12_c/` et vide l'image brute (le disque est petit).
3. Quand les deux sont finis : `venv/bin/python plans/bf_a12_film.py film 1-150 --part 0/2` et `--part 1/2` → `fini/bf_a12/fini_%04d.png`.

Refaire la couleur seulement : étape 3. Ne pas passer par `tools/suivi.py` : il ne connaît pas les lumières séparées ni la charge qui bouge.

Coût mesuré en 1600x670, 12 échantillons, le 26/12 : 101, 121, 129 et 143 s par image (images 55, 148, 112 et 1) sur la machine très chargée, une centaine de secondes de processeur (environ 30 s si elle est libre, estimation), 1,4 Go de mémoire. Finition : 6 à 11 s par image. Les 63 images : un peu plus de deux heures avec la charge de ce matin, trois quarts d'heure machine libre (estimation).

Essais de mouvement (images 1 à 21, 45 à 65 et 75 à 99, en 640x268, refaits comme au rendu final) : `bgfi/correction-levee/mvt12.sh <nom> <a-b> <pas>`.
