# bf_a13 « Vingt étoiles » (58,25 → 61,50 s, 78 images)

Dans la pierre du quai, vingt étoiles de laiton au dessin exact du logo, quatre rangs de cinq, affleurantes. La grappe passe hors champ au-dessus de l'eau : sa lumière glisse vers nous et allume un rang à la fois, cinq (58,86), dix (59,06), quinze (59,26), vingt (59,46), puis la ligne « 20 opérations de référence en CEMAC » (59,60, lisible jusqu'à la coupe : 1,9 s). Tant qu'un rang n'est pas allumé, on ne voit que la pierre : le compte n'est jamais donné d'avance. À 60,9 la corne du navire : l'ombre d'une amarre se balance sur la pierre.

| Fichier | Rôle |
|---|---|
| `bf_a13_commun.py` | dallage, étoiles, texte, places de la grappe (`GRAPPE`), instants (`ALLUME`, `ALLUME_T`, `front`), petite avancée de l'appareil (`derive`) |
| `bf_a13.py` | la scène : **une seule image calculée**, huit lumières séparées (nuit, éclat blanc, reflet doux, cinq places de la grappe) ; avec `NUE=1`, la même dalle sans laiton. L'humidité se règle dans `creux` (dalle par dalle, liseré le long des joints, flaques), le redressement des lettres dans `redresse` (`REDRESSE`, .15) |
| `bf_a13_fini.py` | mélange les huit lumières selon l'instant, montre la pierre nue sous les rangs éteints, donne la même lumière aux vingt étoiles à chaque instant (`egales`), avance l'appareil, balance l'ombre de l'amarre (`ombre`). Réglages : `CHAUD`, `NUIT_`, `ECLAT`, `DOUX`, `LAITON` (force, contraste, niveau), `EXPO` |
| `bf_a13_eau.py` | l'eau du port, en haut de l'image : vagues du film (`bf_vagues.py`) refaites à chaque instant, reflets de l'étoile flous comme dans l'objectif. Réglages : `FORCE`, `VENT`, `RUG` (dans le fichier), `EAU` (force des reflets, 0 : eau figée du calcul) |
| `bf_a13_film.py` | les 78 images à partir du calcul |

## Rendu final (depuis `$B`)
Les deux calculs sont faits, en 2000x838 : `epreuves/bf_a13_v2/0001.exr` (40 échantillons) et `epreuves/bf_a13_v2/nue/0001.exr` (la même dalle sans laiton, 20 échantillons). Il ne reste que la finition, sans Blender :

`venv/bin/python plans/bf_a13_film.py 1-78 epreuves/bf_a13_v2 fini/bf_a13 1920x804`

- Refaire la couleur ou les instants seulement : la même ligne (`EAU=0` pour un essai rapide).
- Refaire les deux calculs (si la scène change) : `bgfi/correction-levee/ep13.sh v3 2000x838 40 20 1,31,60,76 1600x670` les range dans un dossier neuf, `epreuves/bf_a13_v3/`, avec quatre images finies pour juger ; puis la ligne ci-dessus avec ce dossier.
- `final/bf_a13/0001.exr` et `epreuves/bf_a13/0001.exr` sont l'ancienne version (un seul fichier, deux noms) : ne plus s'en servir. Sans le dossier `nue/`, la finition marche encore, mais les étoiles éteintes sont bouchées par la pierre voisine, moins bien.

La marge (`MARGE`, 4,5 %) autour de l'image calculée sert à l'avancée de l'appareil : garder 2000x838 ou plus.

Coût mesuré (machine très chargée, douze à quinze tâches pour 4 cœurs) : 417 s pour l'image avec laiton, 212 s pour la dalle sans laiton, 1,9 Go de mémoire ; finition 45 s pour nettoyer les huit lumières des deux images, puis 4 s par image (l'eau en prend l'essentiel) : environ six minutes pour les 78 images.
