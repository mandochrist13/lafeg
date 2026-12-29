# Crédits et sources

Les plans sont numérotés de `01` à `24`, dans l'ordre du film (voir [`SPEC.md`](SPEC.md)).

## À recopier dans la description de la vidéo

> Musique : « Clothe the Fields With Plenty », Axletree, via Free Music Archive, licence Creative Commons Attribution 4.0
> (https://creativecommons.org/licenses/by/4.0/). Musique coupée et mixée pour ce film.
>
@@MENTIONS@@
>
> Images et voix de synthèse, sauf la photo officielle du président et les pages des plateformes de la FEG.

La mention de la musique et celles des sons sont **obligatoires** (licences CC BY). La dernière phrase évite toute confusion : l'atelier, la salle et les
personnages du film n'existent pas.

## Éléments de la FEG

| Élément | Source |
|---|---|
| Photo du président (plan 24) | `public/images/président2.png`, photo officielle, montrée comme un tirage, avec son fond d'origine. Aucune retouche ; son visage n'est jamais recréé en 3D. |
| Logo (plan 24) | `video/feg-portrait-kit/assets/img/feg-logo.png`, le logo de la FEG, en relief, sans déformation. |
| Pages montrées (plans 13 à 16) | `platform.lafeg.ga`, capturées le 28 décembre 2026 : l'accueil, le Guide numérique, la CVthèque, les salles. Cadrées ; aucun mot n'y est ajouté. |
| Formulaire « Ex: Charles » (plan 22) | L'Espace Membres FEG, page publique de demande d'accès, capturée le 28 décembre 2026. |
| Textes et dates | Les deux documents de suivi remis par la FEG et la presse, vérifiés dans [`recit/faits.md`](recit/faits.md). |
| Contour du Gabon (planche, plans 20 à 22) | [Natural Earth](https://www.naturalearthdata.com/), domaine public ; percé en points pour ce film. |

Les institutions sont écrites en toutes lettres : aucun logo, aucun bâtiment officiel, aucune personne réelle recréée.

## Décors, matières et objets

| Plans | Type | Élément | Auteur | Licence |
|---|---|---|---|---|
@@ELEMENTS@@

La planche, la chaise percée, la table, la salle, l'atelier, le mur d'outils, les copeaux, les papiers et la photo encadrée sont modélisés pour ce film.

**Personnages** : corps de [MakeHuman / MPFB](https://static.makehumancommunity.org/) (CC0), vêtements du même projet ou faits pour le film. Aucun ne
représente une personne réelle ; on les voit de dos, de loin ou d'en haut.

## Polices

| Police | Où | Droits |
|---|---|---|
| Hyundai Sans Head Office | Textes de la bande du haut, sous-titres, carton du président | Police de la charte de la FEG (`public/Police Feg/`), comme dans les films précédents |
| Écriture au crayon et à la craie | Notes sur la planche, ardoises | Libre (SIL Open Font License 1.1) |

## Musique

| Titre | Auteur | Licence | Page | Ce qui a été changé |
|---|---|---|---|---|
| Clothe the Fields With Plenty | Axletree (album *Music From A Hampshire Farm*) | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) | <https://freemusicarchive.org/music/Axletree/music-from-a-hampshire-farm/clothe-the-fields-with-plenty/> | Quatre passages montés sur le film, coupés net au clic de la lampe ; le niveau baisse quand la voix parle ; un balafon ajouté |

**Balafon, marimba et kalimba** : Versilian Community Sample Library, Versilian Studios, CC0 1.0, <https://github.com/sgossner/VCSL>, accordés sur la musique (ré majeur).

## Voix

Voix de synthèse (Gemini, voix « Algenib » pour le menuisier). Le texte est écrit pour ce film. Les phrases du président sont lues par le menuisier, jamais
imitées.

## Bruitages et ambiances

| Son | Titre d'origine | Auteur ou archive | Licence | Page |
|---|---|---|---|---|
@@SONS@@

## Outils

Blender 5.3 (GPL), moteur Cycles et débruiteur Open Image Denoise, transformation de couleur AgX, MakeHuman / MPFB, NumPy, OpenCV, ffmpeg.
