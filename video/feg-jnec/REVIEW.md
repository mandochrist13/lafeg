# Relecture — FEG, film du stand JNEC 2026 (« La boucle »)

## Contrôle automatique

`npx --yes hyperframes@0.9.41 check` : **0 erreur**, contrôle passé.

| Contrôle | Résultat |
| --- | --- |
| Lint | 0 erreur. 2 avertissements : le film tient dans un seul fichier (une seule prise continue), et la piste jaune pourrait montrer un point à son départ (il est caché sous la station). |
| Exécution | 0 erreur |
| Mise en page | 5 avertissements « pivot » sur des objets de l'emblème : ils tournent pendant qu'ils tombent, ce que l'outil confond avec une dérive. |
| Mouvement | 0 problème |
| Contraste | 1 avertissement : à 3,3 s, un objet qui tombe passe un instant derrière le « 01 » jaune. |
| Lecture | 6 avertissements sur la carte de fin à 0 s. Le film tourne en boucle : cette carte reste en fait affichée environ 7 s (de 53 s à 60 s, puis 0,4 s). |
| Audio | 0 problème |

Aucun texte ne fait moins de 28 px.

## Ce que la relecture a corrigé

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
| Boucle | L'accent du « É » de « DÉCEMBRE » était rogné à la fin du film, mais pas au début. | Les volets des textes laissent de la marge aux accents. La première et la dernière image sont identiques. |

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
