# bf_a13 « Vingt étoiles » (58,25 → 61,50 s, 78 images)

Dans la pierre du quai, vingt étoiles de laiton au dessin exact du logo, quatre rangs de cinq, affleurantes. La grappe passe hors champ au-dessus de l'eau : sa lumière glisse vers nous et allume un rang à la fois, cinq (58,86), dix (59,06), quinze (59,26), vingt (59,46), puis la ligne « 20 opérations de référence en CEMAC » (59,60, lisible jusqu'à la coupe : 1,9 s). À 60,9 la corne du navire : l'ombre d'une amarre se balance sur la pierre.

| Fichier | Rôle |
|---|---|
| `bf_a13_commun.py` | dallage, étoiles, texte, places de la grappe (`GRAPPE`), instants (`ALLUME`, `ALLUME_T`, `front`), petite avancée de l'appareil (`derive`) |
| `bf_a13.py` | la scène : **une seule image calculée**, huit lumières séparées (nuit, éclat blanc, reflet doux, cinq places de la grappe) |
| `bf_a13_fini.py` | mélange les huit lumières selon l'instant, égalise les étoiles, avance l'appareil, balance l'ombre de l'amarre (`ombre`). Réglages : `CHAUD`, `NUIT_`, `ECLAT`, `DOUX`, `LAITON` (force, contraste, niveau), `EXPO` |
| `bf_a13_eau.py` | l'eau du port, en haut de l'image : vagues du film (`bf_vagues.py`) refaites à chaque instant, reflets de l'étoile flous comme dans l'objectif. Réglages : `FORCE`, `VENT`, `RUG` (dans le fichier), `EAU` (force des reflets, 0 : eau figée du calcul) |
| `bf_a13_film.py` | les 78 images à partir de la seule image calculée |

## Rendu final : fait (depuis `$B`)
L'image calculée est dans `final/bf_a13/0001.exr` (2000x838, 40 échantillons) et les 78 images finies dans `fini/bf_a13/`.
- Refaire la couleur ou les instants seulement : `venv/bin/python plans/bf_a13_film.py 1-78 final/bf_a13 fini/bf_a13 1920x804` (sept minutes sur une machine chargée ; `EAU=0` pour un essai rapide).
- Refaire le calcul (si la scène change) : effacer `final/bf_a13/0001.exr`, puis `./rendu.sh bf_a13 1-1 1 2000x838 40`, puis la ligne ci-dessus.

La marge (`MARGE`, 4,5 %) autour de l'image calculée sert à l'avancée de l'appareil : garder 2000x838 ou plus.

Coût mesuré (machine très chargée, une vingtaine de tâches pour 4 cœurs) : 352 s pour l'unique image, 1,9 Go de mémoire ; finition 20 s pour nettoyer les huit lumières, puis 4 à 6 s par image (l'eau en prend l'essentiel).
