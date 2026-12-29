# « Apportez votre chaise », le bilan 2026 de la FEG en 3D réaliste

Le film de fin d'année de la Fédération des Entreprises du Gabon : ce qu'elle a fait en 2026, les outils numériques qu'elle a créés, et une
invitation à la rejoindre en 2027. 2 min 55, 1920 × 1080, 24 images/s, 24 plans calculés dans Blender 5.3 (moteur Cycles, sur processeur),
finis et étalonnés en Python, avec voix, musique, bruitages et sous-titres.

- [`REVIEW.md`](REVIEW.md) : **les points à valider par la FEG avant diffusion**, puis la revue et les mesures du fichier livré.
- [`SPEC.md`](SPEC.md) : l'idée, les règles, ce que chaque chose représente, le découpage plan par plan.
- [`CREDITS.md`](CREDITS.md) : les sources et les licences, avec **le texte à recopier en publication**.
- [`recit/faits.md`](recit/faits.md) : chaque fait dit ou écrit dans le film, avec sa source.

## Les vidéos (`renders/`)

| Fichier | Usage |
|---|---|
| `FEG-bilan-2026-apportez-votre-chaise.mp4` | Le film, version de référence |
| `FEG-bilan-2026-apportez-votre-chaise-sous-titres.mp4` | Le même, sous-titré dans la bande noire du bas : pour un écran sans le son |
| `FEG-bilan-2026-apportez-votre-chaise-whatsapp.mp4` | Copie sous-titrée légère (15 Mo), pour l'envoi par téléphone |
| `FEG-bilan-2026-apportez-votre-chaise-couverture.jpg` | Image de couverture pour une publication ; sur WhatsApp, l'envoyer juste avant la vidéo |
| `FEG-bilan-2026-apportez-votre-chaise.srt` | Les sous-titres seuls, à joindre sur une plateforme qui les accepte |

## Les plans

| Plan | Début | Durée | Images dans le film | Images calculées en 3D | Temps de calcul |
|---|---|---|---|---|---|
| **01** `f01_meche` | 0,00 s | 5,00 s | 120 | 113 | 1 h 21 |
| **02** `f02_nuit` | 5,00 s | 6,50 s | 156 | 48 | 1 h 35 |
| **03** `f02b_perce` | 11,50 s | 4,50 s | 108 | 108 | 1 h 31 |
| **04** `f03_salle` | 16,00 s | 10,00 s | 240 | 120 | 2 h 12 |
| **05** `f04_charniere` | 26,00 s | 3,62 s | 87 | 40 | 41 min |
| **06** `f04b_mer` | 29,62 s | 2,62 s | 63 | 17 | 12 min |
| **07** `f04c_texte` | 32,25 s | 11,50 s | 276 | 154 | 2 h 27 |
| **08** `f05_prise` | 43,75 s | 1,62 s | 39 | 17 | 18 min |
| **09** `f05b_table` | 45,38 s | 3,00 s | 72 | 19 | 38 min |
| **10** `f06_cale` | 48,38 s | 1,62 s | 39 | 20 | 20 min |
| **11** `f06b_table` | 50,00 s | 3,00 s | 72 | 43 | 33 min |
| **12** `f07_points` | 53,00 s | 15,62 s | 375 | 198 | 4 h 07 |
| **13** `f08_mur` | 68,62 s | 4,50 s | 108 | 60 | 31 min |
| **14** `f09_guide` | 73,12 s | 5,00 s | 120 | 31 | 1 h 26 |
| **15** `f10_cv` | 78,12 s | 4,75 s | 114 | 97 | 1 h 03 |
| **16** `f11_salles` | 82,88 s | 6,50 s | 156 | 150 | 2 h 57 |
| **17** `f12_juin` | 89,38 s | 13,17 s | 316 | 78 | 3 h 25 |
| **18** `f13_dernier` | 102,54 s | 7,50 s | 180 | 107 | 2 h 19 |
| **19** `f14_lampe` | 110,04 s | 4,00 s | 96 | 64 | 1 h 35 |
| **20** `f15_gabon` | 114,04 s | 14,50 s | 348 | 90 | 3 h 10 |
| **21** `f17_table` | 128,54 s | 7,50 s | 180 | 72 | 1 h 09 |
| **22** `f18_charles` | 136,04 s | 8,50 s | 204 | 117 | 2 h 54 |
| **23** `f19_place` | 144,54 s | 10,00 s | 240 | 115 | 1 h 44 |
| **24** `f20_president` | 154,54 s | 20,00 s | 480 | 121 | 1 h 15 |

4189 images dans le film, 1999 calculées en 3D (en entier, ou seulement là où quelque chose bouge), environ 39 h 24 de calcul en tout, trois calculs à la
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
dans la bande du haut se change en quelques minutes (`montage/etiquettes.py`), sans recalcul 3D. Les textes de la dernière page (nom, phrases du
président, téléphone, adresse) sont écrits à la finition : `plans/f20_president_fini.py` et `plans/f20_commun.py`, sans recalcul 3D non plus.
Après une nouvelle finition des plans 04, 16, 19, 21 ou 22, repasser les petites retouches sans 3D, dans l'ordre donné en tête de `scripts/retouches_fin.py`.
