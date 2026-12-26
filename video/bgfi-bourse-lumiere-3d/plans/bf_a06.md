# bf_a06 « L'étoile est un phare » (31,50 → 37,00 s, 132 images)

L'étoile remplit le cadre ; la caméra baisse la tête : une galerie, une tour blanche, puis la maison du phare qui porte le nom BGFIBourse. Le bateau pilote passe à gauche.

| Fichier | Rôle |
|---|---|
| `bf_a06_commun.py` | tout ce qui se règle : caméra et bascule (`CAM`, `B0`, `T0`, `T1`), instants où les lampes s'allument (`lampes`), force du feu (`feu`), route du bateau (`P0`, `CAPB`, `VB`), ciel, vagues (`FORCE`), toile du décor (`TOILE`) |
| `bf_phare.py` | `phare(...)` (res = haut, moyen, loin), `maison(...)`, `texte(...)`, `rocs(...)` vrais rochers, `rochers(...)` blocs légers |
| `bf_pilote.py` | `pilote()` (accroche de la lampe : `FANAL`), `ecume(vitesse, images)`, `FEUX` et `monde(p, etat)` pour la finition |
| `bf_a06.py` | scène Blender. Trois façons de calculer : image entière (`ENTIER=1`), une couche du décor (`COUCHE=nuit`…), ou seulement l'eau et le bateau (automatique dès que le décor existe) |
| `bf_a06_decor.sh` | calcule une fois le décor immobile, en cinq couches de lumière, dans `lib/bf_a06/decor/` |
| `bf_a06_fini.py` | recadre le décor selon la bascule et l'éclaire, puis ciel, reflets des lampes et des faisceaux, sillage, faisceaux, étoile, flou de bougé, courbe |
| `bf_a06_prep.py` | une fois, déjà fait : allège les six rochers Poly Haven (CC0) de `dl/a06_ph/` dans `lib/bf_a06/rocs.blend` |

## Rendu final
Le décor en couches est déjà calculé (`lib/bf_a06/decor/`, cinq fichiers) : passer directement à l'étape 2.
1. *(seulement si le phare, la maison, les rochers, les palmiers ou les lampes changent)* `./bf_a06_decor.sh 2300x950 32`. Si seule la lune change : `./bf_a06_decor.sh 2300x950 32 nuit`.
2. `./rendu.sh bf_a06 1-132 1 1600x670 24` : pas de 1, 24 échantillons, images brutes dans `final/bf_a06/`.
3. En même temps : `venv/bin/python tools/suivi.py bf_a06 1-132` : finition au fil de l'eau dans `fini/bf_a06/`, copie légère dans `final/bf_a06_c/`. Vérifié : la finition donne la même image depuis la copie légère, donc `--refait` marche.

**Pas d'images sautées** (`--pas 1`) : le bateau avance de 4 à 5 points par image et l'eau bouge, le recalage entre voisines donnerait un bateau double. Ce n'est pas utile non plus : à l'étape 2 Blender ne calcule que la bande du bas (rien avant l'image 33, puis 40 % de l'image en moyenne sur 100 images). Le décor, lui, est recadré à partir des couches : la caméra tourne sans se déplacer, donc aucune parallaxe (écart mesuré : 0 point).

## Coût mesuré
| Étape | Horloge, machine très chargée (17 à 24 calculs pour 4 cœurs) | Processeur |
|---|---|---|
| Décor, 5 couches en 2300x950, 32 échantillons (**déjà fait**, une seule fois) | 56 + 86 + 93 + 150 + 169 s = 9 min 14 s | |
| Images 1 à 32 (ciel et tour : rien à calculer) | 0,8 s | |
| Images 33 à 132, 1600x670, 24 échantillons | 59 et 67 s (images 85 et 47) | environ 40 s, soit 10 à 12 s sur machine libre |
| Finition d'une image | 4 à 12 s | 5 s |

Total pour le plan : environ 1 h 45 si la machine reste aussi chargée, environ 20 minutes si elle est libre. Mémoire : 1,1 Go pour Blender, 1,1 Go pour la finition. Si le temps manque, 16 échantillons suffisent sans doute (images 96 et 132 regardées en 960x402 : propres ; pas essayé en 1600x670).

## Réglages utiles
- Écume d'étrave : `ecume(..., lueur=.13)` dans `bf_a06.py` (0 = aucune clarté propre). Reflets des feux du bateau : les quatre poids de la ligne `J * np.array([.02, .14, .05, .65])` dans `bf_a06_fini.py` (blanc, rouge, vert, lampe) ; monter le rouge le fait virer au rose.
- Essais : `ENTIER=1 ./ep.sh bf_a06 85 960x402 12` recalcule tout sans les couches ; sans `ENTIER`, seulement la bande. `SANS_ETOILE=1` devant la finition retire l'étoile et les faisceaux.
- La lampe arrière du bateau est provisoire : cacher `PIL["provisoire"]` et accrocher `bf_fanal` au point `PIL["fanal"]`.
