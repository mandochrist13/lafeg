# Crédits et sources

Les plans sont numérotés de `01` à `@@N:f20_president@@`, dans l'ordre du film (voir [`SPEC.md`](SPEC.md)).

## À recopier dans la description de la vidéo

> Musique : « Clothe the Fields With Plenty », Axletree, via Free Music Archive
> (https://freemusicarchive.org/music/Axletree/music-from-a-hampshire-farm/clothe-the-fields-with-plenty/), licence Creative Commons Attribution 4.0
> (https://creativecommons.org/licenses/by/4.0/). Musique modifiée pour ce film : coupée, mixée, dernier accord prolongé, un balafon ajouté.
>
@@MENTIONS@@
>
> Images et voix de synthèse, sauf la photo officielle du président et les pages des plateformes de la FEG. Les documents posés sur la table sont montrés d'après les originaux : rapport du Haut Conseil pour l'Investissement, rapport du Gabon Economic Forum, Déclaration de Libreville.

La mention de la musique et celles des sons sont **obligatoires** (licences CC BY). Les deux dernières phrases évitent toute confusion : l'atelier, la salle et les
personnages du film n'existent pas.

## Éléments de la FEG

| Élément | Source |
|---|---|
| Photo du président (plan @@N:f20_president@@) | `public/images/président2.png`, photo officielle, montrée comme un tirage, avec son fond d'origine. Aucune retouche ; son visage n'est jamais recréé en 3D. |
| Logo (plan @@N:f20_president@@) | `video/feg-portrait-kit/assets/img/feg-logo.png`, le logo de la FEG, en relief, sans déformation. |
| Pages montrées (plans 13 à 16) | `platform.lafeg.ga` et les sites qu'elle ouvre (Guide numérique, CVthèque, salles), capturés le 28 décembre 2026. Pages allégées pour le film : logo, publicités, nom de la société et prix de la salle masqués ; aucun mot n'y est ajouté. |
| Rapport du Haut Conseil pour l'Investissement (plan @@N:f12_juin@@) | Couverture refaite d'après l'image fournie par la FEG le 30 décembre 2026 : mêmes titres, même orthographe, même logo ; lettres un peu plus grandes pour se lire à l'écran, sans les deux lignes du bas. Le rapport est modélisé. |
| Rapport général 2026 du Gabon Economic Forum et Déclaration de Libreville (plan @@N:f12g_declaration@@) | Image de la couverture et PDF de la Déclaration fournis par la FEG, reproduits tels quels sur du papier modélisé. |
| Formulaire « Ex: Charles » (plan @@N:f18_charles@@) | L'Espace Membres FEG, page publique de demande d'accès, capturée le 28 décembre 2026. |
| Textes et dates | Les documents remis par la FEG (deux suivis d'activités, la synthèse du Haut Conseil pour l'Investissement, la Déclaration de Libreville), les communiqués officiels et la presse, vérifiés dans [`recit/faits.md`](recit/faits.md). |
| Contour du Gabon (planche, plans @@N:f15_gabon@@ à @@N:f18_charles@@) | [Natural Earth](https://www.naturalearthdata.com/), domaine public ; percé en points pour ce film. |

En dehors de ces documents, les institutions sont seulement nommées, en toutes lettres ou par leur sigle : aucun de leurs logos, aucun bâtiment officiel, aucune personne réelle recréée.

## Décors, matières et objets

La colonne « Plans » donne les plans dont la scène peut utiliser l'élément ; il n'y est pas toujours visible.

| Plans | Type | Élément | Auteur | Licence |
|---|---|---|---|---|
@@ELEMENTS@@

La planche, la chaise percée, la table, la salle, l'atelier, le mur d'outils, les copeaux, les papiers et la photo encadrée sont modélisés pour ce film, comme les jouets
de bois (le camion, le cargo, les trois contrôleurs), le sapin de lattes et la guirlande. Le camion et le cargo ne copient aucune marque.

**Personnages** : corps de [MakeHuman / MPFB](https://static.makehumancommunity.org/) (CC0), vêtements du même projet ou faits pour le film. Aucun ne
représente une personne réelle ; on les voit de dos, de loin ou d'en haut.

## Polices

| Police | Où | Droits |
|---|---|---|
| Hyundai Sans Head Office | Dates et repères posés sur les images, sous-titres, carton « FEG » sur la table, page du président, page des vœux, image de couverture | Fournie par la FEG (`public/Police Feg/`), comme dans les films précédents. Le fichier la dit réservée à Hyundai Motor Company : **autorisation à confirmer par la FEG** |
| EB Garamond (The EB Garamond Project Authors) | Titres de la couverture du rapport du Haut Conseil (plan @@N:f12_juin@@) | Libre (SIL Open Font License 1.1) |
| Caveat (The Caveat Project Authors) | Écriture à la main : notes sur la planche, ardoises, feuille de route, panneaux de bois, formulaires | Libre (SIL Open Font License 1.1) |
| Inter (The Inter Project Authors) | Faux texte imprimé, volontairement illisible, des trois formulaires (plan @@N:f12f_feuille@@) | Libre (SIL Open Font License 1.1) |

## Musique

| Titre | Auteur | Licence | Page | Ce qui a été changé |
|---|---|---|---|---|
| Clothe the Fields With Plenty | Axletree (album *Music From A Hampshire Farm*) | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) | <https://freemusicarchive.org/music/Axletree/music-from-a-hampshire-farm/clothe-the-fields-with-plenty/> | Passages coupés et montés sur le film, arrêt net au clic de la lampe ; le niveau baisse quand la voix parle ; le dernier accord prolongé avec ses propres notes ; un balafon ajouté |

**Balafon, marimba, kalimba et cloches à main** : Versilian Community Sample Library, Versilian Studios, CC0 1.0, <https://github.com/sgossner/VCSL>, accordés sur la musique (ré majeur).

## Voix

Deux voix de synthèse, celle du menuisier et celle de la voisine. Le texte est écrit pour ce film. Les phrases du président sont lues par
le menuisier : la voix du président n'est jamais imitée.

## Bruitages et ambiances

| Son | Titre d'origine | Auteur ou archive | Licence | Page |
|---|---|---|---|---|
@@SONS@@

## Outils

Blender 5.3 (GPL), moteur Cycles et débruiteur Open Image Denoise, transformation de couleur AgX, MakeHuman / MPFB, NumPy, OpenCV, ffmpeg.
