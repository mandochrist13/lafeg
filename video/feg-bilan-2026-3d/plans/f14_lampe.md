# f14_lampe — « Ce soir-là, j'ai éteint la lampe. » (4 s, images 1-96 + 12 = 1-108)

État (29/12, 2 h 35) : vérifié de près et en mouvement, ampoule stabilisée, prêt pour le calcul final.
Calcul conseillé (lignes de feg26/rendus2.txt), 1600x670, 8 échantillons :
    f14_lampe 1-96 2 8
    bord f14_lampe 1-49 8 homme .02,.25,.02,.02,.62,.0,.88,.66
    bord f14_lampe 65-96 8 homme .02,.25,.02,.02,.60,.0,.92,1.
Les deux lignes « bord » ne calculent que l'homme et la chaînette (15 à 24 % de l'image) : la main qui monte puis redescend bouge de 4 pixels par image et se dédouble un peu quand elle est recomposée. Pas de « bord » entre 50 et 64 : la lumière change dans toute l'image, on verrait le cadre. Sans ces lignes : images entières 4-22 et 66-82.
Mesuré à 8 éch. : 22 à 25 s par image entière, 2,3 Go.

## Relecture du 29/12
- La lumière commence à mourir à l'image 52 (avant : 53) : `vie` et `braise` de f14_commun.py partent de TC.
- Le modèle d'ampoule Poly Haven a son propre filament lumineux (force 10) : il restait blanc dans la nuit. Il s'éteint maintenant avec l'ampoule (FPH dans f14_lampe.py).
- La chaînette pendait dans le verre (3,6 cm de l'axe, verre de 4,05 cm) : bec de la douille allongé (4,2 cm), elle pend à 4,8 cm. La main la prend à 37, elle reste tendue jusqu'à 63 ; la main ne touche ni l'ampoule ni le verre.
- Épaule du bras levé : le tissu tassé se déchirait en éclats blancs ; `defroisse()` de f14_commun.py le lisse (Taubin, sans rétrécir) dans chaque pose.

- L'ampoule allumée grouillait (la boule de lumière dans le verre changeait de forme à chaque image) : elle est dessinée en finition dans le profil du verre (`sans_boule()` de f02_decor.py, `boule()` de f02_fini_commun.py), avec la même force et la même couleur que la lampe ; elle meurt en braise rouge dans le verre.
- L'ampoule pend à un fil (corrigé le 29/12 à 11 h) : `fil()` de f14_lampe_fini.py le dessine avant l'air et le halo, avec l'épaisseur (5,6 mm) et la teinte de celui calculé dans f02_nuit ; ce qui est plus près de la caméra le cache. Pour le voir partout, refaire la finition de tout le plan.
- Le bras levé rejoint l'épaule (`raccord_bras.py`, ajouté à la scène le 29/12 à 11 h 02). Les images entières 59 à 71 calculées avant n'ont pas ce raccord : à côté des images refaites, un petit éclat bleu clignoterait à droite du cou. Les recalculer (`f14_lampe 59-71 2 8`, 7 images) avant la ligne « bord » 65-97 ; à partir de 73, aucune différence.

## Fichiers
- `plans/f14_lampe.py` la scène, `plans/f14_lampe_fini.py` la finition (halo qui meurt avec l'ampoule, rayon de lune, poussière, exposition qui remonte : l'œil s'habitue), `plans/f14_commun.py` les temps, l'ampoule, la lune, la fenêtre, les poses.
- L'atelier habillé vient de `plans/f02_decor.py` (le même que f02_nuit), sans les commandes.
- Le menuisier : cinq poses de mêmes jambes et de même maillage, `lib/bl/gens_menuisier_lampe.npz` (bras levé, doigts sur la chaînette) puis `gens_menuisier_bras1..4.npz` (le bras redescend), fabriquées par `plans/f02_gens_fab.sh <noms>`. La classe Poses de f02_decor.py passe de l'une à l'autre (courbe de Catmull-Rom).

## Temps (24 i/s)
1-37 la main monte vers la chaînette · 47-51 elle tire de 2 cm ; 51 clic (2,1 s, « la lampe ») · 52-60 l'ampoule meurt (0,57 à 52, 0,18 à 54), le filament rougit un peu plus longtemps · 63 il lâche, la chaînette se balance · 63-94 le bras redescend · jusqu'à 108 le bleu, immobile.

## Réglages (variables d'essai)
WATT 46, NUIT 34 (fenêtre), LUNE .85, CIEL 1.15, DIR 60 (sens du menuisier), ECART, COTE (main par rapport à l'ampoule), PX PY PR (perceuse au repos, rond de sciure sur le plateau vide), CX.. TZ (caméra). Finition : HALO .010, POUS .8, RAYON .020, POUSB .5, OEIL 1.1 (montée de l'exposition après le clic), EXPO 1.

## Reprendre
`./ep.sh f14_lampe 1,46,57,100 960x402 8` ; mouvement `./bout.sh f14_lampe 1-108 3`.
