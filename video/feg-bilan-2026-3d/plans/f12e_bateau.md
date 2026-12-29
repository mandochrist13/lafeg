# f12e_bateau — un petit cargo de bois sur une mer de copeaux

Voix (définitive) : « Pour mes charnières, une compagnie de navigation. », de 0,45 à 3,0 s ; le choc du quai (3,2 s) tombe juste après.
Images 1 à 103 (95 utiles + 8 de marge). Même établi, même nuit, même ampoule que `f04_charniere`.

## Fichiers
- `jouet_bateau.py` : le cargo (22 cm) et les aides de bois taillé / tourné / peinture usée. `bateau(mat=None, charge=True)`. Sert aussi à `f21_voeux`.
- `f12e_bateau_temps.py` : **tous les instants et les cotes** (lus par la scène et par la finition).
- `f12e_bateau_commun.py` : trajet du cargo (`x_bateau`, `pose_bateau`), mer (`mer`), quai (`quai`).
- `f12e_bateau.py` : décor, lumière, caméra. `f12e_bateau_fini.py` : poussières + étalonnage de f04 (expo .75, grain .012).

## Caler un geste
- `CHOC = 77` : image où l'étrave touche le quai (3,2 s). Tout le trajet, la houle, l'onde du choc et la bouffée de poussière se recalent dessus.
- `ELAN` : vitesse qui reste au choc (0 : aucun choc ; .30 : petit choc). `TRAJET` : chemin parcouru depuis l'image 1.

## Lumière (une seule source à nommer : l'ampoule)
- `LAMPE` : la baladeuse de f04, au fond à droite. `CONTRE` : petite lampe rasante dans l'axe de l'ampoule floue, c'est elle qui fait briller la mer à contre-jour. `SOL` : place de l'ampoule floue, posée comme un soleil bas.
- `VOLET` : carton chaud, vu seulement dans les reflets : c'est ce que reflète la lame de laiton dressée. `CARTON` : léger débouché du flanc.
- Tout se règle par variable d'environnement pour un essai : `LAMPE=… VOLET=… ./ep.sh f12e_bateau 60 640x268 8`.

## Mer
Environ 1 460 copeaux (`ruban` de f04), en rangs : petits contre la coque, plus gros au loin, et des rubans presque plats dessous. `etat(f)` donne pour chacun : le roulis en onde (jusqu'à 20°) au passage de l'étrave, le soulèvement (jusqu'à 7 mm), l'écart que la coque lui impose, puis l'onde du choc.

## Calcul final (1600x670, 12 échantillons ; 37 à 46 s par image, trois Blender à la fois)
Toute l'image bouge (la mer entière roule doucement jusqu'à la fin) : une image sur une. Les copeaux ne sont pas dans la liste des objets suivis, le pas de 2 n'a pas été essayé.
```
./rendu_suivi.sh f12e_bateau 1-103 1 1600x670 12
```

## Relecture (images 1, 24, 42, 60, 78, 95 et 103 regardées, la 103 en taille réelle)
- Cela paraît-il filmé ? Oui : laiton, bois peint écaillé et copeaux à contre-jour tiennent en taille réelle.
- Ce qui trahit la 3D : quelques copeaux du premier rang entrent un peu l'un dans l'autre quand ils roulent ; la mer se referme tout de suite derrière la poupe, sans vrai sillage.
- Compris en une seconde sur un téléphone ? Oui : cargo, charnière dressée comme une voile, mer de copeaux, soleil bas.
- Le geste tombe-t-il juste ? L'étrave touche le quai à l'image 77 (3,2 s), puis la charnière tremble et l'onde part dans les copeaux.
- Rien ne flotte : la coque est noyée dans les copeaux, le quai pose sur le bois.

## Relecture du 29 décembre, 16 h 55 (relecteur du lot B)
Rien touché : ni la 3D, ni la finition. Images finales 1, 60 et 103 regardées en taille réelle, puis à 400 px, à côté de f04, f05, f06 et f12f, puis sur neuf images consécutives du calcul final (52 à 60) : mouvement régulier, clarté sans à-coup (85 au début, 76 à la fin), aucune image abîmée. Ce qui reste (copeaux du premier rang qui se touchent, mer qui se referme derrière la poupe) ne se voit pas à vitesse normale. Critique : `../feg26/spec/critique-v2-bateau-feuille.md`.

## Dernière relecture, sur les images finales (29 décembre, 19 h)
De petits reflets de laiton (bittes de l'étrave et du quai, boule du mât, charnière) s'allumaient et s'éteignaient une image sur deux après l'accostage. Retouche des images finies, sans calcul 3D : `tools/calme_eclats.py` (cinq images recalées et moyennées dans de petites fenêtres qui suivent l'objet), images 54 à 95. Commande :

    venv/bin/python tools/calme_eclats.py f12e_bateau 54-95 86 "1442,517,30,24,78-95" "1382,299,34,28,54-95" "920,528,22,22,86-88" "1475,481,54,30,54-95" "1602,483,66,28,70-95"

Images 29, 30 et 33 : un éclat de bois bousculé par la coque surgissait net en une image ; il a reçu son flou de bougé (`tools/flou_copeau.py --ecrit`).

Ne plus refinir ces images sans relancer ces deux retouches (une seule fois chacune).
