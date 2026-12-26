# bf_a12 « La levée » (52,00 → 58,25 s, 150 images)

Un portique lève 1 612 lampes (une par milliard, comptées) devant un grand mur bleu nuit. On part de notre fanal au nœud bleu, on recule à hauteur d'homme ; la lumière de la grappe monte avec elle et fait lire le mur de bas en haut : LEVÉE DE FONDS (54,0 à 54,4), FCFA levés (55,3), + de 1 600 milliards (55,75 à 56,1). Les deux textes restent lisibles jusqu'à la coupe. Personne sous la charge.

| Fichier | Rôle |
|---|---|
| `bf_a12_commun.py` | tout ce qui se règle : textes (`TXT`), montée de la charge (`z_charge`), bord de lumière sur le mur (`front`), appareil (`camera`, `recul`), balancement (`balance`, `tourne`), les deux ouvriers (`OUVRIERS`, `souffle`), le tremblement propre à chaque flamme (`vacille`) |
| `bf_a12.py` | la scène. Un seul calcul par image, cinq lumières séparées : `lampes` (ce qu'on voit briller), `chaud` (ce que la grappe éclaire), `mur` (ce qu'elle éclaire sur le mur), `froid` (la nuit), `etoile` (l'éclat du phare) |
| `bf_a12_fini.py` | nettoie et mélange les cinq lumières, fait monter le bord de lumière, ciel étoilé, air humide autour de la grappe, voile froid sur les éclats, flou de bougé. Réglages : `CHAUD`, `FROID_`, `ECLAT`, `LAMPE`, `VACILLE`, `LETTRES`, `AIR`, `BLOOM`, `EXPO` |
| `bf_a12_film.py` | la suite : range les images calculées, refait les images sautées |
| `bf_portique.py`, `bf_quai.py`, `bf_debruit.py` | modules partagés (portique, grappe ; quai, mur, lettres ; lumières séparées et nettoyées) |

Lumière, couleur, vitesse du bord de lumière : tout se règle en finition, sans recalculer dans Blender.

## Raccords
- A11 → A12 : la flamme du fanal est là où s'arrête le rond de lumière chaude de A11 (.56, .66 de l'image utile), la poutre du panier est en haut à droite, là où était la règle.
- A12 → A13 : la grappe est montée, sa lumière glisse sur les pierres du quai (A13 commence dans la nuit bleue, la lumière arrive du fond).

## Rendu final (depuis `$B`, dans deux arrière-plans en même temps)
1. `./rendu.sh bf_a12 1-75 2 1600x670 12 && ./rendu.sh bf_a12 79-150 4 1600x670 12` : 57 images calculées. Une sur deux tant que l'appareil recule vite, une sur quatre ensuite.
2. `venv/bin/python plans/bf_a12_film.py range 1-150` : nettoie chaque image dès qu'elle arrive, la range dans `final/bf_a12_c/` et vide l'image brute (le disque est petit).
3. Quand les deux sont finis : `venv/bin/python plans/bf_a12_film.py film 1-150 --part 0/2` et `--part 1/2` → `fini/bf_a12/fini_%04d.png`.

Refaire la couleur seulement : étape 3. Ne pas passer par `tools/suivi.py` : il ne connaît pas les lumières séparées ni la charge qui bouge.

COUT_ICI
