# bf_a02 « Le fanal au nœud bleu » (5,75 → 9,75 s, 96 images)

Le fanal pend à une crosse de fer au bout d'un ponton ; plaque de laiton « ÉPARGNE » ; derrière, floue, une famille assise sur le seuil éclairé ; à gauche la mer, l'étoile et son reflet. Voix : « Chaque épargne est une lumière. »

## Rendu final (à lancer depuis `/tmp/claude-0/s/484716051818/scratchpad/b3d`)

```
setsid nohup ./rendu.sh bf_a02 1-96 2 1600x670 32 > /dev/null 2>&1 &
setsid nohup venv/bin/python tools/suivi.py bf_a02 1-96 --pas 2 --part 0/2 > out/bf_a02_suivi0.log 2>&1 &
setsid nohup venv/bin/python tools/suivi.py bf_a02 1-96 --pas 2 --part 1/2 > out/bf_a02_suivi1.log 2>&1 &
```

- Pas **2**, 32 échantillons : 49 images calculées (1, 3 … 95, et 96), 47 recalées. Pas de pas 4 ici : la caméra est à 2,25 m de l'objet et avance, la flamme prend en 6 images et l'éclat monte en 4.
- Images finies : `fini/bf_a02/fini_0001.png` … `fini_0096.png`. Journaux : `out/bf_a02_final.log`, `out/bf_a02_suivi0.log`, `out/bf_a02_suivi1.log`.
- L'étoile, ses faisceaux, son reflet et le ciel sont calculés exactement à chaque image par la finition, même sur les images recalées.
- Recalage des images sautées : `bf_a02_fini.py` prépare lui-même les positions données à `suivi.py` (et à `suite.py`), rien n'est changé dans `tools/`. Trois défauts apparaissaient sinon une image sur deux : grain aux bords flous, points noirs sur les fils de la grille, et surtout **reflet de l'étoile effacé** (les copies légères de `suivi.py` perdent l'altitude exacte d'une eau floue ; `masque_eau`, à 2 cm près, n'en reconnaissait plus que 18 %). A03 a été vérifié en lecture seule : son eau est nette, il n'est pas touché. À regarder dans tout plan où l'eau est floue.
- Refaire la finition sans recalculer : `venv/bin/python tools/suivi.py bf_a02 1-96 --pas 2 --refait`.

## Coût mesuré

- Image 51 en 1600x670, 32 échantillons : **133,6 s** de calcul, machine très chargée (charge 17 à 20 pour 4 cœurs), finition 5 s, mémoire **1,3 Go**. Estimation non mesurée sur machine libre, d'après le temps processeur des petites épreuves : 30 à 35 s.
- 49 images : environ 1 h 50 dans les conditions d'aujourd'hui (estimation : 49 x 134 s).
- 640x268 à 8 échantillons : 6 à 18 s ; 960x402 à 16 : 30 à 40 s (machine chargée).

## Contrôlé, et pas contrôlé

- Mouvement, 640x268 : 24 images (43 à 66) avant les dernières retouches, mesurées toutes et regardées une sur trois ; puis 11 images (45 à 55) après, toutes regardées en entier, avec le même recalage que `suivi.py` : reflet, plaque et façade montent puis descendent sans saut. Vidéo : `epreuves/bf_a02_mvt/mvt.mp4`, planche : `epreuves/bf_a02_mvt/planche.jpg` (l'éclat de la plaque y est encore trop fort, voir ci-dessous).
- `bgfi/essai_a02.jpg` : image 51, vrai rendu 1600x670 à 32 échantillons, calculé avec un éclat de plaque trop fort (`MOT=.65`), puis ramené par calcul au réglage retenu (`MOT=.16` ; la lumière s'additionne). La scène au réglage retenu s'ouvre sans erreur, mais n'a pas été recalculée en entier.
- Pas essayé : le recalage en 1600x670 (seulement en 640x268, plus difficile pour les fils fins), et 16 échantillons en 1600x670 (l'épreuve 960x402 à 16 est propre : à tenter si le temps manque, le coût serait à peu près divisé par deux).

## Raccord avec A03 : places dans la dernière image (96), en fraction de l'image utile (1920x804)

| | x | y |
|---|---|---|
| flamme (milieu) | 0,308 | 0,671 |
| étoile (cœur) | 0,133 | 0,396 |
| horizon | | 0,512 |
| plaque (milieu) | 0,480 | 0,669 |
| nœud | 0,260 | 0,304 |

Première image : flamme 0,335 / 0,665 ; étoile 0,133 / 0,396. Calculées avec la caméra, vérifiées sur l'image (écart de 0,003 au plus). Lettres : capitales de 41 px au début, 42 px à la fin.

## Fichiers

| Fichier | Rôle |
|---|---|
| `bf_fanal.py` | l'objet (mode d'emploi en tête du fichier) |
| `bf_fanal_motif.py` | une fois : `venv/bin/python plans/bf_fanal_motif.py` → tissu `lib/bf/ruban*.png` (motif original) |
| `bf_fanal_noeud.py` | une fois : le nœud de pagne (simulation de tissu, 1 min) → `lib/bf/noeud.npz` ; `SUFF=_a` écrit une variante `noeud_a.npz` au lieu de remplacer |
| `bf_a02_prep.py` | une fois : `venv/bin/python plans/bf_a02_prep.py` → gravure de la plaque et bois du pieu, `lib/bf/a02_*.png` |
| `bf_a02_gens.py`, `.sh` | une fois : `./plans/bf_a02_gens.sh` → père, mère, enfant assis, `lib/bf/a02_g_*.npz` |
| `bf_a02.py` | la scène |
| `bf_a02_fini.py` | ciel, étoile, reflet, halo, courbe |
| `bf_fanal_vue.py` | contrôle de l'objet : 1 entier, 2 nœud, 3 verre, 4 les trois versions (avec `VUE=4`) |

## Le fanal ailleurs (A07, A12)

- `F = fanal(loc, rz, watts=9, noeud=True, res="haut"|"moyen"|"loin", eclat=45, ruban=(r, v, b))` ; `loc` est le dessous du socle, l'anse est à `F["anse"]`. `allume(F, k)` règle la flamme de 0 à 1.
- Faces : haut 307 000 (gros plan seulement), moyen 53 000, loin 574.
- `grappe(nom, points, rotations, echelles, rubans, force)` pose des milliers de fanaux « loin » d'un coup, chacun avec sa couleur de ruban et sa force.

## Réglages (variables d'environnement)

`MORCEAU=objet` : sans maison ni mer. `LUNE` (30), `NUIT` (.045), `RUBAN` (34 : lumière sur le ruban seul), `MOT` (.16 : éclat du laiton de la plaque quand l'étoile passe ; à .65 la plaque vire au papier crème), `ETOILE` (1 : tout l'éclat). Force du reflet sur l'eau : `1.7e4` dans `bf_a02_fini.py`. Image 2052 : l'image 52 sans l'éclat sur la plaque.

## Éléments empruntés

Poly Haven (CC0) : `concrete_slab_wall`, `dirt_aerial_02`, `weathered_planks`. MakeHuman / MPFB (CC0) : corps et vêtements `male_casualsuit04`, `female_casualsuit02`, `male_casualsuit02`. Police Lato (OFL). Tout le reste est modelé et peint ici.
