# bf_a17 « Plus d'un sur dix » (79,25 → 82,25 s, 72 images)

Notre fanal au nœud bleu et blanc, de près, parmi des dizaines d'autres ; la caméra monte d'un coup et bascule : ce sont huit conteneurs pleins de lampes sur un navire qui en porte soixante-dix. Peint sur le quai : « + de 10 % du capital détenu par le public ». À la fin la caméra traverse la brume du matin ; A18 en sort.

| Fichier | Rôle |
|---|---|
| `bf_a17_commun.py` | tout ce qui est partagé : quai, navire, compte des conteneurs (`CONT`, vérifié à 70 dont 8 ouverts), lampes (`LAMPES`), caméra (`position`, `penche`, `focale`, `cam`), texte (`TEXTE`, `LONG`, `LIGNE`) |
| `bf_a17.py` | la scène. Un seul calcul par image, trois lumières séparées : `lampes`, `ciel` (l'aube de A18), `est` (la lueur rasante du soleil qui vient). La lumière des 751 lampes est posée d'avance sur le fond et les parois des conteneurs : pas de bruit, pas de scintillement |
| `bf_a17_fini.py` | la finition : dosage des trois lumières (`dosage`, `rasante`), texte peint (`peinture`, `texte`), un point, une lueur et un halo par lampe (`points`), lampadaires et mer de A18, éclat du phare (`eclat`), flou de bougé, brume |
| `bf_a17_brume.py` | la brume du raccord, commune à A17 et A18 : `voile_brume(image, t)` |
| `bf_a17_film.py` | la suite : range les images calculées, puis fait la finition |
| `lib/bf_a17/` | contreplaqué du fond des conteneurs (dérivé de « plywood », Poly Haven, CC0) |

## Changer le texte ou le chiffre
`TEXTE` dans `bf_a17_commun.py` (« 10 % » avec espace insécable), puis refaire l'étape 3 seulement. `LONG` = longueur de la ligne en mètres : 70 m font 1 500 px à 80,6 s.

## Raccord avec A18
Dans `plans/bf_a18_fini.py`, fonction `fini`, juste avant `return y` :

    from bf_a17_brume import voile_brume; y = voile_brume(y, t)

La brume part à 82,05, couvre 90 % à la coupe (82,25), a disparu à 82,54.

## Essai
`./ep.sh bf_a17 2,17,57 960x402 12`

## Rendu final (depuis `$B`)
Les 72 images sont calculées. Ne pas en sauter : essayé, le bastingage (un trait clair d'un point, devant la mer) disparaît des images refaites et clignoterait.

**1. Le calcul**, en arrière-plan :

    (setsid nohup ./rendu.sh bf_a17 1-72 1 1600x670 14 > /dev/null 2>&1 < /dev/null &)

**2. Le rangement, lancé juste après, en même temps** (indispensable : une image brute pèse 75 à 100 Mo ; elle est nettoyée, rangée à 11 Mo dans `final/bf_a17_c/` (0,8 Go en tout), puis vidée ; s'arrête seul après l'image 72) :

    (setsid nohup nice -n 5 venv/bin/python plans/bf_a17_film.py range 1-72 > out/bf_a17_range.log 2>&1 < /dev/null &)

**3. La finition, quand `out/bf_a17_range.log` finit par TERMINE** (deux moitiés en même temps) :

    (setsid nohup venv/bin/python plans/bf_a17_film.py film 1-72 --part 0/2 > out/bf_a17_film0.log 2>&1 < /dev/null &)
    (setsid nohup venv/bin/python plans/bf_a17_film.py film 1-72 --part 1/2 > out/bf_a17_film1.log 2>&1 < /dev/null &)

Résultat : `fini/bf_a17/fini_0001.png` à `fini_0072.png`, en 1920x1080. Pour changer le texte, la lumière ou les couleurs : refaire l'étape 3 seulement.

**4. La brume sur A18** (faite le 26 décembre ; à refaire chaque fois que A18 est fini ou rangé de nouveau) :

    venv/bin/python plans/bf_a17_brume.py raccord final/bf_a18_v final/bf_a18_brume && ./ranger.sh final/bf_a18_brume bf_a18 1-8

Huit images, `fini_0001.png` à `fini_0008.png` ; celles de `final/bf_a18_v` ne sont pas touchées.

### Coût mesuré
Image 57 en 1600x670, 14 échantillons : 58 s de processeur, soit 14,5 s sur 4 cœurs libres, 1,16 Go. Les images proches coûtent 2,2 à 3 fois plus (mesuré en 960x402 aux images 2, 8, 17, 24, 36, 57, 72). Les 72 images : 102 min de processeur, soit **26 min sur 4 cœurs libres** ; à 12 échantillons, 22 min. En plus : rangement, 7 s de processeur par image, pendant le calcul ; finition, 4 s par image, soit 3 min à deux.

## Réglages (tous dans `bf_a17_fini.py`, étape 3 seulement)
| Nom | Effet |
|---|---|
| `MOUILLE`, `PEINTURE` | béton mouillé autour du texte (plus bas = plus sombre), blanc de la peinture. Contraste mesuré du texte : 7,8 à l'image 36, 6,6 à l'image 57 |
| `C_CIEL`, `S_CIEL` | contraste et couleurs vus du ciel (1 % des points les plus sombres à 17 sur 255 à l'image 57) |
| `EST0`, `EST1` | lueur du soleil qui vient, à gauche dans l'image, au début et à la fin |
| `V_NOUS`, `V_PRES`, `FLAMME` | flamme de notre fanal, des dix voisins, et sa forme |
| `NOEUD` | bleu du tissu de notre fanal sous une lumière très dorée (images 1 à 16) |
| `COUL`, `OR0`, `OR` | teintes des points et des lampes |