# Relecture — FEG, film du stand JNEC 2026 (« La boucle », papier découpé)

## Version 2 : papier découpé et nouvelle musique

Demande : « utilise le modèle papier découpé et change la musique ».

- **Le papier découpé :** aucun modèle du dépôt ne porte ce nom. Le film a donc été repris dans un style de papier découpé, animé image par image :
  - chaque objet est fait de formes de papier de couleur posées les unes sur les autres, avec leur ombre ;
  - une texture de papier couvre toute l'image, et deux collines de papier forment le décor ;
  - les phrases sont des cartes de papier crème, et les repères des étiquettes ;
  - les textes sont posés et retirés comme des pièces de papier ;
  - le film avance par images de 1/15 s, et les pièces bougent un peu d'une image à l'autre.
- **La musique :** « Elevated Mood with Acoustic Guitar », de ViraMiller (CC BY 4.0), remplace « Find Yourself ». Elle est remontée en une boucle de 60 s, sans fondu.

## Contrôle automatique

`npx --yes hyperframes@0.9.41 check` : **0 erreur**, contrôle passé.

| Contrôle | Résultat |
| --- | --- |
| Lint | 0 erreur. 2 avertissements : le film tient dans un seul fichier (une seule prise continue), et la piste jaune pourrait montrer un point à son départ (il est caché sous la station). |
| Exécution | 0 erreur |
| Mise en page | 5 avertissements « pivot » sur des objets de l'emblème : ils tournent pendant qu'ils tombent, ce que l'outil confond avec une dérive. |
| Mouvement | 0 problème |
| Contraste | 27 textes sur 27 conformes (WCAG AA) |
| Lecture | 0 problème |
| Audio | 0 problème |

Aucun texte de lecture ne fait moins de 28 px. Seul le crédit de la musique est en petit (20 px).

## Ce que la relecture a corrigé

### Version 2

| Moment | Problème | Correction |
| --- | --- | --- |
| Tout le film | Le contrôle lisait la texture du papier, posée sur toute l'image, comme un cache opaque. | La texture est marquée comme décor. |
| Décor | Les collines se voyaient à peine. | Couleurs plus marquées, et une ombre au-dessus de chaque bord découpé. |
| Repères | Les étiquettes étaient en 26 px. | 28 px. |
| Carte de fin | La citation du thème laissait « Gabon » seul sur sa ligne. | Lignes équilibrées. |
| Carte de fin | La ligne protocolaire arrivait trop tard pour être lue. | Elle arrive juste après le titre. |
| Boucle | La première et la dernière image différaient d'environ un pixel : les textes et le symbole du recyclage tournaient autour d'un autre point. | Les deux images sont identiques. Le passage de la fin au début est un pas d'animation comme les autres. |

### Version 1

Le film a été vu en images fixes, puis en gros plan aux moments clés.

| Moment | Problème | Correction |
| --- | --- | --- |
| 15–35 s | Les objets des cinq étapes étaient petits et dispersés autour du cercle, et les bacs de tri collaient au bord de l'image. | À chaque étape, une grande vignette au centre de la boucle montre l'étape, la bouteille y entre et en ressort. Ensuite la vignette se range en petit face à sa station : la boucle complète résume les cinq étapes. |
| 20–22 s | Les objets triés passaient devant les bacs. | Ils passent derrière le bord des bacs, comme rangés dedans. |
| 8–11 s | La pile assombrie faisait une ligne dure à mi-hauteur. | L'ombre se fond en dégradé. |
| 46–48 s | « Déchets électroniques » sortait de l'image, et les étiquettes arrivaient trop lentement. | Étiquettes décalées vers la gauche, rythme plus serré. |
| Lignes | Des mots seuls en fin de ligne (« vies. », « quartier. », « objets. »). | Lignes équilibrées. |
| Fin | Le nom du ministère était en 26 px. | 28 px, sur deux lignes. |
| Fin | Une ligne de texte quittait l'écran trop tôt. | Ligne raccourcie, gardée plus longtemps. |

## Rendu

| Fichier | Contenu |
| --- | --- |
| `renders/FEG-JNEC-2026-stand-boucle-60s.mp4` | Le film pour l'écran du stand : 1920 × 1080, 30 i/s, H.264 + AAC, 60,0 s, 17,4 Mo, rendu en 2 min. |
| `renders/FEG-JNEC-2026-stand-boucle-60s-whatsapp.mp4` | La copie pour WhatsApp : 1920 × 1080, 6,4 Mo. |

Vérifications sur le fichier rendu :

- **Durée :** 1 800 images, 60,0 s.
- **Images noires :** aucune.
- **Son :** −15,5 LUFS, crête vraie −3,7 dBFS.
- **Boucle :** la dernière image et la première ne diffèrent que par le bruit de compression. Aucun pixel ne s'écarte de plus de 60 niveaux sur 255, et seuls 343 pixels s'écartent de plus de 24.

## À valider

1. **Le chiffre.** « 1 000 tonnes de déchets, chaque jour, Grand Libreville » vient du teaser officiel des JNEC. Le film le cite sans autre source.
2. **La carte de fin.** Le logo de la FEG et le nom du Ministère de l'Environnement et du Climat sont côte à côte, sans « organisé par ». Le ministère n'y figure qu'en texte, faute d'un logo en bonne définition ; je peux l'ajouter si vous me l'envoyez.
3. **La ligne protocolaire.** « Sous le très haut patronage du Président de la République, Chef de l'État, Chef du Gouvernement, S.E. Brice Clotaire Oligui Nguema » est reprise du teaser.
4. **Le lieu.** La carte de fin indique « Libreville », sans le lieu exact.
5. **Les exemples.** Les pavés, le mobilier, « une matière première, une activité, des emplois » sont des illustrations, pas des chiffres.
6. **Les filières.** Les six filières citées sont un choix éditorial : plastiques, métaux, papiers et cartons, verre, pneus, déchets électroniques. On peut les ajuster selon les filières mises en avant aux JNEC.
7. **La phrase de la FEG.** « La FEG s'engage. Avec les entreprises, pour des filières créatrices de valeur. »
8. **La musique.** SoundHill, « Find Yourself », comme les autres films de la FEG. Pour une diffusion publique sur le stand, il faut vérifier que la licence le permet.

## Diffusion sur le stand

Sur une clé USB, réglez le téléviseur ou le lecteur en lecture répétée (« repeat ») : la dernière image du film est la première, et la boucle ne se voit pas. Le film se comprend sans le son.
