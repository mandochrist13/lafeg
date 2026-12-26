# Les huit personnages du film (`plans/bl_gens.py`)

Image des huit : `bgfi/planche-gens.jpg` (de dos, légers devant et moyens derrière ; de trois quarts dos ; de nuit avec leur lampe). À côté de l'héroïne (`bl_dame.dame`), ils se posent de la même façon : ils regardent vers +Y quand `rz = 0`, le sol est à z = 0. Ils sont faits pour être vus de dos, de loin ou d'en haut.

| Nom | Qui | Taille | Lampe | Pose | Tenue | Milliers de triangles (complet / moyen / léger) |
|---|---|---|---|---|---|---|
| `homme_chemise` | homme de 40 à 45 ans | 1,76 m | main gauche | debout, appui à droite, tête un peu levée | chemise claire à fines rayures, pantalon sombre, souliers noirs | 384 / 124 / 9 |
| `maman` | femme de 60 ans, ronde | 1,63 m | main gauche | debout, tête tournée d'un rien vers la droite | grande robe verte à cabosses de cacao, foulard ocre | 593 / 215 / 9 |
| `jeune` | jeune homme | 1,80 m | main droite | debout, pied droit en avant | tee-shirt moutarde, jean, sac à dos marine, chaussures de toile | 419 / 141 / 14 |
| `etudiante` | jeune femme | 1,66 m | main gauche | debout, appui à gauche | chemisier blanc, jupe bleue à crosses de fougère, tresses attachées | 398 / 191 / 18 |
| `ancien` | homme de 75 ans | 1,72 m | main droite | debout, bien droit | grand boubou crème brodé, pantalon du même tissu, toque brodée, sandales | 407 / 122 / 11 |
| `marchande` | taille de l'héroïne | 1,72 m | main droite | panier d'oranges au bras gauche | camisole et pagne violets à calebasses, foulard noué | 511 / 263 / 18 |
| `conseillere` | conseillère de la société | 1,70 m | aucune | un dossier sous le bras gauche | tailleur gris-bleu, chignon bas, souliers plats | 453 / 169 / 16 |
| `conseiller` | conseiller de la société | 1,78 m | aucune | bras le long du corps | costume anthracite, chemise blanche | 337 / 187 / 29 |

## Les poser

```python
import sys, math; sys.path.insert(0, "plans")
from bl_gens import personne, copie

personne("maman", (1.2, 0, 0), rz=.2, lampe=9.)                 # complet, lampe allumée de 9 W, textures 4k
personne("jeune", (2.1, .4, 0), rz=-.1, lampe=0)                # sans lampe : lampe=0 ou lampe=None
personne("conseiller", (0, 3, 0), rz=math.pi)                   # il n'a jamais de lampe, quel que soit le réglage
for x, y, a in places:
    copie("etudiante", (x, y, 0), a, lampe=7., teinte=(.8, .9, 1))   # foule : version légère, maillages partagés
```

- `personne(nom, loc, rz=0., lampe=9., res="4k", teinte=None, leger=False, eclat=45., ech=1.)`
- `copie(...)` : la même fonction, avec `leger=True` par défaut (à prendre au-delà de 10 m environ).
- Résultat : un dictionnaire. `r["vide"]` est l'objet à déplacer ou à animer ; `r["lampe"]` et `r["feu"]` (la lumière) n'existent que si la lampe est posée. `r["feu"].data.energy` règle ou anime la lumière.
- Trois niveaux : **complet** (`res="4k"`, le réglage d'origine, jusqu'à 3 m), **moyen** (`res="2k"`, vêtements sans subdivision et lampe en 2k, pour 3 à 10 m), **léger** (`leger=True`, au-delà de 10 m).
- `teinte` multiplie la couleur du vêtement uni (chemise, tee-shirt, boubou, chemisier) de cet exemplaire ; elle ne change ni les pagnes ni les costumes.

## Poids et temps

- Mémoire de Blender avant l'image : environ 0,3 Go par personnage complet (0,6 Go pour le premier). Les copies ne coûtent presque rien : tous ceux du même nom partagent leurs maillages.
- **Mémoire pendant l'image** : avec les huit en version complète dans la même scène, le système a arrêté mes calculs faute de mémoire (4,5 à 7,9 Go au moment de l'arrêt). Au-delà de deux ou trois personnages, prendre `res="2k"` ou `leger=True`.
- Pose dans une scène : 0,1 à 0,7 s la première fois pour chaque personnage, puis instantané. 48 copies légères avec leurs lampes : 1,6 s.
- Calcul d'une image, machine partagée : les huit en version complète, 1920 × 620, 20 échantillons, 53 s ; les huit de nuit en version moyenne, 1280 × 412, 12 échantillons, 23 s ; 48 copies légères de nuit avec leurs lampes, même taille, 38 s.

## Les pièges

1. **Jamais de face.** Les visages sont lisses, sans traits, et les vêtements ne sont finis que pour le dos et les côtés (la chemise du conseiller n'a pas de cravate). Caméra dans le dos, de trois quarts dos, ou en hauteur ; le profil passe de loin. Attention aux vitres et à l'eau : dans la salle de l'A14, la vitre reflète le devant du conseiller (visage lisse, chemise sans cravate) ; garder ce reflet très sombre.
2. **Une seule pose par personnage** : tous les exemplaires d'un même nom sont identiques. Pour une foule, varier `rz`, `teinte` et `ech` (de 0,96 à 1,04), et ne pas mettre deux fois le même nom côte à côte : cela se remarque, surtout les robes imprimées. Garder des teintes proches du gris ou du crème ; prises au hasard, elles donnent des chemises roses. Personne ne marche ni ne s'assoit.
3. **Versions moyenne et légère : ce qui est caché sous un vêtement est retiré** (sinon le dessous perçait le tissu par endroits). Ne pas masquer un vêtement seul : il n'y a rien dessous. La version complète garde toutes ses pièces.
4. **Déplacer `r["vide"]`**, jamais les objets à l'intérieur : ils appartiennent à tous les exemplaires.
5. **Version légère** : pas de cheveux en fibres, lampe sans vraie flamme, et peu de facettes. Pas plus près que 10 m environ, et jamais vue d'en dessous.
6. **Chaque lampe est une vraie lumière.** Beaucoup de lampes rendront l'image plus lente et plus bruitée (mesuré jusqu'à 48 lampes seulement) : pour les plus lointaines, `r["feu"].data.energy = 0` éteint la lumière mais laisse le verre brillant. `lampe=0` retire la lampe entière.
7. **Place** : compter 0,8 m entre deux personnes ; la marchande et la conseillère tiennent un panier ou un dossier qui avance de 37 cm.
8. **Mains** : crédibles à 3 m, à ne pas montrer de près. La main qui tient la lampe reste fermée, même avec `lampe=0`.
9. Le conseiller lit ses étoffes dans `lib/human/homme.blend` : ne pas déplacer ce fichier.

## Refaire ou modifier un personnage

- Morphologie et pose : `plans/bl_gens_noms.py`. Patrons et accessoires : `plans/bl_gens_tenues.py`. Tissus : `MATIERES` dans `plans/bl_gens.py`. Imprimés originaux : `plans/bl_gens_pagnes.py`.
- `plans/bl_gens_fab.sh maman` refait un personnage (1 à 3 min selon la charge de la machine, tissu simulé) et écrit `lib/bl/gens_maman.npz`. Après la maman ou la marchande, relancer `venv/bin/python plans/bl_gens_retouche.py`. Le conseiller a son propre script : `plans/bl_gens_conseiller.sh`.
- `plans/bl_gens_essai.sh` vérifie tous les appels (avec et sans lampe, copies, version légère) et compte les triangles : journal `out/bl_gens_compte.log`.
- `plans/bl_gens_revue.py` calcule les images de contrôle (la liste est en tête du fichier).

## Pas fait, pas revu

- La marche de l'héroïne (`dame(..., pose="marche")`) n'est pas faite.
- La dernière retouche de l'ourlet de la maman (rendu régulier, à 4 à 6 cm du sol) n'a été vue qu'en dessin simple, sans vrai rendu. Sur la planche, on voit encore l'ourlet d'avant.
- Vues d'en haut : contrôlées en vrai rendu pour sept personnages ; pour le conseiller, seulement en dessin simple ; pas en foule.
