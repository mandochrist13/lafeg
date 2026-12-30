# « Apportez votre chaise », le bilan 2026 de la FEG en 3D réaliste

Le film de fin d'année de la Fédération des Entreprises du Gabon : ce qu'elle a fait en 2026, les outils numériques qu'elle a créés, et une
invitation à la rejoindre en 2027. 3 min 36, 1920 × 1080, 24 images/s, 28 plans calculés dans Blender 5.3 (moteur Cycles, sur processeur),
finis et étalonnés en Python, avec voix, musique, bruitages et sous-titres.

**Version 3, après les remarques du 30 décembre.** Le passage du Haut Conseil et du rapport est redit d'une seule traite, plus posément. La vision de
la FEG n'est plus annoncée ni écrite : ses mots sont dans la réponse du menuisier à sa voisine, au dernier plan. Les dates et les repères, qui étaient
dans la bande noire du haut, sont posés sur les images. La version 2 reste dans l'historique du dépôt (commit `9f9f796`).

**Version 2, les vœux 2027.** Au film de la version 1 s'ajoutent les mesures passées en Conseil des ministres (la route, la mer, les contrôles) et la
Déclaration unique des salaires, les vœux de fin d'année et le rendez-vous en 2027. Dans les plans de la version 1, quatre détails
seulement ont changé : la façon dont Charles se présente, la page du président, la date des travaux du Haut Conseil et « Vœux 2027 » sur la
première image. La version 1 reste dans l'historique du dépôt (commit `327f737`).

- [`REVIEW.md`](REVIEW.md) : **les points à valider par la FEG avant diffusion**, puis la revue et les mesures du fichier livré.
- [`SPEC.md`](SPEC.md) : l'idée, les règles, ce que chaque chose représente, le découpage plan par plan.
- [`CREDITS.md`](CREDITS.md) : les sources et les licences, avec **le texte à recopier en publication**.
- [`recit/faits.md`](recit/faits.md) : chaque fait dit ou écrit dans le film, avec sa source.

## Les vidéos (`renders/`)

| Fichier | Usage |
|---|---|
| `FEG-voeux-2027-apportez-votre-chaise.mp4` | Le film, version de référence |
| `FEG-voeux-2027-apportez-votre-chaise-sous-titres.mp4` | Le même, sous-titré dans la bande noire du bas : pour un écran sans le son |
| `FEG-voeux-2027-apportez-votre-chaise-whatsapp.mp4` | Copie sous-titrée légère (15,7 Mo), pour l'envoi par téléphone |
| `FEG-voeux-2027-apportez-votre-chaise-couverture.jpg` | Image de couverture pour une publication ; sur WhatsApp, l'envoyer juste avant la vidéo |
| `FEG-voeux-2027-carte.jpg` | Carte de vœux fixe : la dernière image du film |
| `FEG-voeux-2027-apportez-votre-chaise.srt` | Les sous-titres seuls, à joindre sur une plateforme qui les accepte |
| `FEG-voeux-2027-message-a-coller.txt` | Le message d'accompagnement et les crédits obligatoires, sans mise en forme : à copier dans WhatsApp ou sous la vidéo |

## Les plans

| Plan | Début | Durée | Images dans le film | Images calculées en 3D | Temps de calcul |
|---|---|---|---|---|---|
| **01** `f01_meche` | 0,00 s | 5,00 s | 120 | 113 | 1 h 21 |
| **02** `f02_nuit` | 5,00 s | 6,50 s | 156 | 48 | 1 h 35 |
| **03** `f02b_perce` | 11,50 s | 4,50 s | 108 | 108 | 1 h 31 |
| **04** `f03_salle` | 16,00 s | 10,00 s | 240 | 120 | 2 h 12 |
| **05** `f04_charniere` | 26,00 s | 3,62 s | 87 | 40 | 41 min |
| **06** `f04b_mer` | 29,62 s | 2,62 s | 63 | 17 | 12 min |
| **07** `f04c_texte` | 32,25 s | 11,50 s | 276 | 140 | 2 h 27 |
| **08** `f05_prise` | 43,75 s | 1,62 s | 39 | 17 | 18 min |
| **09** `f05b_table` | 45,38 s | 3,00 s | 72 | 19 | 38 min |
| **10** `f06_cale` | 48,38 s | 1,62 s | 39 | 20 | 20 min |
| **11** `f06b_table` | 50,00 s | 3,00 s | 72 | 43 | 33 min |
| **12** `f07_points` | 53,00 s | 15,62 s | 375 | 198 | 4 h 07 |
| **13** `f08_mur` | 68,62 s | 4,50 s | 108 | 60 | 31 min |
| **14** `f09_guide` | 73,12 s | 5,00 s | 120 | 31 | 1 h 26 |
| **15** `f10_cv` | 78,12 s | 4,75 s | 114 | 97 | 1 h 03 |
| **16** `f11_salles` | 82,88 s | 6,50 s | 156 | 150 | 2 h 57 |
| **17** `f12_juin` | 89,38 s | 17,12 s | 411 | 153 | 4 h 44 |
| **18** `f12d_route` | 106,50 s | 6,67 s | 160 | 150 | 5 h 24 |
| **19** `f12e_bateau` | 113,17 s | 3,96 s | 95 | 95 | 5 h 37 |
| **20** `f12f_feuille` | 117,12 s | 5,17 s | 124 | 58 | 1 h 27 |
| **21** `f13_dernier` | 122,29 s | 7,50 s | 180 | 107 | 2 h 19 |
| **22** `f14_lampe` | 129,79 s | 4,00 s | 96 | 64 | 1 h 35 |
| **23** `f15_gabon` | 133,79 s | 14,50 s | 348 | 90 | 3 h 10 |
| **24** `f17_table` | 148,29 s | 7,50 s | 180 | 72 | 1 h 09 |
| **25** `f18_charles` | 155,79 s | 8,50 s | 204 | 117 | 2 h 54 |
| **26** `f19_place` | 164,29 s | 10,00 s | 240 | 115 | 1 h 44 |
| **27** `f20_president` | 174,29 s | 20,00 s | 480 | 121 | 1 h 15 |
| **28** `f21_voeux` | 194,29 s | 22,00 s | 528 | 138 | 1 h 13 |

5191 images dans le film, 2501 calculées en 3D (en entier, ou seulement là où quelque chose bouge), environ 54 h 24 de calcul en tout, trois calculs à la
fois sur une machine à quatre cœurs, sans carte graphique. Les autres images sont reconstruites à partir de leurs voisines (`tools/milieu.py`).

## Fichiers

| Dossier | Rôle |
|---|---|
| `plans/` | Une scène par plan (`fNN_nom.py`) : décor, matières, lumière, caméra, animation ; `_fini.py` : la finition ; `.md` : le mode d'emploi du plan |
| `plans/ch_*.py` | Ce que les plans partagent : l'atelier, la salle, la planche et ses notes, la chaise, les outils, les personnages |
| `montage/edl.py` | **Le montage** : l'ordre et la durée des plans, la place de chaque phrase. Tout le reste en découle |
| `montage/` | `film.py` assemble les images, les textes et le son ; `mix.py` mélange la voix, la musique et les bruits ; `soustitres.py` écrit les sous-titres |
| `son/` | Les fiches des sons et les notes de fabrication |
| `tools/`, `*.sh` | Rendu, finition, images reconstruites, contrôles |

## Reconstruire ou corriger

La même installation que le portrait 3D (voir [`../feg-portrait-3d/README.md`](../feg-portrait-3d/README.md)) : Linux, Python 3.13, ffmpeg, 16 Go de
mémoire, environ 40 Go de disque. Les matières, les objets et les sons se retéléchargent depuis les pages citées dans `CREDITS.md` ; ils ne sont pas
fournis ici, et les scripts gardent des chemins de la machine de fabrication. Un plan se corrige sans refaire les autres. Une date ou un nom
posé sur l'image se change en quelques minutes (`montage/etiquettes.py`), sans recalcul 3D. Les textes de la page du président (nom, phrases du
président, invitation, téléphone, adresse) et ceux du plan des vœux sont écrits à la finition : `plans/f20_president_fini.py`, `plans/f20_commun.py` (`FIN`, instants `T`) et `plans/f21_voeux_commun.py` (`TEXTES`),
sans recalcul 3D non plus.
Après une nouvelle finition des plans 04, 16, 22, 24 ou 25, repasser les petites retouches sans 3D, dans l'ordre donné en tête de `scripts/retouches_fin.py`.
